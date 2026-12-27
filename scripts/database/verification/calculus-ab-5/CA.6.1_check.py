from sympy import *
t = symbols('t', real=True)
def pw(pts):
    """piecewise-linear function through the points"""
    pieces = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        pieces.append((Rational(y0) + Rational(y1 - y0, x1 - x0) * (t - x0), (t >= x0) & (t <= x1)))
    return Piecewise(*pieces, (0, True))
def I(f, a, b): return integrate(f, (t, a, b))
# graph formulas used in the [graph] blocks match the described shapes
vA = pw([(0, 0), (4, 6), (10, 6), (12, 0)])
gA = 18 - Rational(3, 4)*t - Rational(3, 4)*Abs(t - 4) - Rational(3, 2)*Abs(t - 10)
print(all(simplify(vA.subs(t, s) - gA.subs(t, s)) == 0 for s in [0, 1, 4, 7, 10, 11, 12]))
# Example A: 54
print(I(vA, 0, 12) == 54)
# Example B
vB = 4 - 2*t
print(solve(vB, t) == [2])
print(I(vB, 0, 5) == -5, I(Abs(vB), 0, 5) == 13, 3 + I(vB, 0, 5) == -2)
# Example C
u = symbols('u', real=True)
r = sqrt(16 - u**2)   # shift t - 4 = u: same area over u in [-4, 4]
print(simplify(integrate(r, (u, -4, 4)) - 8*pi) == 0, abs(N(Integral(sqrt(16 - (t-4)**2), (t, 0, 8))) - N(8*pi)) < 1e-9, abs(float(10 + 8*pi) - 35.1) < 0.05)
# Practice graph
vP = pw([(0, 0), (2, 4), (6, 4), (8, 0), (10, -4), (12, -4)])
gP = -2 + t - Abs(t - 2) - Abs(t - 6) + Abs(t - 10)
print(all(simplify(vP.subs(t, s) - gP.subs(t, s)) == 0 for s in [0, 1, 2, 5, 6, 7, 8, 9, 10, 11, 12]))
print(I(vP, 0, 6) == 20)                     # (a)
print(I(vP, 0, 12) == 12)                    # (b)
print(I(Abs(vP), 0, 12) == 36)               # (c)
print(5 + I(vP, 0, 12) == 17, 5 + I(vP, 0, 8) == 29)  # (d)
print(max(range(0, 13), key=lambda s: I(vP, 0, s)) == 8)
# (e)
rate = Piecewise((-12, t < 15), (-8, True))
print(I(rate, 0, 25) == -260, 500 + I(rate, 0, 25) == 240)
# (f)
Tp = 3 - t
print(I(Tp, 0, 6) == 0, I(Tp, 0, 3) == Rational(9, 2))
# (g) conceptual: (gal/hr)(hr) = gal — checked against Demana §6.1 "Keeping Track of Units"
print(True)
# (h)
L = sqrt(36 - t**2)
print(simplify(I(L, 0, 6) - 9*pi) == 0, abs(float(9*pi) - 28.3) < 0.05)
