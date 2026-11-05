"""A2.2.3 check — matrix sums, differences, scalar multiples (sympy Matrix).
Definitions checked against Stewart-PC §9.4 p.699 (sum, difference, scalar product; same dimension)."""
import sympy as sp
from sympy import Matrix as M, Rational as R
x, y = sp.symbols('x y')
res = []
W1 = M([[12, 20, 15], [6, 9, 10]]); W2 = M([[14, 18, 11], [8, 12, 7]])
res.append(("ExA", W1.shape == (2, 3) and W1[1, 2] == 10 and W1 + W2 == M([[26, 38, 26], [14, 21, 17]]) and W2 - W1 == M([[2, -2, -4], [2, 3, -3]])))
A = M([[3, -1], [0, 4]]); B = M([[-2, 5], [1, 6]])
res.append(("ExB", -3 * B == M([[6, -15], [-3, -18]]) and 2 * A - 3 * B == M([[12, -17], [-3, -10]])))
res.append(("ExC", sp.solve([sp.Eq(2 * x - 1, 7), sp.Eq(y + 3, -2)], [x, y]) == {x: 4, y: -5}))
A2 = M([[1, -4], [2, 0]]); B2 = M([[5, 1], [-8, 9]])
X = (A2 + B2) / 3
res.append(("ExD", X == M([[2, -1], [-2, 3]]) and 3 * X - A2 == B2))
# Practice
A = M([[4, -2, 0], [1, 3, -5]]); B = M([[-1, 6, 2], [0, -3, 4]]); C = M([[2, 7], [-1, 0]]); D = M([[3, -4], [5, 1]])
res.append(("(a)", A.shape == (2, 3) and C.shape == (2, 2) and A[1, 2] == -5 and B[0, 1] == 6))
res.append(("(b)", A + B == M([[3, 4, 2], [1, 0, -1]]) and A - B == M([[5, -8, -2], [1, 6, -9]])))
res.append(("(c)", -2 * B == M([[2, -12, -4], [0, 6, -8]]) and 3 * A + 2 * B == M([[10, 6, 4], [3, 3, -7]])))
res.append(("(d)", sp.solve([sp.Eq(3 * x + 2, 11), sp.Eq(5 - y, 12)], [x, y]) == {x: 3, y: -7}))
res.append(("(e)", A.shape != C.shape and C - 2 * D == M([[-4, 15], [-11, -2]])))
Xf = (D - C) / 2
res.append(("(f)", Xf == M([[R(1, 2), R(-11, 2)], [3, R(1, 2)]]) and 2 * Xf + C == D))
M1 = M([[820, 410], [560, 300]]); M2 = M([[900, 380], [620, 340]])
avg = (M1 + M2) / 2
res.append(("(g)", M1 + M2 == M([[1720, 790], [1180, 640]]) and avg == M([[860, 395], [590, 320]]) and max(avg) == 860 and avg[0, 0] == 860))
res.append(("(h)", C - D == M([[-1, 11], [-6, -1]]) and D - C == M([[1, -11], [6, 1]]) and D - C == -(C - D) and C - D != D - C))
for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
