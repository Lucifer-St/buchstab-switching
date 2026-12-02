import os
"""Cover driver: certify closed cells [a,b] of log N; prints one JSON line per cell."""
import sys, math, json, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ordinary as O
import switched as S


def params(a, b):
    h = 2.0 ** math.floor(math.log2(a / 1200.0))
    h = max(h, 0.125)
    Z = int(math.floor(0.096 * a / h)); Y = int(math.floor(0.33 * a / h))
    while Z * h + 3 * Y * h <= b + 1e-9:
        Y += 1
    w = max(0.025, a / 6000.0)
    zl, yl = Z * h, Y * h
    pcs = sorted(set(round((zl + (yl - zl) * f) / h) * h for f in (0.15, 0.3, 0.45, 0.6, 0.75, 0.9)))
    return h, Z, Y, w, pcs


import copy
import rosser as RS

_ITEMS = {}


def get_items(h, Zc):
    key = h
    if key not in _ITEMS or _ITEMS[key][0] < Zc:
        _ITEMS.clear()
        _ITEMS[key] = (Zc, RS.build_items(h, Zc, sigmas=(0.0, 0.5, 1.0)))
    zmax, items = _ITEMS[key]
    return [it for it in items if it.j <= Zc]


def one_pass(a, h, Z, thetas):
    sig = (0.0, 0.5, 1.0)
    zs = {th: S.zs_of(th, a, h) for th in thetas}
    Kord = int(math.floor(0.6 * a / h))
    K = max([Kord] + [k for k, _ in zs.values()])
    Zmax = max([Z] + [z for _, z in zs.values()])
    items = get_items(h, Zmax)
    gaps = RS.Gaps(K); mom = RS.Moments(K, sig, h)
    stops = sorted(set([Z] + [z for _, z in zs.values()]))
    snaps = {}
    i = 0
    for st in stops:
        while i < len(items) and items[i].j <= st:
            gaps.add(items[i]); mom.add(items[i], h); i += 1
        snaps[st] = (gaps.Tp.copy(), gaps.Tm.copy(),
                     {s: ([mom.C[s][0].copy(), mom.C[s][1].copy()], [mom.M[s][0].copy(), mom.M[s][1].copy()]) for s in sig})
    g = RS.Gaps(K); g.Tp, g.Tm = snaps[Z][0], snaps[Z][1]
    m = RS.Moments(K, (0.0,), h); m.C = {0.0: snaps[Z][2][0.0][0]}; m.M = {0.0: snaps[Z][2][0.0][1]}
    ordsnap = (g, m)
    swsnap = {}
    for th, (k, z) in zs.items():
        Tp = snaps[z][0]
        swsnap[th] = (float(Tp[k]), {s: (float(snaps[z][2][s][0][0][k]), float(snaps[z][2][s][1][0][k])) for s in sig})
    return ordsnap, swsnap


def cell(a, b, thetas=(0.44, 0.45, 0.46, 0.47, 0.48, 0.49, 0.50)):
    t0 = time.time()
    h, Z, Y, w, pcs = params(a, b)
    ordsnap, swsnap = one_pass(a, h, Z, thetas)
    od = O.ordinary_budget(a, b, h, Z, Y, snap=ordsnap)
    best = None; tried = []
    for th in thetas:
        sw = S.switched(a, b, h, Z, Y, th, pieces=pcs, w=w, snap=swsnap[th])
        net = od['budget'] - sw['main'] - sw['rem'] - sw['endpoint']
        tried.append((th, float(sw['main']), float(sw['rem']), float(net)))
        if best is None or net > best[0]:
            best = (float(net), th, sw)
    net, th, sw = best
    return dict(a=a, b=b, h=h, logz=Z * h, logy=Y * h, w=w, pieces=pcs, v=float(od['v']),
                K_lower=int(od['K_lower']), lower=float(od['lower']), half_upper=float(od['half_upper']),
                budget=float(od['budget']), theta=th, ks=sw['ks'], logzs=sw['zsl'], Tps=sw['Tps'],
                mass=float(sw['mass']), main=float(sw['main']), rem=float(sw['rem']), net=net,
                tried=tried, secs=round(time.time() - t0, 1))


if __name__ == '__main__':
    a, b = float(sys.argv[1]), float(sys.argv[2])
    r = cell(a, b)
    print(json.dumps(r))
