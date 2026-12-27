import math
import sympy as sp
from sympy import log, Rational as R, Interval, oo, S

x = sp.symbols('x', real=True)
out = []
def chk(name, cond):
    out.append((name, bool(cond)))

def solve(expr):
    I = sp.solve_univariate_inequality(expr, x, relational=False, domain=S.Reals)
    if isinstance(I, sp.Interval):
        I = sp.Interval(sp.nsimplify(sp.simplify(I.start)) if I.start.is_finite else I.start,
                        sp.simplify(sp.expand_log(I.end, force=True)) if I.end.is_finite else I.end,
                        I.left_open, I.right_open)
    return I

def approx_interval(sol, lo, hi, lo_open=True, hi_open=True, tol=5e-3):
    """compare a sympy Interval with numeric endpoints"""
    if not isinstance(sol, sp.Interval):
        return False
    ok_lo = (lo == -oo and sol.start == -oo) or (lo != -oo and sol.start != -oo and abs(float(sol.start) - lo) < tol)
    ok_hi = (hi == oo and sol.end == oo) or (hi != oo and sol.end != oo and abs(float(sol.end) - hi) < tol)
    return ok_lo and ok_hi and sol.left_open == lo_open and sol.right_open == hi_open

# Example A
chk("A(i) x>2", solve(3**(2*x-1) > 27) == Interval.open(2, oo))
chk("A(ii) x<=-4", solve(R(1, 2)**(x+1) >= 8) == Interval(-oo, -4))
chk("A(ii) checks", R(1, 2)**(-4) == 16 and not (R(1, 2) >= 8))
# Example B
sB = solve(200*R(85, 100)**x < 50)
chk("B t>8.53", approx_interval(sB, 8.53, oo, True, True))
chk("B ln0.85=-0.1625", round(math.log(0.85), 4) == -0.1625)
sB2 = solve(5*R(108, 100)**x > 12)
chk("B2 t>11.38", approx_interval(sB2, 11.38, oo, True, True))
chk("B checks", round(200*0.85**8, 1) == 54.5 and round(200*0.85**9, 1) == 46.3 and round(5*1.08**11, 2) == 11.66 and round(5*1.08**12, 2) == 12.59)
chk("B graph window", 200 <= 220 and 200*0.85**16 > 0)
# Example C
# numeric confirm of log inequality on a grid
grid = [i/100 for i in range(-300, 3000)]
ok = all(((g > 3 and math.log2(g-3) <= 4 + 1e-12) == (3 < g <= 19)) for g in grid)
chk("C(i) grid", ok)
ok = all(((2*g+1 > 0 and math.log(2*g+1)/math.log(1/3) > -2) == (-0.5 < g < 4)) for g in grid if abs(g-4) > 1e-9)
chk("C(ii) grid (-1/2,4)", ok)
chk("C checks", math.isclose(math.log2(16), 4) and math.isclose(math.log(3)/math.log(1/3), -1) and round(math.log(11)/math.log(1/3), 2) == -2.18)
# Example D
ok = all(((g > 3 and math.log10(g) + math.log10(g-3) < 1) == (3 < g < 5)) for g in grid if abs(g-5) > 1e-9)
chk("D grid (3,5)", ok)
chk("D quadratic", solve(x**2 - 3*x - 10 < 0) == Interval.open(-2, 5))
chk("D checks", round(math.log10(4), 3) == 0.602 and round(math.log10(18), 2) == 1.26)

# Practice
chk("(a) x<=2", solve(2**(x+3) <= 32) == Interval(-oo, 2))
chk("(b) x<-2", solve(R(1, 3)**(2*x) > 81) == Interval.open(-oo, -2))
chk("(c) t>=7.31", approx_interval(solve(7*R(105, 100)**x >= 10), 7.31, oo, False, True))
sd = solve(2**x > 3**(x-1))
chk("(d) x<2.71", approx_interval(sd, -oo, 2.71, True, True))
chk("(d) exact", abs(float(sd.end) - math.log(3)/(math.log(3)-math.log(2))) < 1e-9)
ok = all(((2*g-1 > 0 and math.log(2*g-1, 3) < 2) == (0.5 < g < 5)) for g in grid if abs(g-5) > 1e-9)
chk("(e) (1/2,5) grid", ok)
ok = all(((g+4 > 0 and math.log(g+4)/math.log(0.5) >= -3 - 1e-12) == (-4 < g <= 4)) for g in grid)
chk("(f) (-4,4] grid", ok)
ok = all(((g > 0 and math.log(g) + math.log(g+4) <= math.log(12) + 1e-12) == (0 < g <= 2)) for g in grid)
chk("(g) (0,2] grid", ok)
sh = solve(28000*R(85, 100)**x < 10000)
chk("(h) t>6.34", approx_interval(sh, 6.34, oo, True, True))
chk("(h) values", round(28000*0.85**6, 2) == 10560.19 and round(28000*0.85**7, 2) == 8976.16)

for n, ok in out:
    print(ok, n)
print("ALL TRUE" if all(ok for _, ok in out) else "SOME FALSE")
