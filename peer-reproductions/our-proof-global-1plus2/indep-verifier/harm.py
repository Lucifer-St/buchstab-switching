"""Enclosures of prime sums over log intervals, combining the exact table and RH bounds."""
import math
import numpy as np
from ival import I, _up, _dn
import primes as PR

_cum = None


def _prep():
    global _cum
    if _cum is None:
        P, G = PR.table()
        Pl = P.astype(np.longdouble)
        c1 = np.concatenate(([0], np.cumsum(1.0 / Pl)))        # sum 1/p
        c2 = np.concatenate(([0], np.cumsum(1.0 / (Pl - 1))))  # sum 1/(p-1)
        _cum = (P, c1, c2)
    return _cum


def _idx_le(P, x_lo, x_hi):
    """index i such that P[:i] are exactly the primes <= x where x in [x_lo,x_hi];
    asserts that no prime lies in (x_lo, x_hi]."""
    i = np.searchsorted(P, x_lo, side='right'); i2 = np.searchsorted(P, x_hi, side='right')
    assert np.all(i == i2), "prime too close to a bin endpoint"
    return i


def exact_sums(u, v, which):
    """sum over odd primes e^u < p <= e^v (both <= 20) of 1/p (which=1) or 1/(p-1) (which=2)
    or count (which=0)."""
    P, c1, c2 = _prep()
    U = I(np.asarray(u, float), np.asarray(u, float)).exp()
    V = I(np.asarray(v, float), np.asarray(v, float)).exp()
    iu = _idx_le(P, U.lo, U.hi); iv = _idx_le(P, V.lo, V.hi)
    if which == 0:
        c = (iv - iu).astype(float)
        return I(c, c)
    c = c1 if which == 1 else c2
    s = (c[iv] - c[iu]).astype(np.float64)
    pad = 1e-11 * np.abs(s) + 1e-300
    return I(s - pad, s + pad)


def harm(u, v, which=1):
    """Enclosure of sum_{e^u<p<=e^v} 1/p (which=1) or 1/(p-1) (which=2), any 3 <= ... ;
    u,v arrays or scalars with u <= v; u >= log 2."""
    u = np.atleast_1d(np.asarray(u, float)); v = np.atleast_1d(np.asarray(v, float))
    E = PR.EXLOG
    lo = np.zeros_like(u); hi = np.zeros_like(u)
    # exact part
    ue = np.minimum(u, E); ve = np.minimum(v, E)
    m = ve > ue
    if np.any(m):
        r = exact_sums(ue[m], ve[m], which)
        lo[m] += r.lo; hi[m] += r.hi
    ua = np.maximum(u, E); va = np.maximum(v, E)
    m = va > ua
    if np.any(m):
        r = PR.harm_analytic(ua[m], va[m])
        lo[m] = _dn(lo[m] + r.lo); hi[m] = _up(hi[m] + r.hi)
        if which == 2:
            mu = -ua[m]
            corr = _up(I(mu, mu).exp().hi * 1.0000001)   # 1/(e^u - 1) <= 1.0000001 e^{-u}, u >= 20
            hi[m] = _up(hi[m] + corr)
    return I(lo, hi)


def count_hi(u, v):
    u = np.atleast_1d(np.asarray(u, float)); v = np.atleast_1d(np.asarray(v, float))
    E = PR.EXLOG
    out = np.zeros_like(u)
    ue = np.minimum(u, E); ve = np.minimum(v, E)
    m = ve > ue
    if np.any(m):
        out[m] += exact_sums(ue[m], ve[m], 0).hi
    ua = np.maximum(u, E); va = np.maximum(v, E)
    m = va > ua
    if np.any(m):
        out[m] = _up(out[m] + PR.count_analytic_hi(ua[m], va[m]))
    return out


def vlo(zlog):
    """Lower bound for prod_{3<=p<=e^zlog} (1 - 1/(p-1))."""
    P, G = PR.table()
    E = PR.EXLOG
    ze = min(zlog, E)
    Z = I.exact(ze).exp()
    i = _idx_le(P, Z.lo, Z.hi)
    lp = float(np.sum(np.log1p(-G[:i]).astype(np.longdouble)))
    lp = lp - abs(lp) * 1e-10
    if zlog > E:
        m = float(harm(E, zlog, which=2).hi[0])
        gmax = float((1.0 / (I.exact(E).exp() - 2.0)).hi)
        lp = lp - _up(m / _dn(1.0 - gmax))
    return _dn(math.exp(lp), 1e-12)


def ratio_hi(z1, z2):
    """Upper bound for prod_{e^z1 < p <= e^z2} (1 - 1/(p-1))  (all odd primes)."""
    H = harm(z1, z2, which=1)
    return float((I(-H.lo, -H.lo)).exp().hi[0])


def log_count_hi(u, v):
    """upper bound for log of the number of odd primes in (e^u, e^v] (-inf if none)."""
    u = np.atleast_1d(np.asarray(u, float)); v = np.atleast_1d(np.asarray(v, float))
    E = PR.EXLOG
    out = np.full_like(u, -np.inf)
    ue = np.minimum(u, E); ve = np.minimum(v, E)
    m = ve > ue
    ex = np.zeros_like(u)
    if np.any(m):
        ex[m] = exact_sums(ue[m], ve[m], 0).hi
    ua = np.maximum(u, E); va = np.maximum(v, E)
    ma = va > ua
    an = np.full_like(u, -np.inf)
    if np.any(ma):
        an[ma] = PR.log_count_analytic_hi(ua[ma], va[ma])
    with np.errstate(divide='ignore'):
        lex = np.log(ex)
    out = np.logaddexp(lex, an)
    return _up(out, 1e-12) + 1e-12
