"""Offline diagnostics only. Targets are supplied after inference."""
import numpy as np
import torch


def distortion(z, changed, y, quadrature=0):
    if z.ndim != 1 or z.shape != changed.shape or not 0 <= y < len(z):
        raise ValueError("Incompatible logits or target")
    if not torch.isfinite(z).all() or not torch.isfinite(changed).all():
        raise ValueError("Non-finite logits")
    z, changed = z.double(), changed.double()
    lp, lq = z.log_softmax(0), changed.log_softmax(0)
    p, delta = lp.exp(), changed-z
    kl = p @ (lp-lq)
    excess = lp[y]-lq[y]
    predicted = kl + p @ delta - delta[y]
    out = dict(before_nll=float(-lp[y]), after_nll=float(-lq[y]), excess=float(excess),
               kl_pq=float(kl), expected_change=float(p @ delta), target_change=float(delta[y]),
               identity_error=abs(float(predicted-excess)), changed_top=int(z.argmax())!=int(changed.argmax()))
    if quadrature:
        nodes, weights = np.polynomial.legendre.leggauss(quadrature)
        integral = 0.
        for t, w in zip((nodes+1)/2, weights/2, strict=True):
            pt = (z+t*delta).softmax(0)
            integral += float(w*(1-t)*(pt @ (delta-pt@delta).square()))
        out.update(integral=integral, integral_error=abs(float(kl)-integral))
    return out
