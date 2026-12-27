"""Helpers: build polygons from interior angles (counterclockwise) and side lengths."""
import math
import numpy as np

def close_polygon(interior, sides_known):
    """interior: list of interior angles at vertices V0..V(n-1) (V0 at origin, side V0V1 along +x).
    sides_known: first n-2 side lengths; the last two are solved for closure.
    Returns list of vertex coordinates and all side lengths."""
    n = len(interior)
    assert abs(sum(interior) - (n - 2) * 180) < 1e-9
    # heading of side Vi V(i+1): side 0 heading 0; at vertex i (i>=1) turn left by 180-interior[i]
    heads = [0.0]
    for i in range(1, n):
        heads.append(heads[-1] + 180 - interior[i])
    u = [np.array([math.cos(math.radians(h)), math.sin(math.radians(h))]) for h in heads]
    s = sum(L * u[i] for i, L in enumerate(sides_known))
    M = np.column_stack([u[n - 2], u[n - 1]])
    a, b = np.linalg.solve(M, -s)
    sides = list(sides_known) + [a, b]
    pts = [np.zeros(2)]
    for i in range(n - 1):
        pts.append(pts[-1] + sides[i] * u[i])
    return [tuple(round(float(c), 3) for c in p) for p in pts], sides

def interior_angles(pts):
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1, p2 = np.array(pts[i - 1]), np.array(pts[i]), np.array(pts[(i + 1) % n])
        a, b = p0 - p1, p2 - p1
        ang = math.degrees(math.atan2(a[0] * b[1] - a[1] * b[0], a @ b))
        # for a ccw polygon, interior angle from b to a ... compute generic
        cosv = (a @ b) / np.linalg.norm(a) / np.linalg.norm(b)
        out.append(round(math.degrees(math.acos(max(-1, min(1, cosv)))), 3))
    return out

if __name__ == "__main__":
    import sys
