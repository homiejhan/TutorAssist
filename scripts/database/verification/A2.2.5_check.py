"""A2.2.5 check — augmented matrices: every row-reduction step recomputed with sympy
row operations from the stated system, and solutions by sympy.solve.
Row operations and echelon definitions checked against Stewart-PC §9.3 pp. 687–688;
'diagonalized' form against Foerster-AT §4-8 p. 147."""
import sympy as sp
from sympy import Matrix as M, Rational as R
x, y, z, t, a, b, c = sp.symbols('x y z t a b c')
res = []
def rowop(Mx, i, k, j):  # R_i + k R_j -> R_i
    N = Mx.copy(); N[i, :] = N[i, :] + k * N[j, :]; return N
def scale(Mx, i, k):
    N = Mx.copy(); N[i, :] = k * N[i, :]; return N
def swap(Mx, i, j):
    N = Mx.copy(); N.row_swap(i, j); return N
# Example A
A = M([[1, 2, 11], [3, -1, 5]])
A1 = rowop(A, 1, -3, 0); A2 = scale(A1, 1, R(-1, 7)); A3 = rowop(A2, 0, -2, 1)
res.append(("ExA", A1 == M([[1, 2, 11], [0, -7, -28]]) and A2 == M([[1, 2, 11], [0, 1, 4]]) and A3 == M([[1, 0, 3], [0, 1, 4]]) and sp.solve([x + 2*y - 11, 3*x - y - 5], [x, y]) == {x: 3, y: 4}))
# Example B
B = M([[1, 1, 1, 6], [2, -1, 1, 3], [1, 2, -1, 2]])
B1 = rowop(rowop(B, 1, -2, 0), 2, -1, 0); B2 = swap(B1, 1, 2); B3 = rowop(B2, 2, 3, 1); B4 = scale(B3, 2, R(-1, 7))
res.append(("ExB steps", B1 == M([[1, 1, 1, 6], [0, -3, -1, -9], [0, 1, -2, -4]]) and B3 == M([[1, 1, 1, 6], [0, 1, -2, -4], [0, 0, -7, -21]]) and B4[2, :] == M([[0, 0, 1, 3]])))
res.append(("ExB solution", sp.solve([x + y + z - 6, 2*x - y + z - 3, x + 2*y - z - 2], [x, y, z]) == {x: 1, y: 2, z: 3} and B.rref()[0] == M([[1, 0, 0, 1], [0, 1, 0, 2], [0, 0, 1, 3]])))
# Example C
for cval, expect in [(4, 'dep'), (5, 'inc')]:
    C = M([[1, 1, 1, 6], [1, -1, 1, 2], [1, 0, 1, cval]])
    C1 = rowop(rowop(C, 1, -1, 0), 2, -1, 0); C2 = scale(C1, 1, R(-1, 2)); C3 = rowop(C2, 2, 1, 1); C4 = rowop(C3, 0, -1, 1)
    ok = C1 == M([[1, 1, 1, 6], [0, -2, 0, -4], [0, -1, 0, cval - 6]]) and C3[2, :] == M([[0, 0, 0, cval - 4]]) and C4[0, :] == M([[1, 0, 1, 4]])
    sol = sp.solve([x + y + z - 6, x - y + z - 2, x + z - cval], [x, y, z], dict=True)
    ok = ok and ((sol == [{x: 4 - z, y: 2}]) if expect == 'dep' else (sol == []))
    res.append((f"ExC c={cval}", ok))
# Practice
res.append(("(a)", sp.solve([x - 4*y - 9, y + 2], [x, y]) == {x: 1, y: -2}))
Pb = M([[1, 3, 7], [2, -1, 0]])
res.append(("(b)", rowop(Pb, 1, -2, 0) == M([[1, 3, 7], [0, -7, -14]]) and Pb.rref()[0] == M([[1, 0, 1], [0, 1, 2]])))
Pc = M([[2, 1, 1], [4, 3, -1]])
Pc1 = rowop(Pc, 1, -2, 0); Pc2 = rowop(Pc1, 0, -1, 1); Pc3 = scale(Pc2, 0, R(1, 2))
res.append(("(c)", Pc1 == M([[2, 1, 1], [0, 1, -3]]) and Pc2 == M([[2, 0, 4], [0, 1, -3]]) and Pc3 == M([[1, 0, 2], [0, 1, -3]]) and sp.solve([2*x + y - 1, 4*x + 3*y + 1], [x, y]) == {x: 2, y: -3}))
Pd = M([[1, 1, -1, 2], [2, 3, 1, 8], [-1, 1, 2, 1]])
Pd1 = rowop(rowop(Pd, 1, -2, 0), 2, 1, 0); Pd2 = rowop(Pd1, 2, -2, 1)
res.append(("(d)", Pd1 == M([[1, 1, -1, 2], [0, 1, 3, 4], [0, 2, 1, 3]]) and Pd2[2, :] == M([[0, 0, -5, -5]]) and sp.solve([x + y - z - 2, 2*x + 3*y + z - 8, -x + y + 2*z - 1], [x, y, z]) == {x: 2, y: 1, z: 1}))
Pe = M([[1, 2, 1, 6], [2, 1, -1, -3], [1, -1, 1, 0]])
Pe1 = rowop(rowop(Pe, 1, -2, 0), 2, -1, 0); Pe2 = scale(Pe1, 1, R(-1, 3)); Pe3 = rowop(Pe2, 2, 3, 1); Pe4 = scale(Pe3, 2, R(1, 3))
Pe5 = rowop(Pe4, 1, -1, 2); Pe6 = rowop(Pe5, 0, -1, 2); Pe7 = rowop(Pe6, 0, -2, 1)
res.append(("(e)", Pe1 == M([[1, 2, 1, 6], [0, -3, -3, -15], [0, -3, 0, -6]]) and Pe2[1, :] == M([[0, 1, 1, 5]]) and Pe3[2, :] == M([[0, 0, 3, 9]]) and Pe5[1, :] == M([[0, 1, 0, 2]]) and Pe6[0, :] == M([[1, 2, 0, 3]]) and Pe7 == M([[1, 0, 0, -1], [0, 1, 0, 2], [0, 0, 1, 3]])))
Pf = M([[1, 1, 2, 4], [2, -1, 1, 2], [3, 0, 3, 6]])
Pf1 = rowop(rowop(Pf, 1, -2, 0), 2, -3, 0); Pf2 = scale(scale(Pf1, 1, R(-1, 3)), 2, R(-1, 3)); Pf3 = rowop(Pf2, 2, -1, 1); Pf4 = rowop(Pf3, 0, -1, 1)
solf = sp.solve([x + y + 2*z - 4, 2*x - y + z - 2, 3*x + 3*z - 6], [x, y, z], dict=True)
res.append(("(f)", Pf1 == M([[1, 1, 2, 4], [0, -3, -3, -6], [0, -3, -3, -6]]) and Pf2[1, :] == M([[0, 1, 1, 2]]) and Pf3[2, :] == M([[0, 0, 0, 0]]) and Pf4[0, :] == M([[1, 0, 1, 2]]) and solf == [{x: 2 - z, y: 2 - z}]))
Pg = M([[1, 1, 2, 4], [2, -1, 1, 2], [3, 0, 3, 7]])
Pg1 = rowop(rowop(Pg, 1, -2, 0), 2, -3, 0); Pg3 = rowop(Pg1, 2, -1, 1)
res.append(("(g)", Pg1[2, :] == M([[0, -3, -3, -5]]) and Pg3[2, :] == M([[0, 0, 0, 1]]) and 7 - 12 == -5 and -5 - (-6) == 1 and sp.solve([x + y + 2*z - 4, 2*x - y + z - 2, 3*x + 3*z - 7], [x, y, z], dict=True) == []))
Ph = M([[1, 1, 1, 60], [2, 5, 8, 240], [1, 0, -3, 0]])
Ph1 = rowop(rowop(Ph, 1, -2, 0), 2, -1, 0); Ph2 = rowop(scale(Ph1, 1, R(1, 3)), 2, 1, 1)
res.append(("(h)", Ph1 == M([[1, 1, 1, 60], [0, 3, 6, 120], [0, -1, -4, -60]]) and Ph2 == M([[1, 1, 1, 60], [0, 1, 2, 40], [0, 0, -2, -20]]) and sp.solve([a + b + c - 60, R(1, 10)*a + R(1, 4)*b + R(2, 5)*c - 12, a - 3*c], [a, b, c]) == {a: 30, b: 20, c: 10} and 20 * (R(1, 10)*30 + R(1, 4)*20 + R(2, 5)*10) == 240))
for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
