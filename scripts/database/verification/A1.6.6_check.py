"""A1.6.6 Graphing Linear Inequalities — recompute every example and answer-key claim."""
from sympy import symbols, Rational, solve, Eq, Lt, Le, Gt, Ge, simplify, solve_univariate_inequality
x, y = symbols("x y")


def si_form(lhs, rhs):
    """Solve a linear inequality lhs ? rhs for y: return (m, b) of boundary and whether it is y > / y < form."""
    # boundary line
    ex = solve(Eq(lhs, rhs), y)[0]
    return ex.coeff(x, 1), ex.coeff(x, 0)


def above(ineq_fn, pt_above, pt_below):
    """True if the inequality holds above the boundary (test with a point above) and fails below."""
    return bool(ineq_fn(*pt_above)) and not bool(ineq_fn(*pt_below))


R = []
# Example A
R.append(("Ex A (3,1) yes", 1 < 2*3 - 4))
R.append(("Ex A (-1,4) no", not (4 >= -(-1) + 5)))
R.append(("Ex A line points (3,2),(-1,6)", 2*3 - 4 == 2 and -(-1) + 5 == 6))
# Example B: y <= -2x+3, origin true, origin below line
R.append(("Ex B origin true", 0 <= -2*0 + 3))
R.append(("Ex B shade below", above(lambda a, b: b <= -2*a + 3, (0, 10), (0, -10)) is False and (-10 <= 3)))
# Example C: 2x-3y>6 -> y < 2/3x - 2; origin false; origin above line
R.append(("Ex C solved form", si_form(2*x - 3*y, 6) == (Rational(2, 3), -2)))
R.append(("Ex C y< form (below)", bool(2*0 - 3*(-10) > 6) and not bool(2*0 - 3*(10) > 6)))
R.append(("Ex C origin false", not (2*0 - 3*0 > 6)))
R.append(("Ex C origin above line", 0 > Rational(2, 3)*0 - 2))
# Example D(i): y > 2x - 1 ; (0,2) shaded, (2,0) not
R.append(("Ex D(i) (0,2) in", 2 > 2*0 - 1))
R.append(("Ex D(i) (2,0) out", not (0 > 2*2 - 1)))
# Example D(ii): 2x + 1.5y <= 24 -> y <= -4/3 x + 16; intercepts (0,16),(12,0); (6,4)
R.append(("Ex D(ii) solved", si_form(2*x + Rational(3, 2)*y, 24) == (-Rational(4, 3), 16)))
R.append(("Ex D(ii) x-int 12", solve(Eq(2*x, 24), x)[0] == 12))
R.append(("Ex D(ii) (6,4) 18<=24", 2*6 + 1.5*4 == 18 and 18 <= 24 and 4 <= -8 + 16))
# Practice
R.append(("(a) yes", 5 > 3*2 - 2 and 3*2 - 2 == 4))
R.append(("(b) no", not (0 <= -(-3) - 4) and -(-3) - 4 == -1))
R.append(("(c) boundary pts, origin true, above", Rational(1, 2)*0 - 2 == -2 and Rational(1, 2)*4 - 2 == 0 and (0 >= -2) and 0 > -2))
R.append(("(d) boundary pts, origin true, below", -3*0 + 1 == 1 and -3*1 + 1 == -2 and (0 < 1) and 0 < 1))
R.append(("(e) solved", si_form(x + 2*y, 4) == (-Rational(1, 2), 2)))
R.append(("(e) origin false & below line", not (0 + 0 > 4) and 0 < 2))
R.append(("(e) pts", -Rational(1, 2)*4 + 2 == 0))
R.append(("(f) solved", si_form(3*x - y, 3) == (3, -3)))
R.append(("(f) y<= form (below)", bool(3*0 - (-10) >= 3) and not bool(3*0 - 10 >= 3)))
R.append(("(f) origin false & above line", not (0 >= 3) and 0 > -3))
R.append(("(f) pts", 3*1 - 3 == 0))
# (g) graph is y >= -x + 2 drawn; (2,2): 2 >= 0
R.append(("(g) (2,2) in", 2 >= -2 + 2))
# (h) 1.5x + 3y <= 18 -> y <= -1/2 x + 6; intercepts (0,6),(12,0); combos
R.append(("(h) solved", si_form(Rational(3, 2)*x + 3*y, 18) == (-Rational(1, 2), 6)))
R.append(("(h) x-int 12", solve(Eq(Rational(3, 2)*x, 18), x)[0] == 12))
R.append(("(h) (4,2) 12<=18", 1.5*4 + 3*2 == 12 and 12 <= 18))
R.append(("(h) (6,3) 18<=18", 1.5*6 + 3*3 == 18 and 18 <= 18))
for n, ok in R:
    print(ok, n)
print("ALL", all(ok for _, ok in R))
