"""IWT v2.5 ordinal keys and v2.4 output-row encoding."""
import torch

RANK = 62
ORDINALS = 4
SLICES = ((0, 16), (16, 32), (32, 47), (47, 62))
TRIANGLE = RANK * (RANK + 1) // 2
FAMILIES = ("shared", "partitioned")


class Core:
    """Shared ordinal operator from IWT v2.5. No accumulated ridge state."""

    def __init__(self, reader, family):
        if reader.arm != "B_gate" or reader.key_dim != RANK or family not in FAMILIES:
            raise ValueError("Expected a frozen B_gate source and a registered address family")
        self.reader = reader
        self.family = family
        self.width = reader.width
        random = torch.Generator(device="cpu").manual_seed(250100 + reader.seed)
        self.projections = torch.randn(ORDINALS+1, self.width, RANK,
                                       dtype=torch.float32, generator=random)
        self.mask = torch.ones(ORDINALS,RANK,dtype=torch.bool)
        if family == "partitioned":
            self.mask.zero_()
            for p,(start,end) in enumerate(SLICES):
                self.mask[p,start:end] = True

    @torch.no_grad()
    def address(self, key, relation, ordinal):
        """Bind two selected token embeddings to the ordinal of the current output."""
        if key.ndim != 2 or key.shape != relation.shape or key.shape[1] != self.width:
            raise ValueError("Expected matching key and relation embeddings [batch,width]")
        p = torch.as_tensor(ordinal)
        if p.ndim == 0:
            p = p.expand(len(key))
        if (p.shape != (len(key),) or p.is_floating_point() or p.is_complex() or p.dtype == torch.bool
                or (p < 0).any() or (p >= ORDINALS).any()):
            raise ValueError("Expected one integer ordinal in [0,3] per lane")
        p = p.long()
        k, rel = key.float(), relation.float()
        if not torch.isfinite(rel).all() or (rel.norm(dim=1) == 0).any():
            raise ValueError("Invalid relation feature")
        # A fixed reduction per input avoids a batch-dependent sign bit near a hyperplane.
        tags = (rel.unsqueeze(-1) * self.projections[-1]).sum(1)
        signs = torch.where(tags >= 0, 1., -1.)
        projected = (k.unsqueeze(-1) * self.projections[p]).sum(1)
        v = (projected * signs).masked_fill(~self.mask[p],0.)
        norm = v.norm(dim=1,keepdim=True)
        if not torch.isfinite(norm).all() or (norm == 0).any():
            raise ValueError("Invalid address feature")
        return v/norm

def _ids(tokens, vocab):
    x = torch.as_tensor(tokens, device="cpu")
    if x.ndim != 1 or not len(x) or x.is_floating_point() or x.is_complex() or x.dtype == torch.bool:
        raise ValueError("Expected one or more observed integer token IDs")
    if x.min() < 0 or x.max() >= vocab:
        raise ValueError("Incoming value is outside the frozen vocabulary")
    return x.long()


def _bounded_unit(x):
    """Normalize in fp64, then cap the actual fp32 result, retaining zero for a zero input."""
    x = x.double()
    n = x.norm(dim=1, keepdim=True)
    v = (x / torch.where(n > 0, n, torch.ones_like(n))).float()
    over = v.double().norm(dim=1) > 1
    v[over] *= 1. - torch.finfo(torch.float32).eps
    return v


@torch.no_grad()
def row_directions(runtime, tokens):
    """Standalone B path. Only the rows present in the incoming batch are read."""
    ids = _ids(tokens, len(runtime.head_weight))
    return _bounded_unit(runtime.head_weight[ids].double() * runtime.base.output_norm.double())
