# GE.11.1 verification: intersect a line with a circle in coordinates (independent of r^2 = d^2 + (c/2)^2).
import math
from sympy import symbols, solve, Eq
ok = lambda a, b, e=1e-9: abs(a - b) < e
def chord_len(r, d):
    """circle x^2+y^2=r^2 cut by the line y = -d: intersection points from the quadratic."""
    x = symbols('x', real=True)
    xs = solve(Eq(x**2 + d**2, r**2), x)
    return float(abs(xs[0] - xs[1])) if len(xs) == 2 else 0.0
def dist_for_chord(r, c):
    """find d by bisection so that chord_len(r, d) = c (monotone decreasing in d)."""
    lo, hi = 0.0, r
    for _ in range(200):
        mid = (lo + hi) / 2
        if 2*math.sqrt(r*r - mid*mid) > c: lo = mid
        else: hi = mid
    return lo
# figures: points on circles
print(ok(math.hypot(-4, -3), 5), ok(math.hypot(-1.9641, 4.5981), 5, 1e-3), ok(math.hypot(4.9641, 0.5981), 5, 1e-3))
print(ok(math.dist((-1.9641, 4.5981), (4.9641, 0.5981)), 8, 1e-3), ok(math.hypot(1.5, 2.5981), 3, 1e-3))
print(ok(math.hypot(-3.3304, 5.4689), math.sqrt(41), 1e-3), ok(math.dist((-3.3304, 5.4689), (6.0665, 2.0487)), 10, 1e-3))
# Example A
print(ok(chord_len(13, 5), 24))
# Example B
print(ok(dist_for_chord(17, 30), 8, 1e-9))
# Example C: r from chord 10 at distance 4; EF at 6
r = math.hypot(4, 5); print(ok(r, math.sqrt(41)), ok(chord_len(r, 6), 2*math.sqrt(5)), round(2*math.sqrt(5), 1) == 4.5)
# Example D: circle through A(-12,0), B(12,0), T(0,8): center (0,k) with 144 + k^2 = (8-k)^2
k = symbols('k'); kk = solve(Eq(144 + k**2, (8 - k)**2), k)[0]; print(kk == -5, 8 - kk == 13)
# Practice
print(ok(dist_for_chord(10, 12), 8))                       # (b)
print(ok(chord_len(6.5, 2.5), 12))                         # (c)
print(ok(math.hypot(6, 8), 10), ok(chord_len(10, 6), 16))  # (d)
print(ok(chord_len(25, 7), 48), ok(chord_len(25, 20), 30)) # (e)
x = symbols('x'); xx = solve(Eq(3*x + 1, 5*x - 7), x)[0]; print(xx == 4, 2*(3*xx + 1) == 26)  # (f)
print(ok(math.hypot(12, 9), 15), ok(chord_len(15, 12), 18))  # (g)
print(ok(10 - dist_for_chord(10, 16), 4))                  # (h)
