"""Reduced native-head example. No Qwen weights, archived labels or fitting.

The tiny vocabulary in order is (!, space, other, blank). The read ranks
the first row highest. The base residual prefers the second. A gain for
a transformed direction is insufficient on the direction actually added.
"""
from types import SimpleNamespace

import torch
import endogen.reader as readers


def fixture():
    weight = torch.tensor([[0., 20., 0.], [3., 0., 0.], [0., 0., -100.], [0., 0., 0.]])
    h = torch.tensor([[1., 0., 0.]])
    r = torch.tensor([[0., 1., 1.]])

    def head(x):
        scale = (x.square().mean(1, keepdim=True) + 1e-6).rsqrt()
        return torch.nn.functional.linear(x * scale, weight)

    rt = SimpleNamespace(head_weight=weight, head=head, check_deadline=lambda: None,
                         base=SimpleNamespace(output_norm=torch.ones(3),
                                              config=SimpleNamespace(eps=1e-6)))
    return rt, h, r


def check():
    torch.set_num_threads(1)
    rt, h, r = fixture()
    reader = getattr(readers, "Reader", readers.RawReader)(rt)
    delta, gain = reader.apply(rt, h, r, torch.tensor([True]))
    scores = rt.head(h + delta)
    if not (0 < float(gain) <= .300001 and torch.isfinite(scores).all()
            and int(rt.head(h).argmax()) == 1 and int(rt.head(r).argmax()) == 0):
        raise ValueError("Unexpected numerical preconditions")
    print(f"gain={float(gain):.7f} punctuation_minus_space={float(scores[0,0]-scores[0,1]):.7f}")
    if int(scores.argmax()) != 0:
        raise AssertionError("punctuation regression")


if __name__ == "__main__":
    check()
