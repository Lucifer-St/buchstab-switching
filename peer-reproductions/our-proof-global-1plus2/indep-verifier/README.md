# Independent re-implementation: Global 1+2, finite range 189 <= log N <= 4600

This directory has a re-implementation of the finite sieve certificate in Section 4 of
Shen–Li, *The global 1+2 Goldbach conjecture* (repository `Our-Proof/The-global-1-plus-2-Goldbach-conjecture`,
commit `d5de7d8`), restricted to the linear-weight range `189 <= log N <= 4600`.

**How independent it is.** It was written only from `section-4/analytic-bounds.tex`. The author's
`section-4/verifier/*.py` and their internal review scripts (`review/V*_scripts`) were not opened.
Their run logs were used only for comparison, after our values had been computed. Our own
cell cover, sieve parameters (z, y, theta, pieces, grid) and arithmetic are chosen independently.

## What is shared with the manuscript (inputs taken as given)

1. GRH for Dirichlet L-functions (the same hypothesis as the manuscript).
2. The progression estimate (1) of the manuscript, taken from Grenié–Molteni (GRH):
   `|A_d - X/phi(d)| <= sqrt(N)(max(6.254, 0.5375 log d) + L/800)` for odd `d <= N^{3/5}`, `(d,N)=1`, `L >= 42.83`.
3. Lee–Nosal (RH): `|theta(x)-x| <= sqrt(x) log^2 x / 25` (`x >= 2657`), and
   `|sum_{p<=e^u} 1/p - log u - B_1| <= 3u e^{-u/2}/25` (`u >= log 24.4`).
4. The prime-moment bounds (2) for `P(e^t)/e^{2t}`, `t >= 8`. We re-derived these by partial summation from 3,
   and checked them numerically against the exact prime table for `8 <= t <= 20`.

Everything else, including the constant in the zero-counting lemma, was derived again here. That includes the
Rosser recurrences, the Chen inequality bookkeeping, the majorant, the Mellin bounds and the explicit-formula
bounds. Our zero-counting constant is `G = 8.5162`; the manuscript's (10) uses 12.

## Structure of the bound (units `X V_N(z)`, `X = N/2`)

`net = lower - (1/2) sum_q upper_q - squares - endpoints - main - remainder - endpoint(z_s)`

* `ordinary.py`: lower and upper Rosser sieves for `A`, `A_q` (`z < q <= y`), squares bounded elementarily,
  progression errors via (1) times the exact support count of the discrete-cost Rosser weights.
* `rosser.py`: gap recurrences `T^+`, `T^-` and support moments `sum d^{-sigma}`, `sum d^{-sigma} log d`.
  Small primes (<= 10^5) are added one at a time, and larger primes in cost bins with `e_r <= m^r/r!`.
  Each bin also carries a Bonferroni tail.
* `switched.py`: the triples `qrs` with one or zero medium primes, majorant `W_*` (smoothing `delta = 1/1024`,
  `J = 3` log-steps), and the upper Rosser sieve of `N - qrs` at level `e^{k_s h}`, `z_s = e^{h floor((k_s-1)/3)}`.
  * The principal mass is a 2D prime sum with exact harmonic masses (table to `e^20`) or RH bounds.
    It is made uniform over the cell by taking the leading term at `L = a` (it is decreasing in `L`) and the
    subtracted term at `L = b`.
  * The remainder uses Mellin factorisation into three prime sums. Two of them are bounded by character mean
    squares `(1 + Q/(2d)) H`, and the smoothed long sum by the explicit formula (`explicit.py`).
* `explicit.py`: zero sums with `alpha = 0.7`, the Fourier bounds `min(m0, 2/(A|v|), TV(phi')/v^2)`,
  trivial zeros, prime powers, and the integrals of the Mellin kernel.

## Arithmetic

numpy float64 with outward widening after every operation: relative `1e-15` (about 4.5 ulp) for IEEE `+ - * / sqrt`,
and `1e-12` for `exp`/`log`. Constants (`pi`, `log 2`) come from mpmath interval arithmetic.
A few scalar steps in the remainder use Python `math.log`/`math.exp` with a final relative widening of `1e-9`.
This is a rigorous-by-construction enclosure, conditional on the libm `exp`/`log` being accurate to `1e-12`
relative (they are accurate to a few ulp). It is not a formal proof and it is not a Lean certificate.

## Running

```
python3 mkprimes.py                       # odd primes <= e^20 (5 s)
python3 cover.py 310 315                  # one cell, prints JSON
python3 runcover.py 189 4600 out.jsonl 4  # full cover with 4 processes
```
