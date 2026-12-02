"""GRH explicit-formula bound for a smoothed prime sum, and the Mellin integrals.

For a primitive nonprincipal chi mod f and phi(u) = G(u)/u, G the plateau [A,U] with linear
ramps of width eta, the explicit formula gives on Re s = 1/2, s = 1/2 + i tau:
  sum_p chi(p) p^{-s} G(log p) = - sum_gamma phihat(gamma - tau) - (trivial zeros) - (prime powers),
so |...| <= Z(tau) + Ext, with Z(tau) = sum_gamma |phihat(gamma - tau)|.
Zero counting (own constants): with alpha = 0.7, sigma = 1.2, the Hadamard formula gives
  sum_gamma alpha/(alpha^2+(v-gamma)^2) <= (1/2)(log(f(|v|+4)) + G),
  G = 2*( 1/(sigma-1) + (sigma-1)/(e sigma) - log(pi)/2 - log(2)/2 + 1/(24 (sigma/2)^2) ).
"""
import math
import numpy as np
from ival import I, _up, _dn, PI, LOG2, E as EE
import harm as HM

ALPHA = I.frac(7, 10)
SIG = I.frac(12, 10)


def Gconst():
    s = SIG
    t1 = 1.0 / (s - 1.0) + (s - 1.0) / (EE * s)
    t2 = PI.log() * I.frac(1, 2) + LOG2 * I.frac(1, 2)
    t3 = 1.0 / (I.exact(24.0) * (s * I.frac(1, 2)) * (s * I.frac(1, 2)))
    return float((2.0 * (t1 - t2 + t3)).hi)


GC = Gconst()


def cfac(r):
    """c(r) = (alpha^2 + r^2)/(2 alpha) (upper)."""
    r = I.exact(r) if not isinstance(r, I) else r
    return ((ALPHA * ALPHA + r * r) / (2.0 * ALPHA)).hi


def window_consts(A, U, eta):
    """m0 = int phi, TV(phi) = 2/A, K2 = TV(phi') for the plateau window (upper bounds)."""
    A_ = I.exact(A) if not isinstance(A, I) else A
    U_ = I.exact(U) if not isinstance(U, I) else U
    et = I.exact(eta) if not isinstance(eta, I) else eta
    A0 = A_ - et; U0 = U_ + et
    m0 = (U_ / A_).log() + (U0 / et) * (U0 / U_).log() - (A0 / et) * (A_ / A0).log()
    j1 = 1.0 / (et * A0)
    j2 = A0 / (et * A_ * A_) + 1.0 / (A_ * A_)
    j3 = U0 / (et * U_ * U_) - 1.0 / (U_ * U_)
    j4 = 1.0 / (et * U0)
    v1 = 1.0 / (et * A0) - A0 / (et * A_ * A_)
    v2 = 1.0 / (A_ * A_) - 1.0 / (U_ * U_)
    v3 = U0 / (et * U_ * U_) - 1.0 / (et * U0)
    K2 = j1 + j2 + j3 + j4 + v1 + v2 + v3
    return float(m0.hi), float((2.0 / A_).hi), float(K2.hi), float(A0.lo), float(U0.hi)


def ext_terms(A0, U0, m0):
    """Trivial zeros + prime powers (k>=2) for support [A0, U0] (upper bound)."""
    a0 = I.exact(A0)
    triv = (I.exact(m0) * (a0 * I.frac(-1, 2)).exp() / (1.0 - (a0 * (-2.0)).exp())).hi
    sq = 0.5 * float(HM.harm(A0 / 2.0, U0 / 2.0, which=1).hi[0])
    # k >= 3: (1/k) sum_{n >= X_k} n^{-k/2} <= (1/k)(X^{-k/2} + X^{1-k/2}/(k/2-1)), X=max(2,e^{A0/k})
    tot = 0.0
    k = 3
    while True:
        X = max(2.0, math.exp(A0 / k) * (1 - 1e-12))
        lx = math.log(X)
        val = (math.exp(-k / 2 * lx) + math.exp((1 - k / 2) * lx) / (k / 2 - 1)) / k
        tot += val
        if X == 2.0 and k > 40:
            # remaining k: geometric with ratio 2^{-1/2}, terms bounded by val
            tot += val * (2 ** -0.5) / (1 - 2 ** -0.5)
            break
        k += 1
    return _up(triv + sq + tot * (1 + 1e-9))


def zero_sum_linear(A, U, eta, r0, ell, nb=4096):
    """Return (Astar, Bstar) with  Z(tau) <= Astar*(log f + log(|tau|+4)) + Bstar  for all f>=3."""
    m0, tv, K2, A0, U0 = window_consts(A, U, eta)
    n = np.arange(1, nb + 1)
    x = r0 + (n - 1) * ell
    Mn = np.minimum(np.minimum(m0, _up(tv / x)), _up(K2 / (x * x)))
    lg = I(1.0 + (x + ell / 2) / 4.0, 1.0 + (x + ell / 2) / 4.0).log().hi
    c0 = cfac(r0); c1 = cfac(ell / 2)
    S0 = _up(np.sum(Mn) * (1 + 1e-12)); S1 = _up(np.sum(Mn * lg) * (1 + 1e-12))
    # tail n > nb: bins left edge x_n >= X = x_nb + ell; bound sum by (1/ell) int_{X-ell}^inf
    X = x[-1]
    T0 = K2 / X / ell
    T1 = (K2 * (math.log(X + 4.0) / X + 0.25 * math.log((X + 4.0) / X)) / ell) * (1 + 1e-9)
    Astar = _up(c0 * m0 + 2.0 * c1 * (S0 + T0))
    Bstar = _up(GC * Astar + 2.0 * c1 * (S1 + T1))
    ext = ext_terms(A0, U0, m0)
    return Astar, _up(Bstar + ext)


def best_zero_sum(A, U, eta, logf_typ):
    best = None
    for r0 in (0.5, 1.0, 2.0, 3.0):
        for ell in (0.5, 1.0, 2.0, 4.0):
            As, Bs = zero_sum_linear(A, U, eta, r0, ell)
            score = As * (logf_typ + 3.0) + Bs
            if best is None or score < best[0]:
                best = (score, As, Bs)
    return best[1], best[2]


def mellin_J(delta, cW):
    """J0 = (1/pi) int_0^inf |What*| dtau,  J1 = (1/pi) int_0^inf |What*| log(tau+4) dtau,
    with |What*(1/2+i tau)| <= cW min(e^{3d/2}/|w+1|, (e^{3d/2}+1)/(d |w+1|^2)), |w+1|^2=9/4+tau^2."""
    d = I.exact(delta) if not isinstance(delta, I) else delta
    e1 = (d * I.frac(3, 2)).exp()
    a1 = float(e1.hi); a2 = float(((e1 + 1.0) / d).hi)
    # grid
    t = np.concatenate((np.linspace(0, 10, 2001), np.geomspace(10, 1e7, 200001)[1:]))
    tl, th = t[:-1], t[1:]
    mod2 = 2.25 + tl * tl
    f = np.minimum(a1 / np.sqrt(mod2), a2 / mod2) * (1 + 1e-12)   # decreasing, value at left end
    dt = th - tl
    J0 = np.sum(f * dt)
    J1 = np.sum(f * np.log(th + 4.0) * (1 + 1e-12) * dt)
    X = t[-1]
    J0 += a2 / X
    J1 += a2 * (math.log(X + 4.0) / X + 0.25 * math.log((X + 4.0) / X))
    pi_lo = float(PI.lo)
    return _up(cW * J0 / pi_lo * (1 + 1e-9)), _up(cW * J1 / pi_lo * (1 + 1e-9))
