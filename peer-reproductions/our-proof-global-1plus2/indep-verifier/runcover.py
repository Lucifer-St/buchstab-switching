import os
import sys, json, math, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def width(a):
    return 2.0 ** math.floor(math.log2(a / 200.0))

def cells(lo, hi):
    out = []; a = lo
    while a < hi:
        w = width(a); b = min(a + w, hi)
        out.append((a, b)); a = b
    return out

def work(ab):
    import cover
    a, b = ab
    try:
        r = cover.cell(a, b)
        if r['net'] <= 0:
            m = (a + b) / 2
            return [work((a, m)), work((m, b))]
        return r
    except Exception as e:
        return dict(a=a, b=b, error=repr(e))

def flat(x):
    if isinstance(x, list):
        for y in x: yield from flat(y)
    else:
        yield x

if __name__ == '__main__':
    lo, hi, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
    cs = cells(lo, hi)
    print(len(cs), 'cells', flush=True)
    with mp.Pool(int(sys.argv[4]) if len(sys.argv) > 4 else 4) as pool, open(out, 'w') as f:
        for res in pool.imap(work, cs):
            for r in flat(res):
                r.pop('tried', None)
                f.write(json.dumps(r) + '\n'); f.flush()
