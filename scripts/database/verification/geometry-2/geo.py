"""Shared helpers for the geometry-2 check scripts."""
import math
from itertools import permutations


def corr(s1, s2):
    """Correspondence from a congruence statement: 'ABC', 'DEF' -> {'A':'D',...}."""
    return dict(zip(s1, s2))


def parts(s1, s2):
    """Six (or 2n) equal-part pairs from a congruence statement, as strings."""
    m = corr(s1, s2)
    n = len(s1)
    angs = [(f"<{a}", f"<{m[a]}") for a in s1]
    sides = []
    for i in range(n):
        a, b = s1[i], s1[(i + 1) % n]
        sides.append((a + b, m[a] + m[b]))
    return angs, sides


def same_corr(s1, s2, t1, t2):
    """Do statements s1≅s2 and t1≅t2 pair the same vertices?"""
    return corr(s1, s2) == corr(t1, t2)


def included_angle(side1, side2):
    common = set(side1) & set(side2)
    return common.pop() if len(common) == 1 else None


def opposite_side(tri, v):
    return "".join(c for c in tri if c != v)


def dist(P, Q):
    return math.hypot(P[0] - Q[0], P[1] - Q[1])


def angle(A, B, C):
    """Angle ABC in degrees (vertex B)."""
    v1 = (A[0] - B[0], A[1] - B[1])
    v2 = (C[0] - B[0], C[1] - B[1])
    c = (v1[0] * v2[0] + v1[1] * v2[1]) / (math.hypot(*v1) * math.hypot(*v2))
    return math.degrees(math.acos(max(-1, min(1, c))))


def sss_angles(a, b, c):
    """Angles (A, B, C) of a triangle with sides a=BC, b=CA, c=AB."""
    A = math.degrees(math.acos((b * b + c * c - a * a) / (2 * b * c)))
    B = math.degrees(math.acos((a * a + c * c - b * b) / (2 * a * c)))
    return A, B, 180 - A - B


def tri_from_sss(AB, BC, CA):
    """Coordinates A(0,0), B(AB,0), C above, as the [figure] engine builds them."""
    x = (AB ** 2 + CA ** 2 - BC ** 2) / (2 * AB)
    y = math.sqrt(CA ** 2 - x * x)
    return (0.0, 0.0), (AB, 0.0), (x, y)


def close(a, b, tol=1e-6):
    return abs(a - b) < tol


def report(items):
    ok = True
    for name, val in items:
        print(f"{name}: {bool(val)}")
        ok = ok and bool(val)
    print("ALL TRUE" if ok else "SOME FALSE")
