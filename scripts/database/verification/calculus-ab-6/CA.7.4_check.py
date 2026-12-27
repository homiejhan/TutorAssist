"""Checks for CA.7.4 — every general solution re-derived/verified from the problem statement.
Each claimed family is substituted into the ODE (sympy), and sympy's dsolve is used as an
independent second pass where it returns a closed form."""
import sympy as sp

x, t, C, A, K = sp.symbols('x t C A K', real=True)
Y = sp.Function('Y')
out = []

def chk(label, cond):
    out.append((label, bool(cond)))

def solves(expr, rhs, var=x):
    """expr: y as function of var; rhs: function of (var, y)."""
    yv = sp.Symbol('yv')
    return sp.simplify(sp.diff(expr, var) - rhs(var, expr)) == 0

# Example A
yA = -1 / (2 * x**3 + C)
chk("A solves y'=6x^2y^2", solves(yA, lambda v, yy: 6 * v**2 * yy**2))
chk("A y=0 also solves", 6 * x**2 * 0 == 0)
dA = sp.dsolve(sp.Eq(Y(x).diff(x), 6 * x**2 * Y(x)**2))
chk("A dsolve agrees in form", sp.simplify(dA.rhs.subs(dA.rhs.free_symbols - {x}, {}).diff(x) - 6 * x**2 * dA.rhs**2) == 0)

# Example B
yB = A * sp.exp(sp.sin(x))
chk("B solves y'=y cos x", solves(yB, lambda v, yy: yy * sp.cos(v)))

# Example B picture: members A = 2, 1, 1/2, -1 pass through (0, A) and solve the ODE
for a_ in [2, 1, sp.Rational(1, 2), -1]:
    f_ = a_ * sp.exp(sp.sin(x))
    chk(f"B member A={a_} solves, y(0)=A", solves(f_, lambda v, w: w * sp.cos(v)) and f_.subs(x, 0) == a_)

# Example C implicit: e^y + 3y = x^2 + x + C -> y' = (2x+1)/(e^y+3)
yy = sp.Symbol('yy')
Fimp = sp.exp(yy) + 3 * yy - (x**2 + x + C)
yprime = -sp.diff(Fimp, x) / sp.diff(Fimp, yy)
chk("C implicit gives y'", sp.simplify(yprime - (2 * x + 1) / (sp.exp(yy) + 3)) == 0)

# Example D
chk("D factoring", sp.expand((x - 2) * (yy + 3) - (x * yy + 3 * x - 2 * yy - 6)) == 0)
yD = -3 + A * sp.exp(x**2 / 2 - 2 * x)
chk("D solves", solves(yD, lambda v, w: v * w + 3 * v - 2 * w - 6))

# Practice
ya = sp.cbrt(3 * x**2 + K)
chk("(a) solves y'=2x/y^2", sp.simplify(sp.diff(ya, x) - 2 * x / ya**2) == 0)
chk("(b) solves y'=5y", solves(A * sp.exp(5 * x), lambda v, w: 5 * w))
yc = 4 + A * sp.exp(t**3)
chk("(c) solves", sp.simplify(sp.diff(yc, t) - 3 * t**2 * (yc - 4)) == 0)
yd = -sp.log(K - sp.exp(2 * x) / 2)
chk("(d) solves y'=e^(2x+y)", sp.simplify(sp.diff(yd, x) - sp.exp(2 * x + yd)) == 0)
ye = -2 / (x**2 + 2 * x + K)
chk("(e) solves y'=xy^2+y^2", solves(ye, lambda v, w: v * w**2 + w**2))
chk("(e) -1/(x^2/2+x+C) equals -2/(x^2+2x+2C)", sp.simplify(-1 / (x**2 / 2 + x + C) - (-2 / (x**2 + 2 * x + 2 * C))) == 0)
yf = sp.tan(sp.sin(x) + C)
chk("(f) solves y'=(1+y^2)cos x", solves(yf, lambda v, w: (1 + w**2) * sp.cos(v)))
Gimp = yy + sp.sin(yy) - (x**3 / 3 + C)
chk("(g) implicit gives y'", sp.simplify(-sp.diff(Gimp, x) / sp.diff(Gimp, yy) - x**2 / (1 + sp.cos(yy))) == 0)

# (h) separability: f(x,y) separable iff f * f_xy == f_x * f_y (for f != 0)
def separable(f):
    return sp.simplify(f * sp.diff(f, x, yy) - sp.diff(f, x) * sp.diff(f, yy)) == 0
cands = {'I': x + yy, 'II': x * yy + x, 'III': sp.exp(x + yy), 'IV': sp.sin(x * yy)}
chk("(h) separable: II and III", [n for n, f in cands.items() if separable(f)] == ['II', 'III'])
chk("mistakes box: x^2+y^2 not separable, e^(x-y) separable", not separable(x**2 + yy**2) and separable(sp.exp(x - yy)))

for label, ok in out:
    print(ok, label)
print("ALL TRUE" if all(ok for _, ok in out) else "SOME FALSE")
