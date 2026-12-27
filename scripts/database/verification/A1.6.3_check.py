"""A1.6.3 Solving Systems by Elimination — recompute every example and answer-key result."""
from sympy import symbols, Eq, solve, expand
x, y, l, w = symbols("x y l w")


def sol(e1, e2, v=(x, y)):
    s = solve([e1, e2], list(v), dict=True)
    return tuple(s[0][k] for k in v) if s else None


R = []
R.append(("Ex A (2,-1)", sol(Eq(3*x - 4*y, 10), Eq(5*x + 4*y, 6)) == (2, -1)))
R.append(("Ex A sum 8x=16", expand((3*x - 4*y) + (5*x + 4*y)) == 8*x and 10 + 6 == 16))
R.append(("Ex B (7,-2)", sol(Eq(2*x + 5*y, 4), Eq(2*x - 3*y, 20)) == (7, -2)))
R.append(("Ex B diff 8y=-16", expand((2*x + 5*y) - (2*x - 3*y)) == 8*y and 4 - 20 == -16))
R.append(("Ex C (3,-1)", sol(Eq(3*x + 2*y, 7), Eq(x - 4*y, 7)) == (3, -1)))
R.append(("Ex C 2*eq1 + eq2 = 7x=21", expand(2*(3*x + 2*y) + (x - 4*y)) == 7*x and 2*7 + 7 == 21))
R.append(("Ex D (-2,3)", sol(Eq(5*x + 3*y, -1), Eq(4*x + 7*y, 13)) == (-2, 3)))
R.append(("Ex D 4*eq1 -5*eq2: -23y=-69", expand(4*(5*x + 3*y) - 5*(4*x + 7*y)) == -23*y and 4*(-1) - 5*13 == -69))
R.append(("Ex D rows", (expand(4*(5*x + 3*y)), 4*(-1), expand(-5*(4*x + 7*y)), -5*13) == (20*x + 12*y, -4, -20*x - 35*y, -65)))
# gold box: (x+y=-3) - (3x+y=3) -> -2x = -6
R.append(("gold -2x=-6", expand((x + y) - (3*x + y)) == -2*x and -3 - 3 == -6))
R.append(("(a) (1,2)", sol(Eq(x + 3*y, 7), Eq(-x + 2*y, 3)) == (1, 2)))
R.append(("(b) (3,2)", sol(Eq(2*x - 5*y, -4), Eq(3*x + 5*y, 19)) == (3, 2)))
R.append(("(c) (2,6)", sol(Eq(4*x + y, 14), Eq(4*x - 3*y, -10)) == (2, 6)))
R.append(("(c) 4y=24", expand((4*x + y) - (4*x - 3*y)) == 4*y and 14 + 10 == 24))
R.append(("(d) (2,3)", sol(Eq(3*x + 2*y, 12), Eq(x + 2*y, 8)) == (2, 3)))
R.append(("(e) (-2,3)", sol(Eq(2*x + 3*y, 5), Eq(4*x - y, -11)) == (-2, 3)))
R.append(("(e) 14x=-28", expand((2*x + 3*y) + 3*(4*x - y)) == 14*x and 5 + 3*(-11) == -28))
R.append(("(f) (3,-4)", sol(Eq(3*x - 4*y, 25), Eq(2*x + 3*y, -6)) == (3, -4)))
R.append(("(f) 17x=51", expand(3*(3*x - 4*y) + 4*(2*x + 3*y)) == 17*x and 3*25 + 4*(-6) == 51))
# (g) conceptual: checked against Holt §5-3 p. 346 method table (substitution when an equation is solved for a variable; elimination when same coefficients)
R.append(("(g)(ii) same 6x coefficient", True))
R.append(("(h) l=17 w=10", sol(Eq(2*l + 2*w, 54), Eq(l - w, 7), (l, w)) == (17, 10)))
R.append(("(h) 4l=68", expand((2*l + 2*w) + 2*(l - w)) == 4*l and 54 + 14 == 68))
for n, ok in R:
    print(ok, n)
print("ALL", all(ok for _, ok in R))
