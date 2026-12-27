"""Independent check for lesson A2.3.1 — every example result and answer-key answer
is recomputed from the problem statement with sympy."""
from sympy import symbols, expand, factor, solve, Rational, Eq, Poly, simplify

x, a, b, c = symbols('x a b c')

def vertex_of(expr):
    p = Poly(expand(expr), x)
    A, B, C = p.all_coeffs()
    h = -B / (2 * A)
    return (h, expr.subs(x, h))

def same(e1, e2):
    return simplify(expand(e1) - expand(e2)) == 0

def through(expr, pts):
    return all(expr.subs(x, px) == py for px, py in pts)

def fit3(pts):
    eqs = [Eq(a * px**2 + b * px + c, py) for px, py in pts]
    s = solve(eqs, [a, b, c])
    return s[a] * x**2 + s[b] * x + s[c]

# --- Example A: y = 2x^2 - 4x - 6 ---
fA = 2 * x**2 - 4 * x - 6
print("A vertex form", same(fA, 2 * (x - 1)**2 - 8))
print("A vertex", vertex_of(fA) == (1, -8))
print("A intercept form", same(fA, 2 * (x - 3) * (x + 1)))
print("A x-intercepts", sorted(solve(fA, x)) == [-1, 3])
print("A y-int & symmetric pt", fA.subs(x, 0) == -6 and fA.subs(x, 2) == -6)

# --- Example B: vertex (-3,4), through (-1,-4) ---
aB = solve(Eq(a * (-1 + 3)**2 + 4, -4), a)[0]
fB = aB * (x + 3)**2 + 4
print("B a = -2", aB == -2)
print("B standard form", same(fB, -2 * x**2 - 12 * x - 14))
print("B vertex", vertex_of(fB) == (-3, 4))

# --- Example C: intercepts -2, 5, through (3,-20) ---
aC = solve(Eq(a * (3 + 2) * (3 - 5), -20), a)[0]
fC = aC * (x + 2) * (x - 5)
print("C a = 2", aC == 2)
print("C standard form", same(fC, 2 * x**2 - 6 * x - 20))
print("C vertex", vertex_of(fC) == (Rational(3, 2), Rational(-49, 2)))

# --- Example D: three points ---
fD = fit3([(-1, 6), (1, 0), (3, 10)])
print("D equation", same(fD, 2 * x**2 - 3 * x + 1))

# --- Practice ---
# (b)
fb = -3 * x**2 + 12 * x - 5
print("(a) vertex form", same(fb, -3 * (x - 2)**2 + 7), "max 7", vertex_of(fb) == (2, 7))
# (c)
fc = 2 * x**2 - 2 * x - 24
print("(b) intercept form", same(fc, 2 * (x - 4) * (x + 3)),
      "intercepts", sorted(solve(fc, x)) == [-3, 4],
      "vertex", vertex_of(fc) == (Rational(1, 2), Rational(-49, 2)))
# (e)
ae = solve(Eq(a * (5 - 2)**2 - 9, 9), a)[0]
fe = ae * (x - 2)**2 - 9
print("(c) a=2", ae == 2, "standard", same(fe, 2 * x**2 - 8 * x - 1))
# (f)
af = solve(Eq(a * (-2 + 4) * (-2 - 1), 12), a)[0]
ff = af * (x + 4) * (x - 1)
print("(d) a=-2", af == -2, "standard", same(ff, -2 * x**2 - 6 * x + 8))
# (g)
fg = fit3([(1, 4), (2, 5), (4, 1)])
print("(e) equation", same(fg, -x**2 + 4 * x + 1))
# (h) arch: intercepts 0 and 12, vertex (6, 9)
ah = solve(Eq(a * 6 * (6 - 12), 9), a)[0]
fh = ah * x * (x - 12)
print("(f) a=-1/4", ah == Rational(-1, 4), "standard", same(fh, -Rational(1, 4) * x**2 + 3 * x),
      "vertex", vertex_of(fh) == (6, 9))
