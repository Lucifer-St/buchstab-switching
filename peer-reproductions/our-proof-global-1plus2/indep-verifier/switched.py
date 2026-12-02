"""Switched (Chen) term: principal contribution and character remainder, units X V_N(z).

Own formulation (see README_indep.md for the derivation):
  triples m = qrs, one-medium (z<q<=y<r<s, coefficient 1/2) and zero-medium (y<q<r<s, 1),
  weight W_*(qrs/N) >= (qrs/N) log(N-qrs)/L  with W the delta-smoothed majorant,
  upper Rosser sieve of N-qrs at level e^{k_s h} over odd primes <= z_s.
"""
import math
import numpy as np
from ival import I, _up, _dn, LOG2
import primes as PR
import harm as HM
import rosser as RS
import explicit as EX

DELTA = 1.0 / 1024          # dyadic, exact
ETA = 1.0 / 128


def wstar_cutoffs(b, J):
    """List of (coefficient, kappa) with W_*(x) <= sum coef * x * 1[x <= e^kappa]."""
    c = float((LOG2 / I.exact(b)).lo)          # c <= log2/b <= log2/L
    out = [((1.0 - J * c) * (1 + 1e-15), DELTA)]
    for i in range(1, J + 1):
        s = 1.0 - 2.0 ** (-i)
        out.append((c * (1 + 1e-15), DELTA + math.log(s) * (1 - 1e-15) + 1e-15))
    # also the Mellin factor bound cW = 1 - Jc + c sum s_i
    cW = _up(1.0 - J * c + c * sum(1.0 - 2.0 ** (-i) for i in range(1, J + 1)))
    return out, cW


def _H(edges):
    return HM.harm(edges[:-1], edges[1:], which=1).hi


def sharp_mass(a, b, zl, yl, kappa, w):
    """Upper bound, uniform for L in [a,b], of (2L/N) sum_{sorted triples, qrs<=e^kappa N} c qrs/N.
    One-medium (c=1/2) and zero-medium (c=1) parts."""
    # one-medium: alpha in (zl, yl], beta in (yl, (b+kappa-zl)/2]
    na = int(math.ceil((yl - zl) / w)); ea = zl + w * np.arange(na + 1); ea[-1] = yl
    bmax = (b + kappa - zl) / 2.0
    nb = int(math.ceil((bmax - yl) / w)); eb = yl + w * np.arange(nb + 1)
    Ha = _H(ea); Hb = _H(eb)
    tot1 = _grid_sum(a, b, kappa, ea, eb, Ha, Hb, same=False)
    # zero-medium: q,r in (yl, ...], q < r
    amax = (b + kappa) / 3.0
    tot0 = 0.0
    if amax > yl:
        bmax0 = (b + kappa - yl) / 2.0
        n0 = int(math.ceil((bmax0 - yl) / w)); e0 = yl + w * np.arange(n0 + 1)
        H0 = _H(e0)
        tot0 = _grid_sum(a, b, kappa, e0, e0, H0, H0, same=True)
    return _up(0.5 * tot1), tot0


def _grid_sum(a, b, kappa, ea, eb, Ha, Hb, same):
    al, ah = ea[:-1], ea[1:]
    bl, bh = eb[:-1], eb[1:]
    AL, BL = np.meshgrid(al, bl, indexing='ij')
    AH, BH = np.meshgrid(ah, bh, indexing='ij')
    # cells that can contain points with beta < (b+kappa-alpha)/2:
    keep = BL < (b + kappa - AL) / 2.0
    if same:
        ia, ib = np.meshgrid(np.arange(len(al)), np.arange(len(bl)), indexing='ij')
        keep &= ib >= ia
    # first term at L=a, alpha+beta at upper corner:  2a e^{2 kappa} Pup(a+kappa-ah-bh)
    t = I(a + kappa - AH[keep] - BH[keep], a + kappa - AH[keep] - BH[keep])
    t = I(_dn(t.lo), _dn(t.lo))   # rounding of the sum: take lower
    f1 = (I.exact(2.0 * a) * I.exact(2.0 * kappa).exp() * PR.Pup(t)).hi
    # subtracted term at L=b and lower corner: 2b e^{2al+4bl-2b} Plow(bl)
    e = I(2 * AL[keep] + 4 * BL[keep] - 2 * b, 2 * AL[keep] + 4 * BL[keep] - 2 * b)
    f2 = (I.exact(2.0 * b) * I(_dn(e.lo), _dn(e.lo)).exp() * PR.Plow(I(BL[keep], BL[keep]))).lo
    phi = np.maximum(_up(f1 - f2), 0.0)
    HH = (Ha[:, None] * Hb[None, :])[keep]
    if same:
        ia, ib = np.meshgrid(np.arange(len(al)), np.arange(len(bl)), indexing='ij')
        diag = (ia == ib)[keep]
        HH = np.where(diag, 0.5 * Ha[ia[keep]] ** 2, HH)
    return _up(np.sum(_up(phi * HH)) * (1 + 1e-12))


def strip_mass(b, Hq, Hs, yl, coef):
    """coef * 2b e^{2 delta} Pup(yl) Hq Hs  (units X/L)."""
    v = I.exact(2.0 * b) * I.exact(2 * DELTA).exp() * PR.Pup(I.exact(yl))
    return _up(coef * float(v.hi) * Hq * Hs)


_MASS_CACHE = {}


def principal_mass(a, b, zl, yl, J, w):
    key = (a, b, zl, yl, J, w)
    if key not in _MASS_CACHE:
        cuts, cW = wstar_cutoffs(b, J)
        mass = 0.0
        for coef, kap in cuts:
            m1, m0 = sharp_mass(a, b, zl, yl, kap, w)
            mass = _up(mass + _up(coef * (m1 + m0)))
        _MASS_CACHE.clear()
        _MASS_CACHE[key] = (mass, cW)
    return _MASS_CACHE[key]


def zs_of(theta, a, h):
    ks = int(math.floor(theta * a / h))
    return ks, (ks - 1) // 3


def switched(a, b, h, Z, Y, theta, pieces, J=3, w=0.025, verbose=False, snap=None):
    zl, yl = Z * h, Y * h
    Bl = b + DELTA                              # log B
    ks, Zs = zs_of(theta, a, h)
    zsl = Zs * h
    assert zsl + 1e-9 < yl - ETA, "z_s too large"
    # --- sieve at z_s ---
    sig = (0.0, 0.5, 1.0)
    if snap is None:
        items = RS.build_items(h, Zs, sigmas=sig)
        gaps = RS.Gaps(ks); mom = RS.Moments(ks, sig, h)
        for it in items:
            gaps.add(it); mom.add(it, h)
        Tps = float(gaps.Tp[ks])
        Csnap = {s: (float(mom.C[s][0][ks]), float(mom.M[s][0][ks])) for s in sig}
    else:
        Tps, Csnap = snap
    # --- principal mass (units X/L) ---
    mass, cW = principal_mass(a, b, zl, yl, J, w)
    # strips (extras) and families for the remainder
    fams = []
    extras = 0.0
    p_edges = [zl] + list(pieces) + [yl]
    for i in range(len(p_edges) - 1):
        u0, u1 = p_edges[i], p_edges[i + 1]
        Hq = float(HM.harm(u0, u1).hi[0])
        lC = (Bl - u0) / 2.0                     # log C_i
        Hr = float(HM.harm(yl, lC).hi[0])
        # F1: coef 1/4, r in (y,C], s plateau [yl, lC]
        Hs_lo = float(HM.harm(yl - ETA, yl).hi[0]); Hs_up = float(HM.harm(lC, lC + ETA).hi[0])
        extras = _up(extras + strip_mass(b, Hq, Hs_lo + Hs_up, yl, 0.25))
        fams.append(dict(coef=0.25, H1=Hq, Q1l=u1, H2=Hr, Q2l=lC, A=yl, U=lC))
        # F2: coef 1/2, s plateau [lC, Bl - u0 - yl]
        Hs_lo2 = float(HM.harm(lC - ETA, lC).hi[0])
        extras = _up(extras + strip_mass(b, Hq, Hs_lo2, yl, 0.5))
        fams.append(dict(coef=0.5, H1=Hq, Q1l=u1, H2=Hr, Q2l=lC, A=lC, U=Bl - u0 - yl))
    lD = (Bl - yl) / 2.0
    if Bl > 3 * yl:
        HD = float(HM.harm(yl, lD).hi[0])
        Hs_lo = float(HM.harm(yl - ETA, yl).hi[0]); Hs_up = float(HM.harm(lD, lD + ETA).hi[0])
        extras = _up(extras + strip_mass(b, HD, Hs_lo + Hs_up, yl, 1.0 / 6 * (1 + 1e-15)))
        fams.append(dict(coef=1.0 / 6 * (1 + 1e-15), H1=HD, Q1l=lD, H2=HD, Q2l=lD, A=yl, U=lD))
        if Bl - 2 * yl > lD:
            Hs_lo2 = float(HM.harm(lD - ETA, lD).hi[0])
            extras = _up(extras + strip_mass(b, HD, Hs_lo2, yl, 0.5))
            fams.append(dict(coef=0.5, H1=HD, Q1l=lD, H2=HD, Q2l=lD, A=lD, U=Bl - 2 * yl))
    # repeated factors
    p0l = yl - ETA
    rep = _up(3.0 * (0.25 + 0.5 + 1.0 / 6 + 0.5) * float((I.exact(b) * I.exact(2 * DELTA).exp()
              * (I.exact(-p0l).exp() * 1.0000001 + 2.0 * I.exact(-a / 2).exp())).hi))
    mass_tot = _up(mass + extras + rep)
    # --- normalisation: V_N(z_s)/V_N(z) and local factors ---
    RV = HM.ratio_hi(zl, zsl)
    zz = I.exact(zl).exp()
    corr = float(((I.exact(b / zl) / (zz - 2.0)).exp() * (zz - 1.0) / (zz - 2.0)).hi)
    main = _up(mass_tot * RV * corr * (1.0 + Tps))
    # --- remainder ---
    v = HM.vlo(zl)
    J0, J1 = EX.mellin_J(DELTA, cW)
    Cs = Csnap
    rem = 0.0
    logpre = float((I.exact(2.0 * a) / I(_dn(v), _dn(v))).log().hi) - a / 2 + 1e-12
    for fm in fams:
        As, Bs = EX.best_zero_sum(fm['A'], fm['U'], ETA, ks * h / 2)
        T0 = _up(As * J1 + Bs * J0); T1 = _up(As * J0)
        lsq = 0.5 * math.log(fm['H1'] * fm['H2'])
        # sum over d>1 of [1 + s1 d^{-1/2} + s2 d^{-1}] (T0 + T1 log d)
        terms = []
        coefs = {0.0: 0.0, 0.5: float(np.logaddexp(fm['Q1l'] / 2, fm['Q2l'] / 2)) + 1e-12 - 0.5 * math.log(2),
                 1.0: (fm['Q1l'] + fm['Q2l']) / 2 - math.log(2)}
        for s in sig:
            Chat, Mhat = Cs[s]
            sc = (1 - s) * ks * h
            # sum_{d>1} d^{-s} <= Chat e^{sc} - 1 ; log moment <= h Mhat e^{sc}
            lC = math.log(max(Chat * math.exp(0) , 1e-300)) + sc
            lM = math.log(max(Mhat, 1e-300)) + sc + math.log(h)
            val_log = []
            # T0 * (C - 1): bound by T0*C
            val_log.append(math.log(T0) + lC)
            val_log.append(math.log(T1) + lM)
            for vl in val_log:
                terms.append(vl + coefs[s])
        tot = sum(math.exp(t + logpre + lsq) for t in terms)
        rem = _up(rem + fm['coef'] * tot * (1 + 1e-9))
    endpoint = float((I.exact(2.0 * b) * I.exact(zsl - a).exp() / I(_dn(v), _dn(v))).hi)
    out = dict(ks=ks, zsl=zsl, Tps=Tps, mass=mass, extras=extras, rep=rep, RV=RV, main=main,
               rem=rem, endpoint=endpoint, nfam=len(fams))
    if verbose:
        print(out)
    return out


if __name__ == '__main__':
    import time
    t = time.time()
    a, b, h = 310.0, 315.0, 0.25
    Z, Y = int(29.75 / h), int(102.25 / h)
    for th in (0.444, 0.452, 0.46):
        switched(a, b, h, Z, Y, th, pieces=[50.0, 70.0, 85.0], verbose=True)
    print('time', time.time() - t)
