"""P1.2.7 Inclined Planes — independent route: work in HORIZONTAL/VERTICAL axes.
Unknowns (F_N, a) or (F_N, push) solved from m*a_vec = sum F with a_vec along the slope,
so the tilted-axis sin/cos formulas in the lesson are not reused."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from chk import chk, chk_true, summary, g
import numpy as np


def ramp(theta):
    t = math.radians(theta)
    down = np.array([-math.cos(t), -math.sin(t)])   # ramp rises to the right: down-slope = down-left
    normal = np.array([-math.sin(t), math.cos(t)])
    return down, normal


def slide(m, theta, extra=np.zeros(2)):
    """unknowns F_N, a (a measured down the slope); m*a*down = F_N*normal + m g (0,-1) + extra"""
    down, normal = ramp(theta)
    A = np.column_stack([normal, -m * down])
    b = -(m * g * np.array([0, -1]) + extra)
    FN, a = np.linalg.solve(A, b)
    return FN, a


# Example A
FN, a = slide(3.0, 25)
chk("Ex A mg sin", 3.0 * g * math.sin(math.radians(25)), 12.4, "N")
chk("Ex A F_N", FN, 26.6, "N")
chk("Ex A a", a, 4.14, "m/s^2")
chk("Ex A v after 2.0 m", math.sqrt(2 * a * 2.0), 4.07, "m/s")
chk("Ex A FBD F_N length", FN / (3.0 * g) * 1.6, 1.45, rel=1e-2)

# Example B: rope up the slope, held: unknowns F_N, T with a = 0
down, normal = ramp(30)
A = np.column_stack([normal, -down])
FN, T = np.linalg.solve(A, -np.array([0, -20 * g]))
chk("Ex B tension", T, 98.0, "N")
chk("Ex B F_N", FN, 170, "N")
chk("Ex B check magnitude", math.hypot(98.0, 169.7), 196, "N")

# Example C: horizontal push (to the right, into the rising ramp), held at rest
down, normal = ramp(30)
A = np.column_stack([normal, np.array([1.0, 0])])
FN, F = np.linalg.solve(A, -np.array([0, -5.0 * g]))
chk("Ex C push", F, 28.3, "N")
chk("Ex C F_N", FN, 56.6, "N")
chk("Ex C mg cos", 5.0 * g * math.cos(math.radians(30)), 42.4, "N")
chk("Ex C F sin", F * 0.5, 14.1, "N", rel=1e-2)
chk("Ex C FBD lengths F_g", 5.0 * g / FN * 1.6, 1.385, rel=1e-2)
chk("Ex C FBD lengths F", F / FN * 1.6, 0.8, rel=1e-2)

# Practice
FN, a = slide(4.0, 35)
chk("(a) a", a, 5.62, "m/s^2"); chk("(a) F_N", FN, 32.1, "N")
down, normal = ramp(12)
FN, f = np.linalg.solve(np.column_stack([normal, -down]), -np.array([0, -1200 * g]))
chk("(b) friction", f, 2.45e3, "N"); chk("(b) F_N", FN, 1.15e4, "N")
down, normal = ramp(20)
FN, a = slide(15, 20, extra=-80 * down)   # push up the slope
chk("(c) a (up the ramp)", -a, 1.98, "m/s^2")
chk("(d) angle", math.degrees(math.asin(3.0 / g)), 17.8, "deg")
FN, a = slide(1.0, 10)
# numeric integration up the slope until stop
v, x, dt = 6.0, 0.0, 1e-5
while v > 0:
    v -= a * dt; x += v * dt
chk("(e) distance", x, 10.6, "m", rel=1e-4)
FN1, a1 = slide(1.0, 30); FN2, a2 = slide(2.0, 30)
chk_true("(f) a unchanged with mass", abs(a1 - a2) < 1e-9)
chk("(f) F_N doubles", FN2 / FN1, 2.0, "")
chk("(f) angle factor", slide(1.0, 60)[1] / slide(1.0, 30)[1], 1.73, "")
# (g) two masses launched up the same ramp with the same v0: integrate each until it stops
def up_distance(m, theta, v0):
    _, a_dn = slide(m, theta)          # deceleration (down the slope) while moving up
    v, x, dt = v0, 0.0, 1e-5
    while v > 0:
        v -= a_dn * dt; x += v * dt
    return x
x_light, x_heavy = up_distance(1.0, 25, 4.0), up_distance(7.0, 25, 4.0)
chk_true("(g) same stopping distance for 1 kg and 7 kg", math.isclose(x_light, x_heavy, rel_tol=1e-6))
chk("(g) distance = v0^2/(2 g sin th)", x_light, 4.0 ** 2 / (2 * g * math.sin(math.radians(25))), "m", rel=1e-4)
down, normal = ramp(40)
FN, F = np.linalg.solve(np.column_stack([normal, np.array([1.0, 0])]), -np.array([0, -8.0 * g]))
chk("(h) push", F, 65.8, "N"); chk("(h) F_N", FN, 102, "N")
chk("Ex A shown mg sin25", 3.0 * g * math.sin(math.radians(25)), 12.42, "N", rel=1e-3)
chk("Ex C shown mg cos30", 5.0 * g * math.cos(math.radians(30)), 42.44, "N", rel=1e-3)
chk("Ex C shown F sin30", 5.0 * g * math.tan(math.radians(30)) * 0.5, 14.15, "N", rel=1e-3)
summary()
