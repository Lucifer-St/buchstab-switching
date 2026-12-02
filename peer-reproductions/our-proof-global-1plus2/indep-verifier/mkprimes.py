import numpy as np, math, time
t=time.time()
LIM = int(math.exp(20)) + 2   # 485165197
s = np.ones(LIM//2, dtype=np.bool_)   # s[i] <-> 2i+1
s[0] = False
r = int(math.isqrt(LIM)) + 1
for i in range(1, r//2 + 1):
    if s[i]:
        p = 2*i + 1
        s[p*p//2::p] = False
odd = 2*np.nonzero(s)[0] + 1
P = odd[odd <= LIM].astype(np.uint32)
import os; os.makedirs('data', exist_ok=True); np.save('data/oddprimes.npy', P)
print(len(P), P[:5], P[-1], time.time()-t)
