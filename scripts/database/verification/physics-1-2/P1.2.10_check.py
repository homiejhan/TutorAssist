"""P1.2.10 Kinetic and Static Friction — decide static vs kinetic by comparing the needed
friction with mu_s F_N (an explicit algorithm), then solve sum F = m a numerically."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from chk import chk, chk_true, summary, g

sin = lambda d: math.sin(math.radians(d)); cos = lambda d: math.cos(math.radians(d))


def flat(m, push, mus, muk, push_angle=0.0):
    """horizontal floor; push at push_angle above horizontal. returns (state, friction, a)"""
    FN = m * g - push * sin(push_angle)
    need = push * cos(push_angle)
    if mus is not None and need <= mus * FN:
        return "static", need, 0.0, FN
    fk = muk * FN
    return "kinetic", fk, (need - fk) / m, FN


def ramp(m, th, mus, muk):
    FN = m * g * cos(th)
    need = m * g * sin(th)
    if need <= mus * FN:
        return "static", need, 0.0, FN
    fk = muk * FN
    return "kinetic", fk, (need - fk) / m, FN


# Example A
st, f, a, FN = flat(30, 100, 0.50, 0.30)
chk("Ex A F_N", FN, 294, "N"); chk("Ex A f_s,max", 0.50 * FN, 147, "N")
chk_true("Ex A (i) static", st == "static"); chk("Ex A (i) f_s", f, 100, "N")
st, f, a, FN = flat(30, 200, 0.50, 0.30)
chk_true("Ex A (ii) kinetic", st == "kinetic"); chk("Ex A (ii) f_k", f, 88.2, "N"); chk("Ex A (ii) a", a, 3.73, "m/s^2")
chk("Ex A FBD push length", 200 / 294 * 1.4, 0.95, rel=1e-2)
chk("Ex A FBD f_k length", 88.2 / 294 * 1.4, 0.42, rel=1e-2)

# Example B
st, f, a, FN = ramp(5.0, 25, 0.60, 0.40)
chk("Ex B (i) F_N", FN, 44.4, "N"); chk("Ex B (i) needed", f, 20.7, "N"); chk("Ex B (i) available", 0.60 * FN, 26.6, "N")
chk_true("Ex B (i) holds", st == "static")
st, f, a, FN = ramp(5.0, 35, 0.60, 0.40)
chk("Ex B (ii) F_N", FN, 40.1, "N"); chk("Ex B (ii) needed", 5.0 * g * sin(35), 28.1, "N"); chk("Ex B (ii) available", 0.60 * FN, 24.1, "N")
chk_true("Ex B (ii) slips", st == "kinetic"); chk("Ex B (ii) f_k", f, 16.1, "N"); chk("Ex B (ii) a", a, 2.41, "m/s^2")
chk("Ex B slip angle", math.degrees(math.atan(0.60)), 31.0, "deg")
chk("Ex B FBD F_N length", 44.4 / 49.0 * 1.6, 1.45, rel=1e-2)
chk("Ex B FBD f_s length", 20.7 / 49.0 * 1.6, 0.68, rel=1e-2)

# Example C
st, f, a, FN = flat(20, 80, None, 0.15, push_angle=30)
chk("Ex C F_N", FN, 156, "N"); chk("Ex C f_k", f, 23.4, "N"); chk("Ex C a", a, 2.29, "m/s^2")
chk("Ex C wrong-F_N friction", 0.15 * 20 * g, 29.4, "N")
chk("Ex C wrong-F_N a", (80 * cos(30) - 0.15 * 20 * g) / 20, 1.99, "m/s^2")

# Practice
st, f, a, FN = flat(10, 0, None, 0.25)
chk("(a) f_k", 0.25 * 10 * g, 24.5, "N"); chk("(a) deceleration", 0.25 * 10 * g / 10, 2.45, "m/s^2")
st, f, a, FN = flat(50, 150, 0.40, 0.30)
chk("(b) max", 0.40 * FN, 196, "N"); chk_true("(b) stays", st == "static"); chk("(b) f_s", f, 150, "N")
st, f, a, FN = flat(50, 250, 0.40, 0.30)
chk_true("(c) slides", st == "kinetic"); chk("(c) f_k", f, 147, "N"); chk("(c) a", a, 2.06, "m/s^2")
dec = 0.70 * g
v, x, dt = 20.0, 0.0, 1e-5
while v > 0:
    v -= dec * dt; x += v * dt
chk("(d) skid distance", x, 29.2, "m")
# (e) scan angles for the first slip
th = 0.0
while ramp(1.0, th, 0.35, 0.30)[0] == "static":
    th += 0.001
chk("(e) slip angle", th, 19.3, "deg")
st, f, a, FN = ramp(2.0, 30, 0.0, 0.20)
chk("(f) a", a, 3.20, "m/s^2")
chk("(g) f_k doubled", 0.25 * 20 * g, 49.0, "N"); chk("(g) deceleration", 0.25 * 20 * g / 20, 2.45, "m/s^2")
# (h) book at rest on a tilted board: friction = needed m g sin(th), below mu_s F_N until tan(th) = mu_s
for mus in (0.3, 0.5, 0.8):
    for th in (5, 10, 15):
        if math.tan(math.radians(th)) >= mus:
            continue
        st, f, a, FN = ramp(1.0, th, mus, 0.2)
        chk_true(f"(h) th={th} mu_s={mus}: holds, f_s = mg sin th < mu_s mg cos th",
                 st == "static" and math.isclose(f, g * sin(th)) and f < mus * FN)
th_eq = math.degrees(math.atan(0.5))
chk_true("(h) f_s = mu_s F_N only at tan th = mu_s", math.isclose(g * sin(th_eq), 0.5 * g * cos(th_eq)))
chk("Ex B shown F_N(35)", 5.0 * g * cos(35), 40.14, "N", rel=1e-3)
chk("Ex B shown f_k", 0.40 * 5.0 * g * cos(35), 16.06, "N", rel=1e-3)
chk("Ex B shown needed(35)", 5.0 * g * sin(35), 28.11, "N", rel=1e-3)
chk("Ex C shown 80 cos30", 80 * cos(30), 69.28, "N", rel=1e-3)
summary()
