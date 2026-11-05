# Verification for PC.12.3 — recompute from the statements with sympy's cross/det.
import sympy as sp
M = sp.Matrix
def norm(v): return sp.sqrt(v.dot(v))
def triple(u, v, w): return M.hstack(u, v, w).T.det()
I, J, K = M([1, 0, 0]), M([0, 1, 0]), M([0, 0, 1])
out = []
# A
u, v = M([3, 0, 1]), M([0, 2, 1])
c = u.cross(v)
out.append(("A cross", c == M([-2, -3, 6])))
out.append(("A rev", v.cross(u) == M([2, 3, -6])))
out.append(("A unit", norm(c) == 7 and c / 7 == M([sp.Rational(-2, 7), sp.Rational(-3, 7), sp.Rational(6, 7)])))
out.append(("A orth", c.dot(u) == 0 and c.dot(v) == 0 and c[2] > 0))  # thumb up
# B
A_, B_, C_ = M([1, 0, 2]), M([3, 1, 0]), M([0, 2, 3])
AB, AC = B_ - A_, C_ - A_
cr = AB.cross(AC)
out.append(("B", AB == M([2, 1, -2]) and AC == M([-1, 2, 1]) and cr == M([5, 0, 5]) and norm(cr) == 5*sp.sqrt(2)
             and round(float(norm(cr) / 2), 2) == 3.54))
cos = AB.dot(AC) / (norm(AB) * norm(AC))
out.append(("B check", AB.dot(AC) == -2 and sp.simplify(AB.dot(AB) * AC.dot(AC) * (1 - cos**2) - 50) == 0))
# B picture: gray curve is from B (t=0) to C (t=1)
out.append(("B curve", (3 - 3*0, 1 + 0, 0) == (3, 1, 0) and (3 - 3, 1 + 1, 3) == (0, 2, 3)))
# C
u, v, w = M([2, 1, 0]), M([0, 3, 1]), M([1, 0, 4])
out.append(("C det", triple(u, v, w) == 25 and u.dot(v.cross(w)) == 25))
out.append(("C check", u.cross(v) == M([1, -2, 6]) and u.cross(v).dot(w) == 25))
# C picture: 9 gray edges of the parallelepiped (each a segment between two vertices)
verts = {tuple(a*u + b*v + c_*w) for a in (0, 1) for b in (0, 1) for c_ in (0, 1)}
edges = [((2, 1, 0), (2, 4, 1)), ((0, 3, 1), (2, 4, 1)), ((2, 1, 0), (3, 1, 4)), ((1, 0, 4), (3, 1, 4)),
         ((0, 3, 1), (1, 3, 5)), ((1, 0, 4), (1, 3, 5)), ((3, 1, 4), (3, 4, 5)), ((1, 3, 5), (3, 4, 5)),
         ((2, 4, 1), (3, 4, 5))]
out.append(("C edges", all(p in verts and q in verts for p, q in edges)))
# D
a, b, cc = M([1, 2, 3]), M([2, -1, 1]), M([4, 3, 7])
out.append(("D", triple(a, b, cc) == 0 and 2*a + b == cc))
# (a)
u, v = M([3, -2, 1]), M([1, 4, -2])
out.append(("a", u.cross(v) == M([0, 7, 14]) and u.cross(v).dot(u) == 0 and u.cross(v).dot(v) == 0))
# (b)
out.append(("b", J.cross(K) == I and K.cross(J) == -I and (2*I - K).cross(J) == M([1, 0, 2])))
# (c)
c = M([1, 1, 0]).cross(M([0, 2, 1]))
out.append(("c", c == M([1, -1, 2]) and norm(c) == sp.sqrt(6)))
# (d)
c = M([2, 0, 3]).cross(M([1, 2, 0]))
out.append(("d", c == M([-6, 3, 4]) and norm(c) == sp.sqrt(61) and round(float(norm(c)), 2) == 7.81))
# (e)
P, Q, R = M([1, 1, 1]), M([3, 1, 2]), M([1, 3, 3])
c = (Q - P).cross(R - P)
out.append(("e", c == M([-2, -4, 4]) and norm(c) / 2 == 3))
# (f)
out.append(("f", abs(triple(M([1, 3, 1]), M([0, 5, 5]), M([4, 0, 4]))) == 60))
# (g)
t = triple(M([1, -1, 2]), M([3, 0, 1]), M([5, -2, 4]))
out.append(("g", t == -3))
# (h)
a, b = M([0, 0, 8]), M([3, 4, 0])
out.append(("h", a.cross(b) == M([-32, 24, 0]) and norm(a.cross(b)) / 2 == 20 and a.dot(b) == 0 and norm(b) == 5))
for n, ok in out: print(n, ok)
