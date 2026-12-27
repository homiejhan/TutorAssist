"""A1.6.2 Solving Systems by Substitution — recompute every example and answer-key result."""
from sympy import symbols, Eq, solve
x, y, m, t = symbols("x y m t")


def sol(e1, e2, v=(x, y)):
    s = solve([e1, e2], list(v), dict=True)
    return tuple(s[0][k] for k in v) if s else None


R = []
R.append(("Ex A (4,11)", sol(Eq(y, 3*x - 1), Eq(y, x + 7)) == (4, 11)))
R.append(("Ex B isolate x=1-3y", solve(Eq(x + 3*y, 1), x)[0] == 1 - 3*y))
R.append(("Ex B (4,-1)", sol(Eq(x + 3*y, 1), Eq(2*x - 5*y, 13)) == (4, -1)))
R.append(("Ex C isolate y=4x+7", solve(Eq(y - 4*x, 7), y)[0] == 4*x + 7))
R.append(("Ex C (-2,-1)", sol(Eq(2*x - 3*y, -1), Eq(y - 4*x, 7)) == (-2, -1)))
sD = sol(Eq(t, 36 + 8*m), Eq(t, 12*m), (m, t))
R.append(("Ex D (9,108)", sD == (9, 108)))
R.append(("Ex D 6 months 84 vs 72", (36 + 8*6, 12*6) == (84, 72) and 72 < 84))
R.append(("(a) (6,12)", sol(Eq(y, 2*x), Eq(y, x + 6)) == (6, 12)))
R.append(("(b) (3,0)", sol(Eq(y, x - 3), Eq(4*x + y, 12)) == (3, 0)))
R.append(("(c) (5,2)", sol(Eq(x, 2*y + 1), Eq(3*x - 4*y, 7)) == (5, 2)))
R.append(("(d) (4,2)", sol(Eq(x + 2*y, 8), Eq(3*x - y, 10)) == (4, 2)))
R.append(("(d) isolate", solve(Eq(x + 2*y, 8), x)[0] == 8 - 2*y))
R.append(("(e) (-2,1)", sol(Eq(2*x + y, -3), Eq(5*x - 2*y, -12)) == (-2, 1)))
R.append(("(e) isolate", solve(Eq(2*x + y, -3), y)[0] == -3 - 2*x))
R.append(("(f) (-4,1)", sol(Eq(3*y - 2*x, 11), Eq(x - 2*y, -6)) == (-4, 1)))
R.append(("(f) isolate", solve(Eq(x - 2*y, -6), x)[0] == 2*y - 6))
R.append(("(g) (2,-1)", sol(Eq(4*x - y, 9), Eq(3*x + 5*y, 1)) == (2, -1)))
R.append(("(g) isolate y=4x-9", solve(Eq(4*x - y, 9), y)[0] == 4*x - 9))
# (g) conceptual: only coefficient ±1 is -y in eq 1 — checked against Holt §5-2 p. 338 ("look for a coefficient of 1 or -1")
R.append(("(g) only ±1 coeff is y in eq1", [abs(c) for c in (4, -1, 3, 5)].count(1) == 1 and abs(-1) == 1))
sh = sol(Eq(t, 45 + 25*m), Eq(t, 40*m), (m, t))
R.append(("(h) (3,120)", sh == (3, 120)))
R.append(("(h) 10 months 295 vs 400", (45 + 25*10, 40*10) == (295, 400) and 295 < 400))
for n, ok in R:
    print(ok, n)
print("ALL", all(ok for _, ok in R))
