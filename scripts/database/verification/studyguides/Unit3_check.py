"""Unit 3 (Work, Energy, and Power) study guide: recompute every worked-example result
and every Try It answer from the problem statement, and compare with the printed value.
Each item is solved twice where a second method exists (energy vs kinematics, formula
vs numeric integration). Prints True/False per item."""
import math

g = 9.8
G = 6.67e-11
ME = 5.97e24
RE = 6.37e6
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


# ---- Section 1 text: K = v^2 for the 2.0 kg cart
item("S1 graph: K = v^2 for 2.0 kg, K = 2v^2 for 4.0 kg",
     all(abs(0.5 * 2.0 * v**2 - v**2) < 1e-12 and abs(0.5 * 4.0 * v**2 - 2 * v**2) < 1e-12 for v in (0.5, 1, 2, 3)))
item("S1 text: 1->2 m/s adds 3 J, 2->3 m/s adds 5 J",
     agree(0.5 * 2.0 * (2**2 - 1**2), "3") and agree(0.5 * 2.0 * (3**2 - 2**2), "5"))

# ---- Worked Example 1: car ratio and matching speed
K1 = 0.5 * 1500 * 12**2
K2 = 0.5 * 1000 * 18**2
ratio = (1000 / 1500) * (18 / 12) ** 2
item("WE1 K1 = 108,000 J, K2 = 162,000 J", agree(K1, "108000") and agree(K2, "162000"))
item("WE1(a) K2/K1 = 1.5 (ratio formula = direct)", agree(ratio, "1.5") and agree(K2 / K1, "1.5"))
v_match = math.sqrt(2 * K2 / 1500)
item("WE1(b) v = 14.7 m/s (and 12*sqrt(1.5))",
     agree(v_match, "14.7") and agree(12 * math.sqrt(1.5), "14.7"))
item("WE1 check: 14.7/12 = 1.22 ~ sqrt(1.5)", agree(14.7 / 12, "1.22") and agree(math.sqrt(1.5), "1.22"))

# ---- Try It 1
va = math.sqrt(2 * 45 / 0.40)
item("TI1(a) v = 15 m/s (check K back)", agree(va, "15") and abs(0.5 * 0.40 * va**2 - 45) < 1e-9)
Kc = 0.5 * 900 * 20**2
vt = math.sqrt(2 * Kc / 2700)
item("TI1(b) v_truck = 11.5 m/s (ratio method agrees)",
     agree(vt, "11.5") and agree(20 * math.sqrt(900 / 2700), "11.5") and agree(Kc, "180000"))

# ---- Worked Example 2: 10 kg box, 60 N at 30 deg, 5.0 m, mu_k = 0.30
m, F, th, d, mu = 10, 60, math.radians(30), 5.0, 0.30
FN = m * g - F * math.sin(th)
fk = mu * FN
WF = F * d * math.cos(th)
Wf = -fk * d
Wnet = WF + Wf
vf = math.sqrt(2 * Wnet / m)
a = (F * math.cos(th) - fk) / m
item("WE2 F_N = 68 N, f_k = 20.4 N", agree(FN, "68") and agree(fk, "20.4"))
item("WE2 W_F = 259.8 J, W_f = -102 J, W_net = 157.8 J",
     agree(WF, "259.8") and agree(Wf, "-102") and agree(Wnet, "157.8"))
item("WE2 v_f = 5.62 m/s; Newton: a = 3.156, v^2 = 31.56",
     agree(vf, "5.62") and agree(a, "3.156") and agree(2 * a * d, "31.56")
     and abs(math.sqrt(2 * a * d) - vf) < 1e-9)
item("Watch-out S2: pull does 260 J, box gains 158 J", agree(WF, "260") and agree(Wnet, "158"))
item("WE2 FBD arrow lengths 3.27 / 2.27 / 2.0 / 0.68 at 30 N per unit",
     agree(m * g / 30, "3.27") and agree(FN / 30, "2.27") and agree(F / 30, "2.0") and agree(fk / 30, "0.68"))


# ---- Try It 2: F-x graph, 2.0 kg cart at 3.0 m/s
def Fx(x):
    if x <= 2:
        return 5 * x
    if x <= 4:
        return 10.0
    return 10 - 5 * (x - 4)


areas = 0.5 * 2 * 10 + 2 * 10 + 0.5 * 2 * 10 - 0.5 * 1 * 5
Wnum = integrate(Fx, 0, 7)
item("TI2 zero crossing at x = 6 m, F(7) = -5 N", abs(Fx(6)) < 1e-12 and abs(Fx(7) + 5) < 1e-12)
item("TI2(a) W = 37.5 J (geometry = numeric integral)", agree(areas, "37.5") and abs(Wnum - 37.5) < 1e-6)
Kf = 0.5 * 2.0 * 3.0**2 + Wnum
vf2 = math.sqrt(2 * Kf / 2.0)
item("TI2(b) K_f = 46.5 J, v_f = 6.82 m/s", agree(Kf, "46.5") and agree(vf2, "6.82"))
# second method: integrate a = F/m step by step (v dv = a dx)
v2 = 3.0**2 + 2 * integrate(lambda x: Fx(x) / 2.0, 0, 7)
item("TI2(b) by v dv = a dx", agree(math.sqrt(v2), "6.82"))

# ---- Worked Example 3: book on shelf
Uf = 2.0 * g * 1.8
Ud = 2.0 * g * (1.8 - 0.80)
dU = 2.0 * g * (0 - 1.8)
U_floor_desk = 2.0 * g * (-0.80)
item("WE3 U(floor zero) = 35.3 J, U(desk zero) = 19.6 J", agree(Uf, "35.3") and agree(Ud, "19.6"))
item("WE3 dU = -35.3 J both zeros; floor at -15.7 J",
     agree(dU, "-35.3") and agree(U_floor_desk, "-15.7") and abs((U_floor_desk - Ud) - dU) < 1e-9)
item("WE3 work of gravity = +35.3 J = -dU", agree(2.0 * g * 1.8 * math.cos(0), "35.3"))

# ---- Try It 3
Us = 0.5 * 320 * (0.40 - 0.25) ** 2
item("TI3(a) U_s = 3.6 J", agree(Us, "3.6"))
msat = 2000
dUG = (-G * ME * msat / (2 * RE)) - (-G * ME * msat / (3 * RE))
item("TI3(b) dU_G = -2.08e10 J (decrease); closed form -GMm/6R agrees",
     agree(dUG, "-2.08e10") and abs(dUG + G * ME * msat / (6 * RE)) < 1e-3 and dUG < 0)

# ---- Worked Example 4: rough incline 2.0 kg, 4.0 m, 30 deg, mu 0.20
m, d, th, mu = 2.0, 4.0, math.radians(30), 0.20
h = d * math.sin(th)
mgh = m * g * h
FN = m * g * math.cos(th)
fk = mu * FN
Eth = fk * d
Kf = mgh - Eth
v = math.sqrt(2 * Kf / m)
a = g * (math.sin(th) - mu * math.cos(th))
item("WE4 h = 2.0 m, mgh = 39.2 J", agree(h, "2.0") and agree(mgh, "39.2"))
item("WE4 F_N = 16.97 N, f_k = 3.39 N, dE_th = 13.6 J",
     agree(FN, "16.97") and agree(fk, "3.39") and agree(Eth, "13.6"))
item("WE4 K_f = 25.6 J, v = 5.06 m/s", agree(Kf, "25.6") and agree(v, "5.06"))
item("WE4 Newton: a = 3.20 m/s^2, v = 5.06 m/s", agree(a, "3.20") and agree(math.sqrt(2 * a * d), "5.06"))
item("WE4 FBD arrow lengths 1.96 / 1.70 / 0.34 at 10 N per unit",
     agree(m * g / 10, "1.96") and agree(FN / 10, "1.70") and agree(fk / 10, "0.34"))

# ---- Try It 4: spring 200 N/m, 0.20 m, 0.50 kg; rough patch 0.80 m, mu 0.25
Us = 0.5 * 200 * 0.20**2
ha = Us / (0.50 * g)
item("TI4(a) U_s = 4.0 J, h = 0.816 m", agree(Us, "4.0") and agree(ha, "0.816"))
# second method: speed off the spring, then v^2/2g
v0 = math.sqrt(2 * Us / 0.50)
item("TI4(a) via v0 = sqrt(2U/m), h = v0^2/2g", agree(v0**2 / (2 * g), "0.816"))
Eth = 0.25 * 0.50 * g * 0.80
hb = (Us - Eth) / (0.50 * g)
item("TI4(b) dE_th = 0.98 J, h = 0.616 m", agree(Eth, "0.98") and agree(hb, "0.616"))
# second method: kinematics across the patch, then rise
v1sq = v0**2 - 2 * 0.25 * g * 0.80
item("TI4(b) via deceleration on patch", agree(v1sq / (2 * g), "0.616"))
item("TI4(c) U_g at top = 3.02 J, bars sum to 4.0 J",
     agree(0.50 * g * hb, "3.02") and abs(0.50 * g * hb + Eth - Us) < 1e-12)

# ---- Worked Example 5: motor 1500 W, 120 kg at 0.90 m/s
T = 120 * g
Pout = T * 0.90
eta = Pout / 1500
item("WE5 T = 1176 N, P_out = 1058 W", agree(T, "1176") and agree(Pout, "1058"))
item("WE5 efficiency 70.6 %, thermal 442 W", agree(100 * eta, "70.6") and agree(1500 - Pout, "442"))
t12 = 12 / 0.90
item("WE5 check: 13.3 s, 14,100 J, 20,000 J, 70.6 %",
     agree(t12, "13.3") and abs(120 * g * 12 - 14100) < 50 and agree(1500 * t12, "20000")
     and agree(100 * (120 * g * 12) / (1500 * t12), "70.6"))

# ---- Try It 5
item("TI5(a) P = 14,700 W", agree(600 * g * 2.5, "14700") and agree(600 * g, "5880"))
dK = 0.5 * 70 * (10**2 - 4.0**2)
# second method: constant force F = m a times average speed
acc = (10 - 4.0) / 12
item("TI5(b) dK = 2940 J, P_avg = 245 W (F * v_avg agrees)",
     agree(dK, "2940") and agree(dK / 12, "245") and agree(70 * acc * (10 + 4.0) / 2, "245"))

print(f"\n{sum(results)}/{len(results)} True")
