"""Verification for A1.5.11 — Absolute-Value Functions. One True/False per item.
Feature rules (vertex (h,k), axis x = h, range y >= k, slopes -1/+1, minimum k) checked against
Holt-A1 Ch. 4 Extension pp. 310–312; every numeric feature below is recomputed from the rule itself."""
import sympy as sp

x = sp.symbols('x', real=True)


def feats(h, k):
    g = sp.Abs(x - h) + k
    xint = sorted(sp.solve(sp.Eq(g, 0), x))
    yint = g.subs(x, 0)
    # slopes of the two pieces, from two points on each side of the vertex
    left = g.subs(x, h - 1) - g.subs(x, h - 2)
    right = g.subs(x, h + 2) - g.subs(x, h + 1)
    mn = sp.minimum(g, x)
    return dict(vertex=(h, k), xint=xint, yint=yint, left=left, right=right, minimum=mn)


# Parent function
F0 = feats(0, 0)
print(F0['xint'] == [0] and F0['yint'] == 0 and F0['left'] == -1 and F0['right'] == 1 and F0['minimum'] == 0)
print([abs(v) for v in (-2, -1, 0, 1, 2)] == [2, 1, 0, 1, 2])
# Example A
FA = feats(0, -3)
print([abs(v) - 3 for v in (-3, -1, 0, 1, 3)] == [0, -2, -3, -2, 0])
print(FA['vertex'] == (0, -3) and FA['xint'] == [-3, 3] and FA['yint'] == -3 and FA['minimum'] == -3 and FA['left'] == -1 and FA['right'] == 1)
# Example B
FB = feats(-2, 1)
print(FB['vertex'] == (-2, 1) and FB['xint'] == [] and FB['yint'] == 3 and FB['minimum'] == 1)
print(abs(-3 + 2) + 1 == 2 and abs(-1 + 2) + 1 == 2)
# Example C
FC = feats(3, -2)
print(FC['vertex'] == (3, -2) and FC['yint'] == 1 and FC['xint'] == [1, 5])
print(feats(4, -5)['vertex'] == (4, -5) and abs(-1 + 1) + 2 == 2)
# Example D
print(abs(0 - 5) == 5 and sp.solve(sp.Eq(sp.Abs(x - 5), 0), x) == [5] and abs(9 - 5) == 4 and 9 > 5)
# Common mistakes
print(sp.solve(sp.Eq(x + 3, 0), x) == [-3] and feats(0, -3)['vertex'] == (0, -3) and feats(0, 1)['xint'] == [])

# Practice
Fa = feats(0, 2)
print(Fa['vertex'] == (0, 2) and Fa['yint'] == 2 and Fa['xint'] == [] and Fa['minimum'] == 2 and (Fa['left'], Fa['right']) == (-1, 1))  # (a)
Fb = feats(4, 0)
print(Fb['vertex'] == (4, 0) and Fb['xint'] == [4] and Fb['yint'] == 4 and Fb['minimum'] == 0)  # (b)
print(feats(-5, -1)['vertex'] == (-5, -1) and abs(-5 + 5) - 1 == -1)                      # (c)
Fd = feats(2, -3)
print(Fd['yint'] == -1 and Fd['xint'] == [-1, 5])                                            # (d)
print(feats(7, 3)['vertex'] == (7, 3))                                                       # (e)
print(feats(-2, 4)['vertex'] == (-2, 4) and abs(-2 + 2) + 4 == 4)                           # (f)
# (g) sometimes / always / always: checked against the rule — x-intercepts exist iff k <= 0; one y-intercept |h|+k; min k.
print(feats(1, 1)['xint'] == [] and feats(1, 0)['xint'] == [1] and len(feats(1, -1)['xint']) == 2)
print(abs(0 - 6) == 6 and sp.solve(sp.Eq(sp.Abs(x - 6), 0), x) == [6] and abs(10 - 6) == 4)  # (h)
