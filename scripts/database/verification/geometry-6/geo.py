"""Small geometry helpers for building figure coordinates and checking answers (geometry-6)."""
import math
from fractions import Fraction as F


def circumcenter(A, B, C):
    ax, ay = A; bx, by = B; cx, cy = C
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax**2 + ay**2) * (by - cy) + (bx**2 + by**2) * (cy - ay) + (cx**2 + cy**2) * (ay - by)) / d
    uy = ((ax**2 + ay**2) * (cx - bx) + (bx**2 + by**2) * (ax - cx) + (cx**2 + cy**2) * (bx - ax)) / d
    return (ux, uy)


def dist(P, Q):
    return math.hypot(P[0] - Q[0], P[1] - Q[1])


def mid(P, Q):
    return ((P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2)


def incenter(A, B, C):
    a, b, c = dist(B, C), dist(C, A), dist(A, B)
    s = a + b + c
    return ((a * A[0] + b * B[0] + c * C[0]) / s, (a * A[1] + b * B[1] + c * C[1]) / s)


def centroid(A, B, C):
    return ((A[0] + B[0] + C[0]) / 3, (A[1] + B[1] + C[1]) / 3)


def orthocenter(A, B, C):
    O = circumcenter(A, B, C)
    return (A[0] + B[0] + C[0] - 2 * O[0], A[1] + B[1] + C[1] - 2 * O[1])


def foot(P, A, B):
    ax, ay = A; bx, by = B
    dx, dy = bx - ax, by - ay
    t = ((P[0] - ax) * dx + (P[1] - ay) * dy) / (dx * dx + dy * dy)
    return (ax + t * dx, ay + t * dy)


def angle_at(B, A, C):
    """angle ABC? no: angle at A between rays A->B and A->C, degrees"""
    v1 = (B[0] - A[0], B[1] - A[1]); v2 = (C[0] - A[0], C[1] - A[1])
    c = (v1[0] * v2[0] + v1[1] * v2[1]) / (math.hypot(*v1) * math.hypot(*v2))
    return math.degrees(math.acos(max(-1, min(1, c))))


def along(P, Q, t):
    return (P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1]))


def perp_points(M, P, lo, hi):
    """two points on the line through M perpendicular to MP direction? -> along unit perp of vector P (direction)"""
    raise NotImplementedError


def line_pts_through(M, d, t0, t1):
    n = math.hypot(*d)
    ux, uy = d[0] / n, d[1] / n
    return (M[0] + t0 * ux, M[1] + t0 * uy), (M[0] + t1 * ux, M[1] + t1 * uy)


def fmt(P, n=3):
    return f"({round(P[0], n)}, {round(P[1], n)})"


def close(a, b, tol=1e-9):
    return abs(a - b) < tol


def inter(P1, P2, P3, P4):
    x1, y1 = P1; x2, y2 = P2; x3, y3 = P3; x4, y4 = P4
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / d
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / d
    return (px, py)


def tri_sss(c, a, b):
    """A at origin, B=(c,0), C above: sides AB=c, BC=a, CA=b"""
    x = (b * b + c * c - a * a) / (2 * c)
    y = math.sqrt(b * b - x * x)
    return (0.0, 0.0), (float(c), 0.0), (x, y)
