#!/usr/bin/env python3
"""A1.13.4 Linear, Quadratic, and Exponential Models — recompute every classification, model and prediction
from the data (Holt-A1 §9-4 / Ch. 9 Ext. table: linear = constant 1st differences, quadratic = constant 2nd
differences, exponential = constant ratio, given constant change in x)."""
from fractions import Fraction as F
import sympy as sp

X = sp.symbols('x')


def classify(pairs):
    xs = [F(p[0]) for p in pairs]
    ys = [F(p[1]) for p in pairs]
    assert len({xs[i + 1] - xs[i] for i in range(len(xs) - 1)}) == 1, "x not evenly spaced"
    d1 = [ys[i + 1] - ys[i] for i in range(len(ys) - 1)]
    d2 = [d1[i + 1] - d1[i] for i in range(len(d1) - 1)]
    rat = [ys[i + 1] / ys[i] for i in range(len(ys) - 1)] if all(ys) else []
    if len(set(d1)) == 1:
        return "linear", d1, d2, rat
    if len(set(d2)) == 1:
        return "quadratic", d1, d2, rat
    if rat and len(set(rat)) == 1:
        return "exponential", d1, d2, rat
    return "none", d1, d2, rat


def fits(expr, pairs):
    return all(sp.nsimplify(expr.subs(X, sp.Rational(p[0]))) == sp.Rational(p[1]) for p in pairs)


# Example A
s1 = [(0, 2), (1, 5), (2, 8), (3, 11)]
s2 = [(-2, 9), (-1, 3), (0, 1), (1, 3), (2, 9)]
s3 = [(0, 1), (1, 2), (2, 4), (3, 8)]
k, d1, d2, r = classify(s1); print("ExA-1", k == "linear" and d1 == [3, 3, 3] and fits(3 * X + 2, s1))
k, d1, d2, r = classify(s2); print("ExA-2", k == "quadratic" and d1 == [-6, -2, 2, 6] and d2 == [4, 4, 4] and fits(2 * X ** 2 + 1, s2))
k, d1, d2, r = classify(s3); print("ExA-3", k == "exponential" and r == [2, 2, 2] and fits(2 ** X, s3))
# Example B
b1 = [(0, 5), (1, 8), (2, 11), (3, 14)]
b2 = [(0, 1), (2, 5), (4, 17), (6, 37)]
b3 = [(0, 640), (1, 160), (2, 40), (3, 10)]
k, d1, d2, r = classify(b1); print("ExB-1", k == "linear" and d1 == [3, 3, 3] and fits(3 * X + 5, b1))
k, d1, d2, r = classify(b2); print("ExB-2", k == "quadratic" and d1 == [4, 12, 20] and d2 == [8, 8] and fits(X ** 2 + 1, b2))
k, d1, d2, r = classify(b3); print("ExB-3", k == "exponential" and d1 == [-480, -120, -30] and d2 == [360, 90] and r == [F(1, 4)] * 3 and fits(640 * sp.Rational(1, 4) ** X, b3))
# Example C
c = [(0, 1500), (1, 1800), (2, 2160), (3, 2592)]
k, d1, d2, r = classify(c)
pred = 1500 * 1.2 ** 12
print("ExC", k == "exponential" and r == [F(6, 5)] * 3 and fits(1500 * sp.Rational(6, 5) ** X, c) and round(pred) == 13374 and round(1.2 ** 12, 4) == 8.9161)
print("ExC-pct", F(6, 5) - 1 == F(20, 100))
# Example D
d = [(-2, 10), (-1, 4), (0, 2), (1, 4), (2, 10)]
k, d1, d2, r = classify(d)
a = sp.solve(sp.Eq(sp.Symbol('a') * 1 ** 2 + 2, 4))[0]
print("ExD", k == "quadratic" and d1 == [-6, -2, 2, 6] and d2 == [4, 4, 4] and a == 2 and fits(2 * X ** 2 + 2, d))
# gold box
print("gold", fits(2 ** X, [(0, 1), (1, 2), (3, 8)]) and [F(2, 1), F(8, 2)] == [2, 4])

# Practice
pa = [(0, 1), (1, 3), (2, 9), (3, 27)]
k, d1, d2, r = classify(pa); print("(a)", k == "exponential" and r == [3, 3, 3] and fits(3 ** X, pa))
pb = [(-2, 7), (-1, 4), (0, 1), (1, -2), (2, -5)]
k, d1, d2, r = classify(pb); print("(b)", k == "linear" and d1 == [-3] * 4 and fits(-3 * X + 1, pb))
pc = [(-2, 13), (-1, 7), (0, 5), (1, 7), (2, 13)]
k, d1, d2, r = classify(pc); print("(c)", k == "quadratic" and d1 == [-6, -2, 2, 6] and d2 == [4, 4, 4] and fits(2 * X ** 2 + 5, pc))
pd = [(0, F(1, 2)), (1, 2), (2, 8), (3, 32)]
k, d1, d2, r = classify(pd); print("(d)", k == "exponential" and d1 == [F(3, 2), 6, 24] and d2 == [F(9, 2), 18] and r == [4, 4, 4] and fits(sp.Rational(1, 2) * 4 ** X, pd))
pe = [(0, 12), (1, 18), (2, 27), (3, F(81, 2))]
k, d1, d2, r = classify(pe); print("(e)", k == "exponential" and r == [F(3, 2)] * 3 and fits(12 * sp.Rational(3, 2) ** X, pe) and 12 * F(3, 2) ** 3 == F(81, 2) and F(3, 2) ** 3 == F(3375, 1000))
pf = [(1, F(9, 4)), (2, F(9, 2)), (3, F(27, 4)), (4, 9)]
k, d1, d2, r = classify(pf); print("(f)", k == "linear" and d1 == [F(9, 4)] * 3 and fits(sp.Rational(9, 4) * X, pf) and F(9, 4) * 7 == F(63, 4) == F(1575, 100))
pg = [(0, 400), (1, 600), (2, 900), (3, 1350)]
k, d1, d2, r = classify(pg)
w8 = 400 * F(3, 2) ** 8
print("(g)", k == "exponential" and r == [F(3, 2)] * 3 and fits(400 * sp.Rational(3, 2) ** X, pg) and w8 == F(102515625, 10000) and round(float(w8)) == 10252 and F(3, 2) ** 8 == F(2562890625, 100000000))
# (h) conceptual: (i) constant amount added -> linear; (ii) constant factor -> exponential (Holt-A1 §9-4 ex. 28);
# (iii) check the ball heights numerically
ph = [(0, 6), (1, 14), (2, 18), (3, 18), (4, 14), (5, 6)]
k, d1, d2, r = classify(ph); print("(h-iii)", k == "quadratic" and d1 == [8, 4, 0, -4, -8] and d2 == [-4] * 4)
print("(h-i-ii)", classify([(0, 1000), (1, 1150), (2, 1300), (3, 1450)])[0] == "linear" and classify([(0, 100), (1, 103), (2, F(10609, 100)), (3, F(1092727, 10000))])[0] == "exponential")
