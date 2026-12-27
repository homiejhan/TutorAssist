"""A2.2.8 check — inverses (sympy .inv()), singular detection, AX = B solutions.
2x2 formula and X = A^{-1}B checked against Stewart-PC §9.5 pp. 710 and 713."""
import sympy as sp
from sympy import Matrix as M, Rational as R, eye
x, y, z = sp.symbols('x y z')
res = []
def inv2(a, b, c, d):
    det = a*d - b*c
    return None if det == 0 else M([[d, -b], [-c, a]]) / det
A = M([[3, 5], [1, 2]])
res.append(("ExA", A.det() == 1 and inv2(3, 5, 1, 2) == M([[2, -5], [-1, 3]]) and A.inv() == M([[2, -5], [-1, 3]]) and A * A.inv() == eye(2)))
Mb = M([[2, 4], [3, 6]])
res.append(("ExB", Mb.det() == 0 and inv2(2, 4, 3, 6) is None and Mb.rref()[0].row(1) == M([[0, 0]])))
C = M([[1, 1, 1], [0, 1, 2], [1, 2, 4]])
res.append(("ExC", C.inv() == M([[0, -2, 1], [2, 3, -2], [-1, -1, 1]]) and C * C.inv() == eye(3)))
res.append(("ExD", A.inv() * M([1, 0]) == M([2, -1]) and A.inv() * M([4, 1]) == M([3, -1])
            and sp.solve([3*x + 5*y - 1, x + 2*y], [x, y]) == {x: 2, y: -1} and sp.solve([3*x + 5*y - 4, x + 2*y - 1], [x, y]) == {x: 3, y: -1}))
res.append(("(a)", M([[4, 7], [1, 2]]).inv() == M([[2, -7], [-1, 4]])))
res.append(("(b)", M([[2, -1], [4, 3]]).inv() == M([[R(3, 10), R(1, 10)], [R(-4, 10), R(2, 10)]])))
res.append(("(c)", M([[3, -6], [-2, 4]]).det() == 0 and M([[0, 5], [2, 0]]).inv() == M([[0, R(1, 2)], [R(1, 5), 0]])))
Ad = M([[1, 3], [2, 7]]); Bd = M([[7, -3], [-2, 1]])
res.append(("(d)", Ad * Bd == eye(2) and Bd * Ad == eye(2)))
Ae = M([[1, 2, 3], [0, 1, 4], [0, 0, 1]])
res.append(("(e)", Ae.inv() == M([[1, -2, 5], [0, 1, -4], [0, 0, 1]])))
res.append(("(f)", M([[4, 7], [1, 2]]).inv() * M([10, 3]) == M([-1, 2]) and sp.solve([4*x + 7*y - 10, x + 2*y - 3], [x, y]) == {x: -1, y: 2}))
res.append(("(g)", Ae.inv() * M([14, 9, 2]) == M([6, 1, 2]) and sp.solve([x + 2*y + 3*z - 14, y + 4*z - 9, z - 2], [x, y, z]) == {x: 6, y: 1, z: 2}))
res.append(("(h)", M([[2, 6], [1, 3]]).det() == 0 and sp.solve([2*x + 6*y - 10, x + 3*y - 5], [x, y], dict=True) == [{x: 5 - 3*y}] and sp.solve([2*x + 6*y - 10, x + 3*y - 4], [x, y], dict=True) == []))
for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
