"""Unit 4 (Linear Momentum) study guide: recompute every worked-example result and every
Try It answer from the problem statement, and compare with the printed value. Items are
solved a second way where one exists (components vs magnitude, elastic formulas vs the
relative-velocity rule, numeric integration vs geometry). Prints True/False per item."""
import math

g = 9.8
results = []


def agree(x, printed):
    """True if x rounds to the printed string (half a unit in its last digit, +1e-9 slack)."""
    s = printed.replace(",", "")
    if "e" in s:
        mant, exp = s.split("e")
        dec = len(mant.split(".")[1]) if "." in mant else 0
        tol = 0.5 * 10 ** (-dec) * 10 ** int(exp)
    else:
        dec = len(s.split(".")[1]) if "." in s else 0
        tol = 0.5 * 10 ** (-dec)
    return abs(x - float(s)) <= tol * (1 + 1e-9) + 1e-12


def item(name, ok):
    results.append(ok)
    print(f"{name}: {ok}")


def integrate(f, a, b, n=200000):
    h = (b - a) / n
    return sum(f(a + (i + 0.5) * h) for i in range(n)) * h


def deg(y, x):
    return math.degrees(math.atan2(y, x))


# ---- Section 1 text: 2.0 east + 1.5 north
item("S1 text: |p| = 2.5 at 36.9 deg (not 3.5)",
     agree(math.hypot(2.0, 1.5), "2.5") and agree(deg(1.5, 2.0), "36.9"))

# ---- Worked Example 1: carts 2.0 kg at +3.0, 3.0 kg at -1.5
p = 2.0 * 3.0 + 3.0 * (-1.5)
vcm = p / 5.0
K = 0.5 * 2.0 * 3.0**2 + 0.5 * 3.0 * 1.5**2
x0 = (2.0 * 0 + 3.0 * 4.0) / 5.0
x1 = (2.0 * 3.0 + 3.0 * (4.0 - 1.5)) / 5.0
item("WE1 p_sys = +1.5 kg m/s, v_cm = +0.30 m/s", agree(p, "1.5") and agree(vcm, "0.30"))
item("WE1 K_sys = 9.0 + 3.375 = 12.4 J", agree(0.5 * 3.0 * 1.5**2, "3.375") and agree(K, "12.4"))
item("WE1 check: x_cm 2.4 -> 2.7 m in 1 s", agree(x0, "2.4") and agree(x1, "2.7") and agree(x1 - x0, "0.30"))

# ---- Try It 1
pa = 0.25 * 8.0 + 0.50 * (-2.0)
item("TI1(a) p = +1.0 kg m/s east, v_cm = 1.33 m/s", agree(pa, "1.0") and agree(pa / 0.75, "1.33"))
px, py = 0.80 * 6.0, 1.2 * 5.0
pb = math.hypot(px, py)
item("TI1(b) p = 7.68 kg m/s at 51.3 deg N of E", agree(pb, "7.68") and agree(deg(py, px), "51.3"))
item("TI1(b) v_cm = 3.84 m/s (components 2.4, 3.0 agree)",
     agree(pb / 2.0, "3.84") and agree(px / 2.0, "2.4") and agree(py / 2.0, "3.0")
     and agree(math.hypot(px / 2.0, py / 2.0), "3.84"))

# ---- Worked Example 2: 60 kg landing at 5.0 m/s down, stops in 0.40 s / 0.020 s
m = 60
J = m * (0 - (-5.0))
Fnet = J / 0.40
Fg = Fnet + m * g
Fnet2 = J / 0.020
Fg2 = Fnet2 + m * g
item("WE2(a) J = +300 N s", agree(J, "300"))
item("WE2(b) F_net = 750 N, F_ground = 1338 N = 1.34e3 N",
     agree(Fnet, "750") and agree(Fg, "1338") and agree(Fg, "1.34e3"))
item("WE2(c) F_net = 15,000 N, F_ground = 1.56e4 N, about 27 weights",
     agree(Fnet2, "15000") and agree(Fg2, "1.56e4") and round(Fg2 / (m * g)) == 27)
# second method: constant deceleration, F_ground = m(a + g)
a = 5.0 / 0.40
item("WE2(b) via a = dv/dt: m(a + g) = 1338 N", agree(m * (a + g), "1338"))
item("WE2 FBD lengths 2.23 / 0.98 at 600 N per unit", agree(Fg / 600, "2.23") and agree(m * g / 600, "0.98"))
item("WE2 check: 20x shorter -> 20x net force", agree(Fnet * 20, "15000") and agree(0.40 / 0.020, "20"))


# ---- Try It 2: trapezoid F-t graph (ms), 0.40 kg at +3.0 m/s
def Ft(t_ms):
    if t_ms <= 2:
        return 200 * t_ms
    if t_ms <= 6:
        return 400.0
    if t_ms <= 8:
        return 400 - 200 * (t_ms - 6)
    return 0.0


area = 0.5 * 0.0020 * 400 + 0.0040 * 400 + 0.5 * 0.0020 * 400
Jnum = integrate(Ft, 0, 8) / 1000
item("TI2(a) J = 2.4 N s (geometry = numeric integral)", agree(area, "2.4") and abs(Jnum - 2.4) < 1e-6)
item("TI2(a) F_avg = 300 N", agree(Jnum / 0.0080, "300"))
item("TI2(b) v_f = +9.0 m/s", agree(3.0 + Jnum / 0.40, "9.0"))
Jc = 0.15 * (-20 - 25)
item("TI2(c) J = -6.75 N s, F_avg = -1.69e3 N",
     agree(Jc, "-6.75") and agree(Jc / 0.0040, "-1.69e3"))

# ---- Worked Example 3: 3.0 kg cart at 2.0 m/s launches 1.0 kg block at 5.0 m/s
vc = (3.0 * 2.0 - 1.0 * 5.0) / 2.0
Kb = 0.5 * 3.0 * 2.0**2
Ka = 0.5 * 1.0 * 5.0**2 + 0.5 * 2.0 * vc**2
item("WE3 v_c = +0.50 m/s", agree(vc, "0.50"))
item("WE3 K 6.0 J -> 12.75 J, spring supplied 6.75 J",
     agree(Kb, "6.0") and agree(Ka, "12.75") and agree(Ka - Kb, "6.75"))
item("WE3 v_cm after = 2.0 m/s (unchanged)", agree((1.0 * 5.0 + 2.0 * vc) / 3.0, "2.0"))

# ---- Try It 3
vs = -(5.0 * 4.2) / 70
Kp = 0.5 * 5.0 * 4.2**2 + 0.5 * 70 * vs**2
item("TI3(a) v = -0.30 m/s, K = 44.1 + 3.15 = 47.3 J",
     agree(vs, "-0.30") and agree(0.5 * 5.0 * 4.2**2, "44.1") and agree(0.5 * 70 * vs**2, "3.15")
     and agree(Kp, "47.3"))
# second method: K = p^2/2m for each, equal and opposite p
pp = 5.0 * 4.2
item("TI3(a) via K = p^2/2m", agree(pp**2 / (2 * 5.0) + pp**2 / (2 * 70), "47.3"))
px, py = 900 * 20, 1500 * 10
pt = math.hypot(px, py)
item("TI3(b) p = 2.343e4, v = 9.76 m/s, 39.8 deg N of E",
     agree(pt, "2.343e4") and agree(pt / 2400, "9.76") and agree(deg(py, px), "39.8"))
item("TI3(b) components 7.5, 6.25 m/s -> 9.76 m/s",
     agree(px / 2400, "7.5") and agree(py / 2400, "6.25") and agree(math.hypot(7.5, 6.25), "9.76"))
item("TI3(b) diagram arrows 1.6 / 0.8 at 0.08 per m/s", agree(20 * 0.08, "1.6") and agree(10 * 0.08, "0.8"))

# ---- Section 4 table: 2.0 kg at 3.0 m/s hits 1.0 kg at rest
m1, m2, u = 2.0, 1.0, 3.0
p0 = m1 * u
K0 = 0.5 * m1 * u**2
v1e = (m1 - m2) / (m1 + m2) * u
v2e = 2 * m1 / (m1 + m2) * u
Ke = 0.5 * m1 * v1e**2 + 0.5 * m2 * v2e**2
item("Table elastic: 1.0, 4.0 m/s, K = 9.0 J; relative velocity reverses",
     agree(v1e, "1.0") and agree(v2e, "4.0") and agree(Ke, "9.0") and abs((v1e - v2e) + (u - 0)) < 1e-12)
v2i = (p0 - m1 * 1.5) / m2
Ki = 0.5 * m1 * 1.5**2 + 0.5 * m2 * v2i**2
item("Table inelastic: v2f = 3.0 m/s, K = 6.75 J (between stick and elastic)",
     agree(v2i, "3.0") and agree(Ki, "6.75") and 6.0 < Ki < 9.0)
vs_ = p0 / (m1 + m2)
item("Table stick: 2.0 m/s, K = 6.0 J; p = 6.0 in all rows; K_i = 9.0 J",
     agree(vs_, "2.0") and agree(0.5 * (m1 + m2) * vs_**2, "6.0") and agree(p0, "6.0")
     and agree(m1 * v1e + m2 * v2e, "6.0") and agree(m1 * 1.5 + m2 * v2i, "6.0") and agree(K0, "9.0"))
item("Bar chart heights at 0.5 per J: 4.5 / 4.5 / 3.375 / 3.0",
     agree(0.5 * K0, "4.5") and agree(0.5 * Ke, "4.5") and agree(0.5 * Ki, "3.375") and agree(0.5 * 6.0, "3.0"))

# ---- Worked Example 4: ballistic pendulum, 0.010 kg at 400 m/s into 2.0 kg
mb, M, v0 = 0.010, 2.0, 400
v = mb * v0 / (mb + M)
h = v**2 / (2 * g)
Kbefore = 0.5 * mb * v0**2
Kafter = 0.5 * (mb + M) * v**2
item("WE4(a) v = 1.99 m/s", agree(v, "1.99"))
item("WE4(b) h = 0.202 m (with rounded v too)", agree(h, "0.202") and agree(1.99**2 / (2 * g), "0.202"))
item("WE4(c) K 800 J -> 3.98 J, 99.5 % lost",
     agree(Kbefore, "800") and agree(Kafter, "3.98") and agree(100 * (1 - Kafter / Kbefore), "99.5"))
item("WE4 check: K_f/K_i = m/(m+M) = 0.005", agree(mb / (mb + M), "0.005") and abs(Kafter / Kbefore - mb / (mb + M)) < 1e-12)

# ---- Try It 4
v2 = (1.5 * 4.0 - 1.5 * 2.0) / 0.50
Ki4 = 0.5 * 1.5 * 4.0**2
Kf4 = 0.5 * 1.5 * 2.0**2 + 0.5 * 0.50 * v2**2
item("TI4(a) v2 = 6.0 m/s; K 12.0 -> 12.0 J (elastic)",
     agree(v2, "6.0") and agree(Ki4, "12.0") and agree(Kf4, "12.0") and abs(Ki4 - Kf4) < 1e-12)
item("TI4(a) elastic formulas predict 2.0 and 6.0 m/s; relative velocity reverses",
     agree((1.5 - 0.5) / 2.0 * 4.0, "2.0") and agree(2 * 1.5 / 2.0 * 4.0, "6.0") and abs((2.0 - v2) + 4.0) < 1e-12)
vf = (2.0 * 3.0 + 1.0 * (-3.0)) / 3.0
Ki5 = 0.5 * 2.0 * 3.0**2 + 0.5 * 1.0 * 3.0**2
Kf5 = 0.5 * 3.0 * vf**2
item("TI4(b) v_f = +1.0 m/s; K 13.5 -> 1.5 J; 12.0 J (89 %) to internal",
     agree(vf, "1.0") and agree(Ki5, "13.5") and agree(Kf5, "1.5") and agree(Ki5 - Kf5, "12.0")
     and agree(100 * (Ki5 - Kf5) / Ki5, "89"))

print(f"\n{sum(results)}/{len(results)} True")
