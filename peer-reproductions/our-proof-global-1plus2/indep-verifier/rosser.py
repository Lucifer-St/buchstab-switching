"""Discrete-cost Rosser weights: gap recurrences (T+, T-) and support moments.

Own derivation (independent of the authors' code):
  Each odd prime p gets cost j(p) = least j with p <= e^{j h}.  A squarefree d is read in
  decreasing prime order from capacity k.  The upper weight checks k_i > 3 j_i at odd depth i,
  the lower weight at even depth; a failed check removes the prefix and all extensions.
  With V = prod(1-g), V^+ = V(1+T^+), V^- = V(1-T^-), adding a group S of primes of one
  cost j, all larger than the old primes, gives (e_r = e_r(g|S), P = prod_S (1-g))
    T+_new(k) <= ( sum_{r <= R+(k)} e_r T^{(r)}(k - r j) + e_{R+(k)+1} ) / P,
    T-_new(k) <= ( sum_{r <= R-(k)} e_r T^{[r]}(k - r j) + e_{R-(k)+1} ) / P,
  where T^{(r)} = T+ for r even, T- for r odd; T^{[r]} = T- for r even, T+ for r odd;
  R+(k) = max r with k >= thr+(r),  thr+(r) = (2 floor((r-1)/2) + 3) j + 1  (r >= 1),
  R-(k) = max r with k >= thr-(r),  thr-(1) = 0, thr-(r) = (2 floor(r/2) + 2) j + 1 (r >= 2),
  and the e_{R+1} term is the alternating inclusion-exclusion tail (Bonferroni).
All arrays here are upper bounds of nonnegative quantities, rounded upward.
"""
import math
import numpy as np
from ival import I, _up, _dn, RELT
import primes as PR


def up(x):
    return _up(x)


def thr_up(r, j):
    return (2 * ((r - 1) // 2) + 3) * j + 1


def thr_lo(r, j):
    return 0 if r == 1 else (2 * (r // 2) + 2) * j + 1


def esym_bounds(m, rmax, exact_single=False):
    """upper bounds e_r <= m^r / r!, r = 0..rmax+1 (m an upper bound for sum g)."""
    e = [1.0]
    for r in range(1, rmax + 2):
        e.append(up(e[-1] * m / r))
    return e


class Item:
    """A group of primes with common cost j (possibly a single prime)."""
    __slots__ = ("j", "g_e", "Plo", "w_e", "single")

    def __init__(self, j, g_e, Plo, w_e):
        self.j = j; self.g_e = g_e; self.Plo = Plo; self.w_e = w_e


def build_items(h, Zlog_cost, sigmas=(), PIND=100000, nsub=16):
    """Items for all odd primes p <= e^{Zlog_cost*h}, in increasing order.

    Returns list of Item.  g_e: upper bounds of elementary symmetric e_r(g) as a callable
    (rmax) -> list; w_e[s]: same for the scaled moment weights p^{-s} e^{-(1-s) j h}
    and for s='cnt' (counts scaled by e^{-j h}).
    """
    P, G = PR.table()
    Zc = Zlog_cost
    # lower enclosures of e^{jh}
    jj = np.arange(Zc + 1, dtype=float)
    ee = np.minimum(jj * h, 700.0)     # only entries with jh <= 21 are used (exact table)
    Blo = I(ee, ee).exp().lo
    Bhi = I(ee, ee).exp().hi
    zlog = Zc * h
    items = []
    # exact region: primes <= min(e^20, z)
    if zlog <= PR.EXLOG:
        pmax_idx = np.searchsorted(P, Blo[Zc], side='right')
        # rigor: no prime in (Blo, Bhi] at the cutoff
        k2 = np.searchsorted(P, Bhi[Zc], side='right')
        assert k2 == pmax_idx, "prime too close to the cutoff"
    else:
        pmax_idx = len(P)
    Pex = P[:pmax_idx]
    jex = np.searchsorted(Blo, Pex, side='left')  # least j with p <= Blo[j]
    assert np.all(jex >= 1)
    # individual primes
    nind = np.searchsorted(Pex, PIND, side='right')
    for i in range(nind):
        p = Pex[i]; j = int(jex[i])
        g = up(1.0 / (p - 1.0))
        Plo = _dn(1.0 - g)
        w = {}
        for s in sigmas:
            # scaled weight p^{-s} e^{-(1-s) j h}
            val = I.exact(p).log() * (-s) - I.exact(j * h) * (1 - s)
            w[s] = val.exp().hi
        items.append(Item(j, ('single', g), Plo, {s: ('single', w[s]) for s in sigmas}))
    # grouped exact primes
    if nind < len(Pex):
        js = jex[nind:]
        Ps = Pex[nind:]
        Gs = G[nind:pmax_idx]
        bounds = np.flatnonzero(np.diff(js)) + 1
        starts = np.concatenate(([0], bounds)); ends = np.concatenate((bounds, [len(js)]))
        logPs = np.log(Ps)
        for a, b in zip(starts, ends):
            j = int(js[a])
            gsum = np.sum(Gs[a:b]); n = b - a
            m = _up(gsum, 1e-12)
            lp = np.sum(np.log1p(-Gs[a:b]))
            Plo = _dn(math.exp(_dn(lp, 1e-10)), 1e-12)
            w = {}
            for s in sigmas:
                # sum p^{-s} e^{-(1-s)jh} = sum exp(-s log p - (1-s) j h)
                vals = np.exp(-s * logPs[a:b] - (1 - s) * j * h)
                w[s] = ('group', _up(np.sum(vals), 1e-10))
            items.append(Item(j, ('group', m, float(Gs[a])), Plo, w))
    # analytic region (e^20, z]
    if zlog > PR.EXLOG:
        j0 = int(math.floor(PR.EXLOG / h))
        for j in range(j0 + 1, Zc + 1):
            u = max(PR.EXLOG, (j - 1) * h); v = j * h
            if v <= u:
                continue
            H = PR.harm_analytic(u, v)
            corr = _up(I.exact(-u).exp().hi * 1.0000001)   # 1/(e^u-1), u >= 20
            m = up(H.hi + corr)
            gmax = corr
            Plo = (I(-m, -m) / I(_dn(1.0 - gmax), _dn(1.0 - gmax))).exp().lo
            w = {}
            for s in sigmas:
                if s == 1.0:
                    tot = up(H.hi * 1.0)   # p^{-1} <= 1/p, scale e^0
                    w[s] = ('group', tot)
                    continue
                # subdivide (u,v] into nsub pieces: p^{-s} = p^{1-s}/p <= e^{(1-s)v_i}/p
                edges = np.linspace(u, v, nsub + 1)
                Hs = PR.harm_analytic(edges[:-1], edges[1:])
                fac = I((1 - s) * (edges[1:] - v), (1 - s) * (edges[1:] - v)).exp().hi
                tot = np.sum(Hs.hi * fac)
                if s == 0.0:
                    # also count bound via theta, scaled by e^{-v}
                    cnt = float(np.exp(PR.log_count_analytic_hi(u, v) - v) * (1 + 1e-12))
                    tot = min(tot, cnt)
                w[s] = ('group', _up(tot, 1e-12))
            items.append(Item(j, ('group', m, gmax), Plo, w))
    return items


def _evals(spec, rmax):
    if spec[0] == 'single':
        return [1.0, spec[1]] + [0.0] * rmax
    m = spec[1]
    return esym_bounds(m, rmax)


class Gaps:
    """T+ and T- arrays on k = 0..K."""

    def __init__(self, K):
        self.K = K
        self.Tp = np.zeros(K + 1)
        self.Tm = np.zeros(K + 1)

    def add(self, it):
        K, j = self.K, it.j
        k = np.arange(K + 1)
        # largest r with threshold <= K
        rmax = 1
        if it.g_e[0] == 'group':
            while thr_up(rmax + 1, j) <= K or thr_lo(rmax + 1, j) <= K:
                rmax += 1
        e = _evals(it.g_e, rmax)
        Tp, Tm = self.Tp, self.Tm
        newp = Tp.copy(); newm = Tm.copy()
        Rp = np.zeros(K + 1, dtype=int); Rm = np.zeros(K + 1, dtype=int)
        for r in range(1, rmax + 1):
            if e[r] == 0.0:
                break
            # upper
            t = thr_up(r, j)
            if t <= K:
                src = Tm if r % 2 == 1 else Tp
                sl = slice(t, K + 1)
                newp[sl] = up(newp[sl] + up(e[r] * src[t - r * j:K + 1 - r * j]))
                Rp[sl] = r
            # lower
            t = thr_lo(r, j)
            if t <= K:
                src = Tp if r % 2 == 1 else Tm
                sl = slice(t, K + 1)
                idx = np.maximum(k[sl] - r * j, 0)
                newm[sl] = up(newm[sl] + up(e[r] * src[idx]))
                Rm[sl] = r
        ea = np.array(e + [e[-1]])
        newp = up(newp + ea[Rp + 1])
        newm = up(newm + ea[Rm + 1])
        self.Tp = up(newp / it.Plo)
        self.Tm = up(newm / it.Plo)


class Moments:
    """Scaled support moments for the upper and lower weights.

    For each sigma: C[s][par](k) = e^{-(1-s) k h} * sum_{d in supp(k)} d^{-s}  (upper bound),
                    M[s][par](k) = e^{-(1-s) k h} * sum_{d in supp(k)} d^{-s} cost(d).
    par: 0 = upper weight, 1 = lower weight.
    """

    def __init__(self, K, sigmas, h):
        self.K = K
        self.sig = sigmas
        ks = np.arange(K + 1, dtype=float)
        # d = 1: scaled weight e^{-(1-s) k h}
        init = {s: I((-(1 - s) * h) * ks, (-(1 - s) * h) * ks).exp().hi for s in sigmas}
        self.C = {s: [init[s].copy(), init[s].copy()] for s in sigmas}
        self.M = {s: [np.zeros(K + 1), np.zeros(K + 1)] for s in sigmas}

    def add(self, it, h):
        K, j = self.K, it.j
        k = np.arange(K + 1)
        for s in self.sig:
            spec = it.w_e[s]
            rmax = 1
            if spec[0] == 'group':
                while thr_up(rmax + 1, j) <= K or thr_lo(rmax + 1, j) <= K:
                    rmax += 1
            e = _evals(spec, rmax)
            Cp, Cm = self.C[s]; Mp, Mm = self.M[s]
            nCp, nCm, nMp, nMm = Cp.copy(), Cm.copy(), Mp.copy(), Mm.copy()
            for r in range(1, rmax + 1):
                if e[r] == 0.0:
                    break
                t = thr_up(r, j)
                if t <= K:
                    sl = slice(t, K + 1); ix = slice(t - r * j, K + 1 - r * j)
                    srcC, srcM = (Cm, Mm) if r % 2 == 1 else (Cp, Mp)
                    nCp[sl] = up(nCp[sl] + up(e[r] * srcC[ix]))
                    nMp[sl] = up(nMp[sl] + up(e[r] * up(srcM[ix] + up(r * j * srcC[ix]))))
                t = thr_lo(r, j)
                if t <= K:
                    sl = slice(t, K + 1); idx = np.maximum(k[sl] - r * j, 0)
                    srcC, srcM = (Cp, Mp) if r % 2 == 1 else (Cm, Mm)
                    nCm[sl] = up(nCm[sl] + up(e[r] * srcC[idx]))
                    nMm[sl] = up(nMm[sl] + up(e[r] * up(srcM[idx] + up(r * j * srcC[idx]))))
            self.C[s] = [nCp, nCm]; self.M[s] = [nMp, nMm]
