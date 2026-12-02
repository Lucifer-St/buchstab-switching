"""Ordinary Chen budget  lower - (1/2) sum_q upper_q - squares - endpoints,  in units X V_N(z).

Progression input (manuscript eq. (1), from Grenie--Molteni under GRH): for odd d<=N^{3/5},
(d,N)=1, L>=42.83:  |A_d - X/phi(d)| <= sqrt(N) (max(6.254, 0.5375 log d) + L/800).
"""
import math
import numpy as np
from ival import I, _up, _dn
import rosser as RS
import harm as HM


def prog_unit(a, b, v):
    """factor 2 e^{-a/2}/v (upper)."""
    return (I.exact(2.0) * I.exact(-a / 2).exp() / I(_dn(v), _dn(v))).hi


class _Snap:
    pass


def ordinary_budget(a, b, h, Z, Y, verbose=False, snap=None):
    zlog, ylog = Z * h, Y * h
    K = int(math.floor(0.6 * a / h))
    if snap is None:
        items = RS.build_items(h, Z, sigmas=(0.0,))
        gaps = RS.Gaps(K); mom = RS.Moments(K, (0.0,), h)
        for it in items:
            gaps.add(it); mom.add(it, h)
    else:
        gaps, mom = snap
        assert gaps.K >= K
    v = HM.vlo(zlog)
    ks = np.arange(K + 1)
    # count * 2 e^{-a/2} / v  computed in log form:  Chat * exp(k h - a/2 + log(2/v))
    lpre = float((I.exact(2.0) / I(_dn(v), _dn(v))).log().hi)
    ex = I(ks * h - a / 2 + lpre, ks * h - a / 2 + lpre)
    lex = _up(ex.hi, 1e-15) + 1e-13
    ex = I(lex, lex).exp().hi
    pu = 1.0
    cnt_up = _up(mom.C[0.0][0] * ex)   # support count of upper weights times 2e^{-a/2}/v
    cnt_lo = _up(mom.C[0.0][1] * ex)
    b800 = b / 800.0 * (1 + 1e-15)
    # lower sieve
    errf = np.maximum(6.254, _up(0.5375 * ks * h)) + b800
    lower_all = _dn(1.0 - _up(gaps.Tm + _up(cnt_lo * pu * errf)))
    valid = ks >= int(math.ceil(zlog / h)) + 1
    kl = int(np.argmax(np.where(valid, lower_all, -np.inf)))
    lower = lower_all[kl]
    # upper sieves for q in (z, y], bins of width h
    edges = np.arange(Z, Y + 1) * h
    Hq = HM.harm(edges[:-1], edges[1:], which=2).hi
    lnq = HM.log_count_hi(edges[:-1], edges[1:])
    half = 0.0
    kq = []
    for i in range(len(Hq)):
        vq = edges[i + 1]
        kmax = int(math.floor((0.6 * a - vq) / h))
        kk = ks[:kmax + 1]
        err = np.maximum(6.254, _up(0.5375 * (kk * h + vq))) + b800
        with np.errstate(divide='ignore'):
            lerr = lnq[i] + np.log(mom.C[0.0][0][:kmax + 1]) + lex[:kmax + 1] + np.log(err)
        tot = _up(Hq[i] * (1.0 + gaps.Tp[:kmax + 1])) + I(lerr, _up(lerr, 1e-12) + 1e-12).exp().hi
        k = int(np.argmin(tot)); kq.append(k)
        half = _up(half + tot[k])
    half = _up(0.5 * half)
    # squares (elementary) and endpoint charges
    zz = I.exact(zlog).exp()
    sq = (I.exact(b) / (2.0 * I(_dn(v), _dn(v)) * (zz - 1.0))).hi
    end = (I.exact(8.0 * b) * I.exact(-a / 2).exp() / I(_dn(v), _dn(v))).hi
    budget = _dn(lower - half - sq - end)
    info = dict(v=v, K_lower=kl, lower=lower, half_upper=half, squares=sq, end=end,
                budget=budget, kq=kq, gaps=gaps)
    if verbose:
        print({k: info[k] for k in ('v', 'K_lower', 'lower', 'half_upper', 'squares', 'end', 'budget')})
    return info


if __name__ == '__main__':
    import sys, time
    t = time.time()
    a, b, h = 310.0, 315.0, 0.25
    Z, Y = int(29.75 / h), int(102.25 / h)
    ordinary_budget(a, b, h, Z, Y, verbose=True)
    print('time', time.time() - t)
