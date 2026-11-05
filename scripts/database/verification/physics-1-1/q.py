"""Tiny unit-carrying quantity for the physics-1-1 check scripts.

Q(value, m=, kg=, s=) carries SI dimensions; * / ** combine them, + - require equal
dimensions (else raise). sf(x, n) rounds to n significant figures. same(a, b, n=3) is
True when a and b agree to n significant figures (and in dimensions when both are Q).
"""
import math


class Q:
    def __init__(self, v, m=0, kg=0, s=0):
        self.v = float(v)
        self.d = (m, kg, s)

    def _q(self, o):
        return o if isinstance(o, Q) else Q(o)

    def __mul__(self, o):
        o = self._q(o)
        return Q(self.v * o.v, *[a + b for a, b in zip(self.d, o.d)])

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = self._q(o)
        return Q(self.v / o.v, *[a - b for a, b in zip(self.d, o.d)])

    def __rtruediv__(self, o):
        return self._q(o) / self

    def __pow__(self, n):
        return Q(self.v ** n, *[a * n for a in self.d])

    def __add__(self, o):
        o = self._q(o)
        if o.d != self.d:
            raise ValueError(f"adding {self.d} to {o.d}")
        return Q(self.v + o.v, *self.d)

    __radd__ = __add__

    def __sub__(self, o):
        o = self._q(o)
        if o.d != self.d:
            raise ValueError(f"subtracting {o.d} from {self.d}")
        return Q(self.v - o.v, *self.d)

    def __rsub__(self, o):
        return self._q(o) - self

    def __neg__(self):
        return Q(-self.v, *self.d)

    def sqrt(self):
        return Q(math.sqrt(self.v), *[a / 2 for a in self.d])

    def __repr__(self):
        return f"Q({self.v:.6g}, m={self.d[0]}, kg={self.d[1]}, s={self.d[2]})"


def sf(x, n=3):
    if x == 0:
        return 0.0
    return round(x, -int(math.floor(math.log10(abs(x)))) + (n - 1))


def same(a, b, n=3):
    """a, b: Q or float. True if equal to n s.f. (and equal dimensions for two Qs)."""
    if isinstance(a, Q) and isinstance(b, Q) and a.d != b.d:
        return False
    av = a.v if isinstance(a, Q) else a
    bv = b.v if isinstance(b, Q) else b
    return sf(av, n) == sf(bv, n)


def dims(a, m=0, kg=0, s=0):
    return isinstance(a, Q) and a.d == (m, kg, s)


# handy units
M = Q(1, m=1)
KG = Q(1, kg=1)
S = Q(1, s=1)
MPS = M / S
MPS2 = M / S ** 2
N = KG * M / S ** 2
g = 9.8 * MPS2
