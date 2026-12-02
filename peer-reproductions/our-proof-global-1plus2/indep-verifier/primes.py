import os
"""Prime data: exact table of odd primes <= e^20, and explicit RH-type bounds beyond.

Inputs taken from the manuscript (Section fin:1), themselves quoted from Lee--Nosal
(arXiv:2312.05628), valid under RH:
  |theta(x) - x| <= sqrt(x) log(x)^2 / 25          for x >= 2657,
  |sum_{p<=e^u} 1/p - log u - B1| <= rho(u) = 3 u e^{-u/2} / 25   for u >= log 24.4.
Everything below is derived from these two statements by partial summation.
"""
import math
import numpy as np
from ival import I, _dn, _up, RELT

EXLOG = 20.0                     # exact table covers all odd primes <= e^20
_P = None
_LOGP = None
_G = None


def table():
    global _P, _LOGP, _G
    if _P is None:
        _P = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'oddprimes.npy')).astype(np.float64)
        _G = 1.0 / (_P - 1.0)
    return _P, _G


def rho(u):
    """upper bound for rho(u) = 3u e^{-u/2}/25 (interval hi end)."""
    u = I.exact(u) if not isinstance(u, I) else u
    return (I.exact(3.0) * u * (u * I.frac(-1, 2)).exp() / I.exact(25.0)).hi


def harm_analytic(u, v):
    """Enclosure of sum_{e^u < p <= e^v} 1/p for 20 <= u < v (arrays ok)."""
    u = np.asarray(u, dtype=float); v = np.asarray(v, dtype=float)
    U, V = I(u, u), I(v, v)
    main = (V.log() - U.log())
    err1 = rho(U) + rho(V)
    # short-bin estimate from theta:
    eu = (U * I.frac(-1, 2)).exp(); ev = (V * I.frac(-1, 2)).exp()
    err2 = ((U * eu + V * ev + (V - U) * (U + 1.0) * eu) / I.exact(25.0)).hi
    err = np.minimum(err1, err2)
    return I(_dn(main.lo - err), _up(main.hi + err))


def count_analytic_hi(u, v):
    """Upper bound for #{e^u < p <= e^v}, 20 <= u < v: (theta(e^v)-theta(e^u))/u."""
    U, V = I(np.asarray(u, float), np.asarray(u, float)), I(np.asarray(v, float), np.asarray(v, float))
    th_hi = V.exp() + (V * I.frac(1, 2)).exp() * V * V / I.exact(25.0)
    th_lo = U.exp() - (U * I.frac(1, 2)).exp() * U * U / I.exact(25.0)
    return ((th_hi - th_lo) / U).hi


def Pup(t):
    """Upper bound for P(e^t)/e^{2t}, P(x)=sum_{p<=x} p, t>=8 (formula (2)). t interval."""
    t = t if isinstance(t, I) else I.exact(t)
    main = (1.0 + 1.0 / (2.0 * t) + I.frac(13, 20) / (t * t)) / (2.0 * t)
    err = t * (t * I.frac(-1, 2)).exp() / I.exact(15.0) + I.exact(8e6) * (t * (-2.0)).exp()
    return main + err


def Plow(t):
    t = t if isinstance(t, I) else I.exact(t)
    main = (1.0 + 1.0 / (2.0 * t) + I.frac(1, 2) / (t * t)) / (2.0 * t)
    err = t * (t * I.frac(-1, 2)).exp() / I.exact(15.0) + I.exact(8e6) * (t * (-2.0)).exp()
    return main - err


def log_count_analytic_hi(u, v):
    """Upper bound for log #{e^u < p <= e^v}, 20 <= u < v (arrays), without overflow:
    count <= (theta(e^v) - theta(e^u))/u
          <= e^v [1 - e^{u-v} + e^{-v/2} v^2/25 + e^{u-v} e^{-u/2} u^2/25] / u."""
    U = I(np.asarray(u, float), np.asarray(u, float)); V = I(np.asarray(v, float), np.asarray(v, float))
    br = 1.0 - (U - V).exp() + (V * I.frac(-1, 2)).exp() * V * V / I.exact(25.0) \
        + (U - V + U * I.frac(-1, 2)).exp() * U * U / I.exact(25.0)
    return (V + br.log() - U.log()).hi
