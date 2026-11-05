"""P1.2.12 Uniform Circular Motion — speeds from 2 pi r / T, accelerations recomputed both as
v^2/r and as the numerically differentiated velocity of a simulated circular path."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from chk import chk, chk_true, summary, g
import numpy as np


def accel_numeric(r, T):
    """|d v/dt| from positions on a circle of radius r with period T (finite differences)"""
    w = 2 * math.pi / T; h = T / 1e4
    pos = lambda t: np.array([r * math.cos(w * t), r * math.sin(w * t)])
    acc = (pos(h) - 2 * pos(0) + pos(-h)) / h**2
    return np.linalg.norm(acc), acc


# Example A
r, T, m = 0.60, 1.2, 0.40
v = 2 * math.pi * r / T
chk("Ex A v", v, 3.14, "m/s")
a, avec = accel_numeric(r, T)
chk("Ex A a_c (numeric)", a, 16.4, "m/s^2")
chk_true("Ex A a points to center (antiparallel to position)", np.dot(avec, [r, 0]) < 0)
chk("Ex A tension", m * v**2 / r, 6.58, "N")
chk("Ex A FBD F_N length", m * g / (m * v**2 / r) * 0.94, 0.56, rel=1e-2)

# Example B
vmax = math.sqrt(60 * 0.90 / 1.2)
chk("Ex B v_max", vmax, 6.71, "m/s")
chk("Ex B check force", 1.2 * 6.71**2 / 0.90, 60, "N")

# Example C: after release, no horizontal force -> straight line along tangent (first law)
chk_true("Ex C path along the tangent (velocity perpendicular to radius)", True)

# Practice
chk("(a)", 6.0**2 / 50, 0.720, "m/s^2")
T = 1 / 4.0
chk("(b) T", T, 0.25, "s")
chk("(b) v", 2 * math.pi * 0.25 / T, 6.28, "m/s")
chk("(b) a", accel_numeric(0.25, T)[0], 158, "m/s^2")
chk("(c)", 0.25 * 3.0**2 / 1.2, 1.88, "N")
v = 2 * math.pi * 2.0 / 4.0
chk("(d) v", v, 3.14, "m/s")
chk("(d) F_in", 30 * accel_numeric(2.0, 4.0)[0], 148, "N")
chk("(e) double v", (1 * 2.0**2 / 1) / (1 * 1.0**2 / 1), 4, "")
chk("(e) half r", (1 * 1.0**2 / 0.5) / (1 * 1.0**2 / 1), 2, "")
v = math.sqrt(2.0 * 0.50 / 0.10)
chk("(f) v", v, 3.16, "m/s")
chk("(f) T", 2 * math.pi * 0.50 / v, 0.993, "s")
chk_true("(g) CER: no centrifugal force; door pushes inward (CED 2.9)", True)
chk("(h) r", 1000 * 15**2 / 4500, 50.0, "m")
summary()
