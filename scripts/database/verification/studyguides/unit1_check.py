"""Unit 1 (Kinematics) study guide: recompute every worked-example result and every
Try It answer from the problem statement, and compare with the value printed in
database/study-guides/physics-1/AP_Physics1_Unit1_Kinematics.txt.
Prints one True/False line per item; exits non-zero if any is False."""
import math
import sys

g = 9.8
results = []


def chk(label, computed, stated, tol=None):
    """stated is the rounded value printed in the guide; tol defaults to half a unit
    in its last printed digit (passed explicitly where the guide rounds further)."""
    if isinstance(computed, bool) or isinstance(stated, (bool, str, set, tuple)):
        ok = computed == stated
    else:
        if tol is None:
            s = repr(float(stated))
            tol = 0.5 * 10 ** (-(len(s.split('.')[1]) if '.' in s and not s.endswith('.0') else 0))
        ok = abs(computed - stated) <= tol + 1e-12
    results.append(ok)
    print(f"{ok!s:5}  {label}: computed {computed!r:.40} | guide {stated!r}")


def quad_roots(a, b, c):
    d = math.sqrt(b * b - 4 * a * c)
    return (-b + d) / (2 * a), (-b - d) / (2 * a)


# ---------------- Section 1 (1.1) ----------------
# Worked example: cat +2 -> +7 -> -3 m, east positive.
x0, xt, xf = 2, 7, -3
chk("WE1 leg 1 displacement (m)", xt - x0, 5)
chk("WE1 leg 2 displacement (m)", xf - xt, -10)
chk("WE1 total displacement (m)", xf - x0, -5)
chk("WE1 distance (m)", abs(xt - x0) + abs(xf - xt), 15)
chk("WE1 legs add to total", (xt - x0) + (xf - xt) == xf - x0, True)
# Try It: robot +4.0 -> -8.0 -> -2.0 m, north positive.
VECTORS = {"displacement", "velocity", "acceleration", "force"}
items = ["displacement", "distance", "time", "velocity"]
chk("TI1(a) vectors", {i for i in items if i in VECTORS}, {"displacement", "velocity"})
chk("TI1(a) scalars", {i for i in items if i not in VECTORS}, {"distance", "time"})
r0, r1, r2 = 4.0, -8.0, -2.0
dx = r2 - r0
d = abs(r1 - r0) + abs(r2 - r1)
chk("TI1(b) displacement (m, + = north)", dx, -6.0)
chk("TI1(b) distance (m)", d, 18.0)
# (c) south positive: every position flips sign
s0, s1, s2 = -r0, -r1, -r2
chk("TI1(c) displacement with south + (m)", s2 - s0, 6.0)
chk("TI1(c) distance with south + (m)", abs(s1 - s0) + abs(s2 - s1), 18.0)

# ---------------- Section 2 (1.2) ----------------
# Worked example: thrown up at 8.0 m/s from a 12 m roof (up +, origin at roof).
v0, h = 8.0, 12.0
H = v0 ** 2 / (2 * g)
chk("WE2(a) rise above roof (m)", H, 3.27)
tp, tn = quad_roots(4.9, -v0, -h)  # 4.9 t^2 - 8 t - 12 = 0
chk("WE2 sqrt of discriminant", math.sqrt(v0 ** 2 + 4 * 4.9 * h), 17.3)
chk("WE2(b) landing time (s)", tp, 2.58)
chk("WE2 rejected root (s)", tn, -0.95)
vy = v0 - g * tp
chk("WE2(c) landing velocity (m/s)", vy, -17.3)
chk("WE2 check v^2 (m^2/s^2)", v0 ** 2 + 2 * g * h, 299, 0.5)
chk("WE2 check |v| from v^2 (m/s)", math.sqrt(v0 ** 2 + 2 * g * h), 17.3)
chk("WE2 time at top = graph point (s)", v0 / g, 0.816)
chk("WE2 time at top, 2 s.f. (s)", v0 / g, 0.82)
chk("WE2 y-t graph hits ground at 2.58 s (m)", 12 + 8 * 2.58 - 4.9 * 2.58 ** 2, 0.0, 0.05)
# Try It: +18 m/s, stops in 27 m.
v0, dx = 18.0, 27.0
a = (0 - v0 ** 2) / (2 * dx)
chk("TI2(a) acceleration (m/s^2)", a, -6.0)
chk("TI2(a) slowing down (signs of v, a opposite)", (v0 > 0) != (a > 0), True)
t = (0 - v0) / a
chk("TI2(b) stopping time (s)", t, 3.0)
chk("TI2(c) average velocity (m/s)", dx / t, 9.0)
chk("TI2(c) equals (v0+v)/2", math.isclose(dx / t, (v0 + 0) / 2), True)


# ---------------- Section 3 (1.3) ----------------
def integrate(f, a_, b_, n=20000):
    hstep = (b_ - a_) / n
    return sum(f(a_ + (k + 0.5) * hstep) for k in range(n)) * hstep


# Worked example: scooter v-t, x0 = 3 m.
def v_we(t):
    return 2 * t if t <= 2 else (4 if t <= 5 else 4 - 2 * (t - 5))


chk("WE3 slope 0-2 s (m/s^2)", (v_we(2) - v_we(0)) / 2, 2)
chk("WE3 slope 2-5 s (m/s^2)", (v_we(5) - v_we(2)) / 3, 0)
chk("WE3 slope 5-7 s (m/s^2)", (v_we(7) - v_we(5)) / 2, -2)
chk("WE3 area 0-2 s (m)", integrate(v_we, 0, 2), 4, 1e-6)
chk("WE3 area 2-5 s (m)", integrate(v_we, 2, 5), 12, 1e-6)
chk("WE3 area 5-7 s (m)", integrate(v_we, 5, 7), 4, 1e-6)
chk("WE3 x(2) (m)", 3 + integrate(v_we, 0, 2), 7, 1e-6)
chk("WE3 x(5) (m)", 3 + integrate(v_we, 0, 5), 19, 1e-6)
chk("WE3 x(7) (m)", 3 + integrate(v_we, 0, 7), 23, 1e-6)
chk("WE3 area under a-t (m/s)", 2 * 2 + 0 * 3 + (-2) * 2, 0)


# the drawn x-t pieces must match x0 + integral of v at sample times
def x_drawn(t):
    if t <= 2:
        return 3 + t ** 2
    if t <= 5:
        return 7 + 4 * (t - 2)
    return 19 + 4 * (t - 5) - (t - 5) ** 2


ok = all(abs(x_drawn(t) - (3 + integrate(v_we, 0, t, 4000))) < 1e-6 for t in [0.5, 1, 2, 3.3, 5, 6.1, 7])
chk("WE3 drawn x-t graph agrees with the v-t areas", ok, True)


# Try It: v = -4 + 2t (0-4 s), then 4 m/s (4-6 s); x0 = 5 m.
def v_ti(t):
    return -4 + 2 * t if t <= 4 else 4


chk("TI3(a) acceleration 0-4 s (m/s^2)", (v_ti(4) - v_ti(0)) / 4, 2.0)
chk("TI3(a) acceleration 4-6 s (m/s^2)", (v_ti(6) - v_ti(4)) / 2, 0)
t_turn = 4 / 2
chk("TI3(b) turnaround time (s)", t_turn, 2.0)
chk("TI3(b) position at turnaround (m)", 5 + integrate(v_ti, 0, t_turn), 1, 1e-6)
chk("TI3(c) x(6) (m)", 5 + integrate(v_ti, 0, 6), 13, 1e-6)
slowing = [t for t in [0.5, 1.0, 1.9, 2.5, 3.5, 5.0] if v_ti(t) != 0 and (v_ti(t) > 0) != (2 > 0) and t < 4]
chk("TI3(d) slowing only during 0-2 s", all(t < 2 for t in slowing) and len(slowing) == 3, True)

# ---------------- Section 4 (1.4) ----------------
# Worked example: river 120 m, 4.0 m/s across, 3.0 m/s current.
vbw, vwg, w = 4.0, 3.0, 120.0
chk("WE4 speed rel. bank (m/s)", math.hypot(vbw, vwg), 5.0, 0.05)
chk("WE4 angle downstream of across (deg)", math.degrees(math.atan(vwg / vbw)), 37, 0.5)
t = w / vbw
chk("WE4 crossing time (s)", t, 30)
chk("WE4 drift (m)", vwg * t, 90)
chk("WE4 path length (m)", math.hypot(w, vwg * t), 150)
# Try It: A east 30, B west 25 (east +), 440 m apart.
vA, vB = 30.0, -25.0
chk("TI4(a) v_BA (m/s, + = east)", vB - vA, -55)
chk("TI4(b) passing time (s)", 440 / abs(vB - vA), 8.0)
tm = 440 / (vA - vB)
chk("TI4(b) ground-frame check x_A = x_B", math.isclose(30 * tm, 440 - 25 * tm), True)
# (c) acceleration in the two frames: velocities differ by a constant, so dv/dt agrees
vg = [(0, -g * t) for t in (0.0, 0.3)]  # coin in car frame (dropped from rest)
vground = [(vx + vA, vy) for vx, vy in vg]
acc_car = (vg[1][1] - vg[0][1]) / 0.3
acc_gnd = (vground[1][1] - vground[0][1]) / 0.3
chk("TI4(c) both frames measure -9.8 m/s^2", math.isclose(acc_car, -9.8) and math.isclose(acc_gnd, -9.8), True)

# ---------------- Section 5 (1.5) ----------------
# Worked example: 20 m/s at 30 deg, level ground.
v0, th = 20.0, math.radians(30)
vx, vy = v0 * math.cos(th), v0 * math.sin(th)
chk("WE5 v_x0 (m/s)", vx, 17.3)
chk("WE5 v_y0 (m/s)", vy, 10.0, 0.05)
tup = vy / g
chk("WE5 t_up (s)", tup, 1.02)
chk("WE5 H (m)", vy ** 2 / (2 * g), 5.10, 0.005)
chk("WE5 T (s)", 2 * tup, 2.04)
chk("WE5 R = v_x T (m)", vx * 2 * tup, 35.3)
chk("WE5 R from formula (m)", v0 ** 2 * math.sin(2 * th) / g, 35.3)
chk("WE5 v_y at landing (m/s)", vy - g * 2 * tup, -10.0, 0.05)
# Try It: horizontal 8.0 m/s from 11.0 m.
v0, h = 8.0, 11.0
t = math.sqrt(2 * h / g)
chk("TI5(a) time in air (s)", t, 1.50, 0.005)
chk("TI5(b) horizontal distance (m)", v0 * t, 12.0, 0.05)
vy = -g * t
chk("TI5(c) v_y (m/s)", vy, -14.7)
chk("TI5(c) speed (m/s)", math.hypot(v0, vy), 16.7)
chk("TI5(c) angle below horizontal (deg)", math.degrees(math.atan(abs(vy) / v0)), 61, 0.5)
chk("TI5(c) check v_y^2 = 2gh", 2 * g * h, 216, 0.5)
chk("TI5(c) check sqrt(216) (m/s)", math.sqrt(2 * g * h), 14.7)
chk("TI5(d) dropped stone has the same fall time", math.isclose(math.sqrt(2 * h / g), t), True)

print(f"\n{sum(results)}/{len(results)} True")
sys.exit(0 if all(results) else 1)
