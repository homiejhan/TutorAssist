"""A2.2.4 check — matrix products (sympy). Definition checked against Stewart-PC §9.4 p.701
(inner product of row i and column j; dimensions (m x n)(n x k))."""
import sympy as sp
from sympy import Matrix as M, Rational as R, eye
x, y = sp.symbols('x y')
res = []
A = M([[2, -1], [3, 0]]); B = M([[1, 4, -2], [0, 5, 3]])
res.append(("ExA", A * B == M([[2, 3, -7], [3, 12, -6]]) and B.shape[1] != A.shape[0]))
A = M([[1, 2], [3, 4]]); B = M([[0, 1], [2, -1]])
res.append(("ExB", A * B == M([[4, -1], [8, -1]]) and B * A == M([[3, 4], [-1, 0]]) and A * B != B * A and A * eye(2) == A))
A = M([[2, -1], [1, 3]])
res.append(("ExC", A * M([5, 5]) == M([5, 20]) and sp.solve([sp.Eq(2*x - y, 5), sp.Eq(x + 3*y, 10)], [x, y]) == {x: R(25, 7), y: R(15, 7)} and A * M([R(25, 7), R(15, 7)]) == M([5, 10])))
Q = M([[30, 50, 20], [25, 40, 35]]); P = M([4, R(5, 2), 6])
res.append(("ExD", Q * P == M([365, 410])))
res.append(("gold", (M([[1, 2], [3, 4]]) * M([[5, 6], [7, 8]]))[0, 0] == 19))
# Practice
def defined(a, b): return a[1] == b[0]
res.append(("(a)", defined((3,2),(2,4)) and not defined((2,4),(3,2)) and defined((2,4),(4,3)) and defined((4,3),(3,2)) and not defined((3,2),(4,3))))
res.append(("(b)", M([[1, -2], [0, 3]]) * M([[4, 1], [-1, 2]]) == M([[6, -3], [-3, 6]])))
res.append(("(c)", M([[1, 2, 3], [-1, 0, 4]]) * M([2, -1, 1]) == M([3, 2])))
A = M([[2, 0], [1, 1]]); B = M([[1, 1], [0, 2]])
res.append(("(d)", A * B == M([[2, 2], [1, 3]]) and B * A == M([[3, 1], [2, 2]]) and A * B != B * A))
A = M([[1, 1], [0, 1]])
res.append(("(e)", A**2 == M([[1, 2], [0, 1]]) and A**3 == M([[1, 3], [0, 1]]) and eye(2) * A == A))
Af = M([[3, 2], [1, -4]])
res.append(("(f)", Af * M([1, 2]) == M([7, -7]) and sp.solve([sp.Eq(3*x + 2*y, 7), sp.Eq(x - 4*y, -5)], [x, y]) == {x: R(9, 7), y: R(11, 7)}))
res.append(("(g)", M([[140, 60], [210, 95]]) * M([12, 8]) == M([2160, 3280])))
res.append(("(h)", not defined((4,2),(4,2)) and all(defined((n,n),(n,n)) for n in range(1,6)) and defined((2,3),(3,2)) and defined((3,2),(2,3))
            and all(defined((m,n),(n,m)) and defined((n,m),(m,n)) for m in range(1,5) for n in range(1,5))))
for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
