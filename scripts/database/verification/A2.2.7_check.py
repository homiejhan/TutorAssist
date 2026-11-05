"""A2.2.7 check — Cramer's rule: every determinant recomputed with sympy from the system,
solutions by sympy.solve. Rule checked against Foerster-AT §4-3 p.121–122 (N_x/D, N_y/D)
and Larson-PWL §7.8 p.130 (|A| = 0 -> no solution or infinitely many)."""
import sympy as sp
from sympy import Matrix as M, Rational as R
x, y, z, k = sp.symbols('x y z k')
res = []
def cramer2(a, b, c, d, e, f):
    D = M([[a, b], [d, e]]).det(); Nx = M([[c, b], [f, e]]).det(); Ny = M([[a, c], [d, f]]).det()
    return D, Nx, Ny
D, Nx, Ny = cramer2(2, 5, 1, 3, -4, 13)
res.append(("ExA", (D, Nx, Ny) == (-23, -69, 23) and sp.solve([2*x + 5*y - 1, 3*x - 4*y - 13], [x, y]) == {x: 3, y: -1}))
A = M([[1, 1, 1], [2, -1, 3], [1, 2, -1]]); b = M([2, 9, -3])
def col_rep(A, b, j):
    N = A.copy(); N[:, j] = b; return N
dets = [A.det()] + [col_rep(A, b, j).det() for j in range(3)]
res.append(("ExB", dets == [5, 5, -5, 10] and sp.solve([x + y + z - 2, 2*x - y + 3*z - 9, x + 2*y - z + 3], [x, y, z]) == {x: 1, y: -1, z: 2}))
res.append(("ExC", cramer2(2, -3, 4, -4, 6, -8) == (0, 0, 0) and cramer2(2, -3, 4, -4, 6, 5)[:2] == (0, 39)
            and sp.solve([2*x - 3*y - 4, -4*x + 6*y + 8], [x, y], dict=True) != [] and sp.solve([2*x - 3*y - 4, -4*x + 6*y - 5], [x, y], dict=True) == []))
D, Nx, Ny = cramer2(1, 1, 32, 12, 7, 309)
res.append(("ExD", (D, Ny) == (-5, -75) and Ny / D == 15 and sp.solve([x + y - 32, 12*x + 7*y - 309], [x, y]) == {x: 17, y: 15}))
D, Nx, Ny = cramer2(3, 2, 12, 5, -2, 4)
res.append(("(a)", (D, Nx, Ny) == (-16, -32, -48) and sp.solve([3*x + 2*y - 12, 5*x - 2*y - 4], [x, y]) == {x: 2, y: 3}))
D, Nx, Ny = cramer2(4, 3, 7, 2, -5, 1)
res.append(("(b)", (D, Nx, Ny) == (-26, -38, -10) and sp.solve([4*x + 3*y - 7, 2*x - 5*y - 1], [x, y]) == {x: R(19, 13), y: R(5, 13)}))
A = M([[1, 2, -1], [3, -1, 2], [2, 1, 3]]); b = M([4, 3, 7])
dets = [A.det()] + [col_rep(A, b, j).det() for j in range(3)]
res.append(("(c)(d)", dets == [-20, -20, -40, -20] and sp.solve([x + 2*y - z - 4, 3*x - y + 2*z - 3, 2*x + y + 3*z - 7], [x, y, z]) == {x: 1, y: 2, z: 1}))
res.append(("(e)", cramer2(6, -9, 3, -4, 6, -2) == (0, 0, 0) and sp.solve([6*x - 9*y - 3, -4*x + 6*y + 2], [x, y], dict=True) != []))
res.append(("(f)", cramer2(6, -9, 3, -4, 6, 1)[:2] == (0, 27) and sp.solve([6*x - 9*y - 3, -4*x + 6*y - 1], [x, y], dict=True) == []))
D, Nx, Ny = cramer2(1, 1, 50, 4, 9, 300)
res.append(("(g)", (D, Nx, Ny) == (5, 150, 100) and sp.solve([x + y - 50, R(1, 5)*x + R(9, 20)*y - 15], [x, y]) == {x: 30, y: 20}))
res.append(("(h)", sp.solve(M([[k, 2], [3, 1]]).det(), k) == [6] and M([[5, 2], [4, 1]]).det() == -3 and sp.solve([6*x + 2*y - 5, 3*x + y - 4], [x, y], dict=True) == []))
for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
