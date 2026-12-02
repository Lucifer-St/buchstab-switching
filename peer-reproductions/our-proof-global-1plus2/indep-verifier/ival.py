"""Outward-rounded interval arithmetic on numpy float64.

Every IEEE-754 operation +,-,*,/,sqrt is correctly rounded (error <= 1/2 ulp of the
result).  After each such operation we widen the result by REL = 1e-15 (about 4.5 ulp)
relative plus TINY absolute, which dominates that error (TINY also covers underflow).
numpy's exp/log are not guaranteed correctly rounded; we widen those by RELT = 1e-12
relative (several thousand ulp), far above the documented error of libm/SIMD kernels.
Constants that need more care are computed with mpmath interval arithmetic (iv) and
rounded outward to float64.
"""
import numpy as np
import mpmath

REL = 1e-15
RELT = 1e-12
TINY = 1e-300


def _dn(x, r=REL):
    return x - np.abs(x) * r - TINY


def _up(x, r=REL):
    return x + np.abs(x) * r + TINY


class I:
    __slots__ = ("lo", "hi")
    __array_priority__ = 1000

    def __init__(self, lo, hi=None):
        if hi is None:
            hi = lo
        self.lo = np.asarray(lo, dtype=np.float64) if not np.isscalar(lo) else float(lo)
        self.hi = np.asarray(hi, dtype=np.float64) if not np.isscalar(hi) else float(hi)

    # ----- constructors -----
    @staticmethod
    def exact(x):
        """x must be exactly representable (int < 2**53, dyadic rational)."""
        return I(x, x)

    @staticmethod
    def frac(p, q):
        """Enclosure of the rational p/q."""
        v = p / q
        return I(_dn(v), _up(v))

    @staticmethod
    def mp(x):
        """Enclosure of an mpmath iv interval or mpf."""
        if isinstance(x, mpmath.ctx_iv.ivmpf):
            lo = float(mpmath.mpf(x.a)); hi = float(mpmath.mpf(x.b))
        else:
            lo = hi = float(x)
        return I(_dn(lo), _up(hi))

    # ----- arithmetic -----
    def __add__(self, o):
        o = _c(o)
        return I(_dn(self.lo + o.lo), _up(self.hi + o.hi))
    __radd__ = __add__

    def __neg__(self):
        return I(-self.hi, -self.lo)

    def __sub__(self, o):
        o = _c(o)
        return I(_dn(self.lo - o.hi), _up(self.hi - o.lo))

    def __rsub__(self, o):
        return _c(o) - self

    def __mul__(self, o):
        o = _c(o)
        a, b, c, d = self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi
        lo = np.minimum(np.minimum(a, b), np.minimum(c, d))
        hi = np.maximum(np.maximum(a, b), np.maximum(c, d))
        return I(_dn(lo), _up(hi))
    __rmul__ = __mul__

    def recip(self):
        if np.any((self.lo <= 0) & (self.hi >= 0)):
            raise ZeroDivisionError("interval contains 0")
        return I(_dn(1.0 / self.hi), _up(1.0 / self.lo))

    def __truediv__(self, o):
        return self * _c(o).recip()

    def __rtruediv__(self, o):
        return _c(o) * self.recip()

    def __pow__(self, n):
        assert isinstance(n, int) and n >= 0
        r = I(1.0, 1.0)
        for _ in range(n):
            r = r * self
        return r

    # ----- monotone functions -----
    def exp(self):
        return I(_dn(np.exp(self.lo), RELT), _up(np.exp(self.hi), RELT))

    def log(self):
        if np.any(self.lo <= 0):
            raise ValueError("log of nonpositive")
        lo = np.log(self.lo); hi = np.log(self.hi)
        return I(_dn(lo, RELT) - 1e-300, _up(hi, RELT) + 1e-300)

    def sqrt(self):
        if np.any(self.lo < 0):
            raise ValueError("sqrt of negative")
        return I(np.maximum(_dn(np.sqrt(self.lo)), 0.0), _up(np.sqrt(self.hi)))

    def pos(self):
        """max(0, x) applied to the interval."""
        return I(np.maximum(self.lo, 0.0), np.maximum(self.hi, 0.0))

    def hull(self, o):
        o = _c(o)
        return I(np.minimum(self.lo, o.lo), np.maximum(self.hi, o.hi))

    def maxwith(self, o):
        o = _c(o)
        return I(np.maximum(self.lo, o.lo), np.maximum(self.hi, o.hi))

    def minwith(self, o):
        o = _c(o)
        return I(np.minimum(self.lo, o.lo), np.minimum(self.hi, o.hi))

    def __getitem__(self, k):
        return I(self.lo[k], self.hi[k])

    def sum(self):
        """Sum of an interval vector (pairwise summation in numpy; error <= n*u*sum|x|)."""
        n = np.size(self.lo)
        slo = np.sum(self.lo); shi = np.sum(self.hi)
        pad = (n + 2) * 1.2e-16 * (np.sum(np.abs(self.lo)) + np.sum(np.abs(self.hi))) + TINY
        return I(slo - pad, shi + pad)

    def __repr__(self):
        return f"I[{self.lo!r}, {self.hi!r}]"


def _c(x):
    if isinstance(x, I):
        return x
    if isinstance(x, (int,)) and abs(x) < 2**53:
        return I(float(x), float(x))
    if isinstance(x, float):
        # only used for exactly representable constants; caller's responsibility
        return I(x, x)
    if isinstance(x, np.ndarray):
        return I(x, x)
    raise TypeError(f"cannot convert {type(x)} to interval")


mpmath.iv.prec = 120


def const(expr):
    """Evaluate a lambda on mpmath.iv and return an enclosing float interval."""
    return I.mp(expr(mpmath.iv))


LOG2 = const(lambda iv: iv.log(2))
PI = const(lambda iv: iv.pi)
EULER = const(lambda iv: iv.euler)
E = const(lambda iv: iv.e)


def ilog(x):
    """Enclosure of log of a positive exactly-representable float/int (scalar or array)."""
    return I.exact(x).log() if not isinstance(x, I) else x.log()


def iexp(x):
    return I.exact(x).exp() if not isinstance(x, I) else x.exp()
