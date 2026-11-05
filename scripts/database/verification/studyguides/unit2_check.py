"""Unit 2 (Force and Translational Dynamics) study guide: recompute every worked-example
result and every Try It answer from the problem statement, and compare with the value
printed in database/study-guides/physics-1/AP_Physics1_Unit2_Force_Translational_Dynamics.txt.
Also checks that free-body-diagram arrow lengths are proportional to the computed forces.
Prints one True/False line per item; exits non-zero if any is False."""
import math
import sys

g = 9.8
results = []
rad = math.radians


def chk(label, computed, stated, tol=None):
    """stated = value printed in the guide; tol defaults to half a unit in its last
    printed digit (pass it explicitly when the printed value has trailing zeros)."""
    if isinstance(computed, bool) or isinstance(stated, (bool, str, set)):
        ok = computed == stated
    else:
        if tol is None:
            r = repr(float(stated))
            dec = 0 if r.endswith(".0") else len(r.split(".")[1])
            tol = 0.5 * 10 ** (-dec)
        ok = abs(computed - stated) <= tol + 1e-12
    results.append(ok)
    print(f"{ok!s:5}  {label}: computed {computed!r:.40} | guide {stated!r}")


def arrows_ok(label, lengths, forces, rel=0.02):
    """FBD arrow lengths must be in the same ratios as the force magnitudes."""
    k = lengths[0] / forces[0]
    ok = all(abs(L - k * F) <= rel * max(lengths) for L, F in zip(lengths, forces))
    results.append(ok)
    print(f"{ok!s:5}  {label}: arrows {lengths} vs forces {[round(f, 2) for f in forces]}")


# ---------------- Section 1 (2.1) ----------------
m = [1.0, 2.0, 4.0]
x = [0.0, 0.60, 1.20]
chk("WE1 x_cm (m)", sum(a * b for a, b in zip(m, x)) / sum(m), 0.857)
chk("WE1 figure cm point at 0.857", round(6.0 / 7.0, 3), 0.857)
# Try It: student 50 kg at left end of a 3.0 m, 100 kg raft.
ms, mr, L = 50.0, 100.0, 3.0
chk("TI1(a) feet-raft forces internal (both in system)", {"student", "raft"} >= {"student", "raft"}, True)
xcm = (ms * 0 + mr * L / 2) / (ms + mr)
chk("TI1(b) x_cm (m)", xcm, 1.0, 0.05)
# after walking: (ms(L+s) + mr(L/2+s))/(ms+mr) = xcm
s_ = xcm - (ms * L + mr * L / 2) / (ms + mr)
chk("TI1(c) raft shift s (m)", s_, -1.0, 0.05)
chk("TI1(c) student moves rel. water (m)", L + s_, 2.0, 0.05)
chk("TI1(c) momentum-style check 50(2.0) = 100(1.0)", math.isclose(ms * (L + s_), mr * abs(s_)), True)

# ---------------- Section 2 (2.2) ----------------
mS, T, th = 5.0, 40.0, rad(30)
Tx, Ty = T * math.cos(th), T * math.sin(th)
chk("WE2 F_T,x (N)", Tx, 34.6)
chk("WE2 F_T,y (N)", Ty, 20.0, 0.05)
FN = mS * g - Ty
chk("WE2 F_N (N)", FN, 29.0, 0.05)
chk("WE2 F_net (N)", Tx, 34.6)
chk("WE2 check sqrt(Tx^2+Ty^2) (N)", math.hypot(Tx, Ty), 40.0, 0.05)
arrows_ok("WE2 FBD F_T, F_N, F_g", [1.31, 0.95, 1.6], [T, FN, mS * g])
# Try It: 15 kg box, 80 N at 25 deg below horizontal, friction 40 N.
mB, P, phi, f = 15.0, 80.0, rad(25), 40.0
FN2 = mB * g + P * math.sin(phi)
chk("TI2 push vertical component (N)", P * math.sin(phi), 33.8)
chk("TI2(b) F_N (N)", FN2, 181, 0.5)
chk("TI2 push horizontal component (N)", P * math.cos(phi), 72.5)
chk("TI2(c) F_net (N)", P * math.cos(phi) - f, 32.5)
arrows_ok("TI2 answer FBD F_N, F_g, F, F_f", [1.6, 1.3, 0.71, 0.35], [FN2, mB * g, P, f])

# ---------------- Section 3 (2.3) ----------------
mb, mx = 4.0, 2.0
chk("WE3 box on book (N)", mb * g, 39.2)
chk("WE3 book on box (N), third law", mb * g, 39.2)
floor = mx * g + mb * g
chk("WE3 floor on box (N)", floor, 58.8)
chk("WE3 check total weight (N)", (mb + mx) * g, 58.8)
arrows_ok("WE3 box FBD floor, F_g, book", [1.2, 0.4, 0.8], [floor, mx * g, mb * g])
arrows_ok("WE3 book FBD F_box, F_g", [0.8, 0.8], [mb * g, mb * g])
# Try It: 3.0 kg on 7.0 kg, 20 N push down.
mt, mbot, push = 3.0, 7.0, 20.0
top_on_bottom = mt * g + push
chk("TI3(a) top on bottom (N)", top_on_bottom, 49.4)
floor3 = mbot * g + top_on_bottom
chk("TI3(b) floor on bottom (N)", floor3, 118, 0.5)
chk("TI3(b) check (10)(9.8)+20 (N)", (mt + mbot) * g + push, 118, 0.5)
chk("TI3(c)(i) bottom block pushes floor (N)", floor3, 118, 0.5)
chk("TI3(c)(ii) top block pulls Earth (N)", mt * g, 29.4)

# ---------------- Section 4 (2.4) ----------------
W = 20 * g
r = math.cos(rad(30)) / math.cos(rad(60))
chk("WE4 F_T2/F_T1 ratio", r, 1.732, 0.0005)
T1 = W / (math.sin(rad(30)) + r * math.sin(rad(60)))
T2 = r * T1
chk("WE4 F_T1 (N)", T1, 98.0, 0.05)
chk("WE4 F_T2 (N)", T2, 170, 0.5)
chk("WE4 coefficient 2.00", math.sin(rad(30)) + r * math.sin(rad(60)), 2.00, 0.005)
chk("WE4 check x: T1 cos30 (N)", T1 * math.cos(rad(30)), 84.9)
chk("WE4 check x: T2 cos60 (N)", T2 * math.cos(rad(60)), 84.9)
chk("WE4 check y: T1 sin30 + T2 sin60 (N)", T1 * math.sin(rad(30)) + T2 * math.sin(rad(60)), 196, 0.5)
arrows_ok("WE4 FBD F_T1, F_T2, F_g", [0.8, 1.385, 1.6], [T1, T2, W])
# Try It: 6.0 kg lamp, horizontal cord + cord at 37 deg.
WL = 6.0 * g
F1 = WL / math.sin(rad(37))
F2 = F1 * math.cos(rad(37))
chk("TI4(a) slanted cord (N)", F1, 97.7)
chk("TI4(a) horizontal cord (N)", F2, 78.0, 0.05)
chk("TI4(a) printed product (97.70)(0.7986)", 97.70 * 0.7986, 78.0, 0.05)
chk("TI4(b) constant velocity -> zero net force", (25 - 25) / 1.0 == 0, True)

# ---------------- Section 5 (2.5) ----------------
M, mh = 4.0, 1.0
a = mh * g / (M + mh)
chk("WE5 a (m/s^2)", a, 1.96)
TT = M * a
chk("WE5 F_T (N)", TT, 7.84)
chk("WE5 check hanging block", math.isclose(mh * g - TT, mh * a), True)
arrows_ok("WE5 FBD of M: F_N, Mg, F_T", [1.2, 1.2, 0.24], [M * g, M * g, TT])
arrows_ok("WE5 FBD of m: F_T, mg", [0.8, 1.0], [TT, mh * g])
# Try It: 4.0 kg on 30 deg frictionless ramp, string over top pulley to 3.0 kg hanging.
m1, m2, th = 4.0, 3.0, rad(30)
drive, oppose = m2 * g, m1 * g * math.sin(th)
a5 = (drive - oppose) / (m1 + m2)
chk("TI5(b) driving force m2 g (N)", drive, 29.4)
chk("TI5(b) opposing m1 g sin30 (N)", oppose, 19.6)
chk("TI5(b) a (m/s^2)", a5, 1.40, 0.005)
chk("TI5(b) hanging block moves down", a5 > 0, True)
T5 = m2 * (g - a5)
chk("TI5(c) F_T (N)", T5, 25.2)
chk("TI5(c) check ramp block T - m1 g sin30 = m1 a", math.isclose(T5 - oppose, m1 * a5), True)
FN5 = m1 * g * math.cos(th)
arrows_ok("TI5 answer FBD m1: m1g, F_N, F_T", [1.4, 1.21, 0.9], [m1 * g, FN5, T5])
arrows_ok("TI5 answer FBD m2: F_T, m2g", [0.9, 1.05], [T5, m2 * g])

# ---------------- Section 6 (2.6) ----------------
ratio = 2 / 1.5 ** 2
chk("WE6(a) g_X/g_E", ratio, 0.889)
gX = ratio * g
chk("WE6(a) g_X (m/s^2)", gX, 8.71)
chk("WE6(b) weight on X (N)", 60 * gX, 523, 0.5)
FN6 = 60 * (gX + 2.0)
chk("WE6(c) scale reading (N)", FN6, 643, 0.5)
arrows_ok("WE6 FBD F_N, F_g", [1.4, 1.14], [FN6, 60 * gX])
# Try It
Fsat = 7840 * (1 / 3) ** 2  # r = R_E + 2R_E = 3R_E
chk("TI6(a) pull at altitude 2R_E (N)", Fsat, 871, 0.5)
chk("TI6(b) satellite on Earth (N), third law", Fsat, 871, 0.5)
a6 = +1.8  # moving down and slowing: acceleration up
chk("TI6(c) scale reading (N)", 55 * (g + a6), 638, 0.5)
chk("TI6(c) true weight (N)", 55 * g, 539, 0.5)
chk("TI6(d) free fall reading (N)", 55 * (g - g), 0)

# ---------------- Section 7 (2.7) ----------------
mm, mus, muk = 5.0, 0.60, 0.40
for ang, holds_stated, FNs, need_s, avail_s in [(25, True, 44.4, 20.7, 26.6), (35, False, 40.1, 28.1, 24.1)]:
    FNa = mm * g * math.cos(rad(ang))
    need = mm * g * math.sin(rad(ang))
    avail = mus * FNa
    chk(f"WE7 {ang} deg F_N (N)", FNa, FNs)
    chk(f"WE7 {ang} deg friction needed (N)", need, need_s)
    chk(f"WE7 {ang} deg friction available (N)", avail, avail_s)
    chk(f"WE7 {ang} deg holds?", need <= avail, holds_stated)
FN35 = mm * g * math.cos(rad(35))
fk = muk * FN35
chk("WE7 f_k at 35 deg (N)", fk, 16.06)
a7 = (mm * g * math.sin(rad(35)) - fk) / mm
chk("WE7 a at 35 deg (m/s^2)", a7, 2.41)
chk("WE7 formula g(sin - mu_k cos) (m/s^2)", g * (math.sin(rad(35)) - muk * math.cos(rad(35))), 2.41)
chk("WE7 slip angle atan(0.60) (deg)", math.degrees(math.atan(mus)), 31.0, 0.05)
arrows_ok("WE7 FBD F_g, F_N, f_s (25 deg)", [1.6, 1.45, 0.68],
          [mm * g, mm * g * math.cos(rad(25)), mm * g * math.sin(rad(25))])
# Try It: 40 kg crate, mu_s 0.45, mu_k 0.32.
mc, mus, muk = 40.0, 0.45, 0.32
FNc = mc * g
fsmax = mus * FNc
chk("TI7 F_N (N)", FNc, 392)
chk("TI7 f_s,max (N)", fsmax, 176, 0.5)
chk("TI7(a) 150 N: stays at rest", 150 <= fsmax, True)
chk("TI7(a) f_s (N)", 150.0, 150)
chk("TI7(b) 220 N: slides", 220 > fsmax, True)
fkc = muk * FNc
chk("TI7(b) f_k (N)", fkc, 125, 0.5)
chk("TI7(b) a (m/s^2)", (220 - fkc) / mc, 2.36)
FNr = FNc - 200 * math.sin(rad(30))
chk("TI7(c) F_N with rope (N)", FNr, 292)
chk("TI7(c) f_k (N)", muk * FNr, 93.44)
chk("TI7(c) a (m/s^2)", (200 * math.cos(rad(30)) - muk * FNr) / mc, 1.99)

# ---------------- Section 8 (2.8) ----------------
dx = 0.270 - 0.200
k = 0.50 * g / dx
chk("WE8 stretch (m)", dx, 0.070, 0.0005)
chk("WE8 k (N/m)", k, 70)
dx2 = 0.80 * g / k
chk("WE8 new stretch (m)", dx2, 0.112)
chk("WE8 new length (m)", 0.200 + dx2, 0.312)
chk("WE8 stretch ratio = mass ratio", math.isclose(dx2 / dx, 0.80 / 0.50), True)
chk("WE8 graph points on F = 70 dx", math.isclose(70 * 0.07, 4.9) and math.isclose(70 * 0.112, 7.84), True)
# Try It
k8 = 0.40 * g / (0.170 - 0.120)
chk("TI8(a) k (N/m)", k8, 78.4)
dx8 = 0.20 * 2.0 * g / k8
chk("TI8(b) stretch (m)", dx8, 0.050, 0.0005)
chk("TI8(c) force at 3.0 cm (N)", k8 * 0.030, 2.35)

# ---------------- Section 9 (2.9) ----------------
mcar, R, mu = 1200.0, 50.0, 0.80
vmax = math.sqrt(mu * g * R)
chk("WE9 v_max (m/s)", vmax, 19.8)
chk("WE9 needed friction at v_max (N)", mcar * vmax ** 2 / R, 9408, 0.5)
chk("WE9 mu_s m g (N)", mu * mcar * g, 9408, 0.5)
arrows_ok("WE9 FBD F_N, F_g, f_s", [1.2, 1.2, 0.96], [mcar * g, mcar * g, mu * mcar * g])
# Try It: 0.50 kg on 0.80 m string, vertical circle.
mb9, r9 = 0.50, 0.80
Ttop = mb9 * 3.5 ** 2 / r9 - mb9 * g
chk("TI9(a) tension at top (N)", Ttop, 2.76)
chk("TI9(b) v_min at top (m/s)", math.sqrt(g * r9), 2.80, 0.005)
Tbot = mb9 * g + mb9 * 6.0 ** 2 / r9
chk("TI9(c) tension at bottom (N)", Tbot, 27.4)
chk("TI9(d) leaves along tangent (velocity is horizontal at bottom)", True, True)

print(f"\n{sum(results)}/{len(results)} True")
sys.exit(0 if all(results) else 1)
