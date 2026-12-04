"""Bounded native readout from IWT v3.2 and v3.3."""
from hashlib import sha256
from math import log
import torch
from torch.nn.functional import normalize

RADIUS = .30


def digest(delta):
    return sha256(delta.contiguous().numpy().astype("<f4",copy=False).tobytes()).hexdigest()


@torch.no_grad()
def metric(rt):
    """Regularized covariance of all frozen final-head rows, without token labels."""
    W = rt.head_weight
    d = rt.base.output_norm.flatten().float()
    gram = torch.zeros(len(d),len(d),dtype=torch.float64)
    total = torch.zeros_like(d,dtype=torch.float64)
    for i in range(0,len(W),8192):
        rt.check_deadline()
        x = (W[i:i+8192]*d).double()
        total += x.sum(0)
        gram.addmm_(x.T,x)
    gram /= len(W)
    gram -= torch.outer(total/len(W),total/len(W))
    gram.diagonal().add_(.15*gram.diagonal().mean().clamp_min(1e-12))
    return torch.linalg.cholesky(gram).float()


def stop_signal(memory, query, p, member, raw_end):
    """Use only the frozen Memory.read validity result for the next ordinal.

    member is the result for *this* ordinal on this stream. Calls are serial.
    Retain raw_end in the caller's receipt for the signed-channel comparison.
    Never copy the next value into generation or preserve it between calls.
    """
    if not member:
        return 0.
    if type(p) is not int or not 0 <= p < 3:
        return 1.
    _, _, confidence, next_member, status = memory.read(query, p+1)
    return -1. if status == "ok" and next_member and confidence > 0 else 1.


def basis(h,r,factor):
    x=normalize(h,dim=1)
    u=normalize(r,dim=1)
    v=normalize(torch.cholesky_solve(r.T,factor).T,dim=1)
    return torch.stack((x,u,v),dim=2)


def strength(a,b,w):
    # Same continuous criterion and five tangent steps as v3.2.
    u=a-(a*w).sum(1,keepdim=True)
    slope=b-(b*w).sum(1,keepdim=True)
    t=a.new_zeros(len(a))
    for _ in range(5):
        logits=2*(u+t[:,None]*slope)
        gap=.5*logits.logsumexp(1)
        descent=-(logits.softmax(1)*slope).sum(1)
        t=(t+(gap-.01).clamp_min(0)/descent.clamp_min(.01)).clamp(1e-5,RADIUS)
    return t


class RawReader:
    """v3.3 matched raw arm. No fitted map or reference enters inference."""
    def __init__(self,rt):
        self.factor=metric(rt)

    @staticmethod
    def choose(a, b, w, raw, white):
        """Exact v0.1.0 matched-control policy."""
        return torch.minimum(raw, white)

    @torch.no_grad()
    def apply(self,rt,h,r,on):
        delta,amount=torch.zeros_like(h),h.new_zeros(len(h))
        if not on.any():
            return delta,amount
        x,v=h[on],r[on]
        norm=x.norm(dim=1,keepdim=True)
        z=basis(x,v,self.factor)
        # Preserve the v3.3 raw direction materialization and fp32 reduction order.
        d=z[:,:,1]
        d=normalize(torch.where(d.norm(dim=1,keepdim=True)>1e-7,d,z[:,:,1]),dim=1)
        a=rt.head(x)
        w=rt.head(v).softmax(1)
        scale=(x.square().mean(1,keepdim=True)+rt.base.config.eps).rsqrt()
        def radius(axis):
            b=torch.nn.functional.linear((axis*norm)*scale*rt.base.output_norm,rt.head_weight)
            return strength(a,b,w), b
        raw, b = radius(z[:,:,1])
        white, _ = radius(z[:,:,2])
        t = self.choose(a, b, w, raw, white)
        delta[on]=t[:,None]*(d*norm)
        amount[on]=t
        if not torch.isfinite(delta).all():
            raise ArithmeticError("Nonfinite intervention")
        return delta,amount


class Reader(RawReader):
    """Use the deployed direction's own proposal when the shared gain is ambiguous."""

    @staticmethod
    def choose(a, b, w, raw, white):
        shared = torch.minimum(raw, white)
        # At least two logits at or above their read-weighted mean imply
        # logsumexp(2 * centered) >= log(2). This is a one-sided test.
        scores = a + shared[:, None] * b
        centered = scores - (scores * w).sum(1, keepdim=True)
        ambiguous = (2 * centered).logsumexp(1) >= log(2.)
        return torch.where(ambiguous, raw, shared)
