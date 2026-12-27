# A1.9.4 Factoring ax^2+bx+c — recompute every example and answer from the problem statements
from sympy import symbols, expand, factor, factor_list
x, y = symbols('x y')
items = {
 "Ex A": (6*x**2+17*x+5, (3*x+1)*(2*x+5)), "Ex B": (4*x**2+4*x-15, (2*x+5)*(2*x-3)),
 "Ex C": (-6*x**2+3*x+9, -3*(x+1)*(2*x-3)), "Ex D prime": (3*x**2+4*x+2, None),
 "(a)": (3*x**2+10*x+8, (3*x+4)*(x+2)), "(b)": (2*x**2-7*x+6, (2*x-3)*(x-2)),
 "(c)": (5*y**2+13*y-6, (5*y-2)*(y+3)), "(d)": (6*x**2-11*x-10, (3*x+2)*(2*x-5)),
 "(e)": (18*x**2+3*x-6, 3*(3*x+2)*(2*x-1)), "mistake GCF": (12*x**2+10*x-8, 2*(3*x+4)*(2*x-1)), "(f) prime": (4*x**2+9*x+3, None),
 "(g)": (-3*x**2+14*x-8, -(3*x-2)*(x-4)), "(h)": (8*x**2+14*x+3, (4*x+1)*(2*x+3)),
}
for k, (p, f) in items.items():
    ok = (factor(p) == p) if f is None else (expand(f) == expand(p) and factor(p) == factor(f))
    print(ok, k)
