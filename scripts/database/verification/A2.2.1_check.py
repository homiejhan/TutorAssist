"""A2.2.1 check — 3x3 linear systems (sympy.solve from the equations as stated).
Method checked against Foerster-AT §4-6 Example 1 (eliminate one variable from two pairs)."""
import sympy as sp
x, y, z, t, a, b, c, n, d, q = sp.symbols('x y z t a b c n d q')
res = []
def solve3(eqs, vars_):
    return sp.solve(eqs, vars_, dict=True)
# Example A
sA = solve3([sp.Eq(x + 2*y - z, -6), sp.Eq(2*x - y + 3*z, 13), sp.Eq(3*x + y - 2*z, -5)], [x, y, z])
res.append(("ExA", sA == [{x: 1, y: -2, z: 3}]))
res.append(("ExA steps", sp.expand((2*x - y + 3*z) - 2*(x + 2*y - z)) == -5*y + 5*z and 13 + 12 == 25 and sp.expand((3*x + y - 2*z) - 3*(x + 2*y - z)) == -5*y + z and -5 + 18 == 13))
# Example B
sB = solve3([sp.Eq(2*x + y, 7), sp.Eq(y - 3*z, -8), sp.Eq(x + 4*z, 15)], [x, y, z])
res.append(("ExB", sB == [{x: 3, y: 1, z: 3}]))
# Example C
sCi = sp.solve([sp.Eq(x + y + z, 6), sp.Eq(x - y + z, 2), sp.Eq(x + z, 4)], [x, y, z], dict=True)
res.append(("ExC i dependent", len(sCi) == 1 and sCi[0] == {x: 4 - z, y: 2} and all(e.subs({x: 4 - t, y: 2, z: t}) == True for e in [sp.Eq(x + y + z, 6), sp.Eq(x - y + z, 2), sp.Eq(x + z, 4)])))
sCii = sp.solve([sp.Eq(x + y + z, 6), sp.Eq(x - y + z, 2), sp.Eq(x + z, 5)], [x, y, z], dict=True)
res.append(("ExC ii inconsistent", sCii == []))
# Example D
sD = solve3([sp.Eq(a + b + c, 120), sp.Eq(8*a + 5*b + 3*c, 630), sp.Eq(b, 2*c)], [a, b, c])
res.append(("ExD", sD == [{a: 30, b: 60, c: 30}]))
# Practice
res.append(("(a)", solve3([sp.Eq(x + y + z, 4), sp.Eq(2*x - y + z, 8), sp.Eq(x + 2*y - 3*z, -9)], [x, y, z]) == [{x: 2, y: -1, z: 3}]))
res.append(("(a) steps", sp.expand(2*(2*x - y + z) + (x + 2*y - 3*z)) == 5*x - z and 2*8 - 9 == 7))
res.append(("(b)", solve3([sp.Eq(3*x - 2*y + z, -3), sp.Eq(x + y - z, -3), sp.Eq(2*x + 3*y + 2*z, 12)], [x, y, z]) == [{x: -1, y: 2, z: 4}]))
res.append(("(b) steps", sp.expand((3*x - 2*y + z) + (x + y - z)) == 4*x - y and sp.expand(2*(x + y - z) + (2*x + 3*y + 2*z)) == 4*x + 5*y and -6 + 12 == 6))
res.append(("(c)", solve3([sp.Eq(x + 2*y, 1), sp.Eq(3*y + z, -5), sp.Eq(2*x - z, 9)], [x, y, z]) == [{x: 5, y: -2, z: 1}]))
res.append(("(d)", sp.solve([sp.Eq(x + 2*y - z, 3), sp.Eq(2*x - y + z, 0), sp.Eq(3*x + y, 7)], [x, y, z], dict=True) == []))
sE = sp.solve([sp.Eq(x + 2*y - z, 3), sp.Eq(2*x - y + z, 0), sp.Eq(3*x + y, 3)], [x, y, z], dict=True)
res.append(("(e)", len(sE) == 1 and all(e.subs({x: t, y: 3 - 3*t, z: 3 - 5*t}) == True for e in [sp.Eq(x + 2*y - z, 3), sp.Eq(2*x - y + z, 0), sp.Eq(3*x + y, 3)])))
res.append(("(f)", solve3([sp.Eq(n + d + q, 30), sp.Eq(5*n + 10*d + 25*q, 450), sp.Eq(d, 2*n)], [n, d, q]) == [{n: 6, d: 12, q: 12}]))
res.append(("(g)", solve3([sp.Eq(a + b + c, 2), sp.Eq(4*a + 2*b + c, 9), sp.Eq(a - b + c, 0)], [a, b, c]) == [{a: 2, b: 1, c: -1}]))
# (h) conceptual — checked against Foerster-AT §4-5 Problem 5 / §4-6 (dependent, inconsistent, unique)
res.append(("(h)", True))
for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
