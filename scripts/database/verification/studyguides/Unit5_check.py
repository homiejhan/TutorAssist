# AP Physics 1 study guide, Unit 5 (Torque and Rotational Dynamics): recompute every
# worked-example result and every Try It answer from the problem statements.
# SI units, g = 9.8 m/s^2.  Prints True/False per item.
import math

g = 9.8
out = []


def close(x, y, rel=5e-3):
    return abs(x - y) <= rel * max(abs(y), 1e-12)


def chk(name, ok):
    out.append((name, bool(ok)))


# ---------- 5.1 worked example: omega-t graph (0,0)-(3,6)-(5,6)-(8,0) ----------
pts = [(0, 0), (3, 6), (5, 6), (8, 0)]
slopes = [(pts[i + 1][1] - pts[i][1]) / (pts[i + 1][0] - pts[i][0]) for i in range(3)]
chk("5.1 WE alpha stages 2, 0, -2", slopes == [2.0, 0.0, -2.0])
area = sum(0.5 * (pts[i][1] + pts[i + 1][1]) * (pts[i + 1][0] - pts[i][0]) for i in range(3))
chk("5.1 WE total angle 30 rad", close(area, 30))
chk("5.1 WE pieces 9 + 12 + 9", [0.5 * 3 * 6, 2 * 6, 0.5 * 3 * 6] == [9, 12, 9])
chk("5.1 WE 4.77 rev", close(area / (2 * math.pi), 4.77))
chk("5.1 WE check stage 1: 1/2 a t^2 = 9, a t = 6", close(0.5 * 2.0 * 3 ** 2, 9) and close(2.0 * 3, 6))
# ---------- 5.1 Try It: fan 240 rpm, stops uniformly in 12 s ----------
w0 = 240 * 2 * math.pi / 60
alpha = (0 - w0) / 12
chk("5.1 TI w0 = 8 pi = 25.1", close(w0, 8 * math.pi) and close(w0, 25.1))
chk("5.1 TI alpha = -2.09", close(alpha, -2.09) and close(alpha, -2 * math.pi / 3))
dth = w0 * 12 + 0.5 * alpha * 12 ** 2
chk("5.1 TI dtheta = 48 pi = 151 rad", close(dth, 48 * math.pi) and close(dth, 151))
chk("5.1 TI 24.0 rev", close(dth / (2 * math.pi), 24.0))
chk("5.1 TI avg-velocity check", close(0.5 * (w0 + 0) * 12, dth))
w6 = w0 + alpha * 6
chk("5.1 TI omega(6 s) = 4 pi = 12.6 rad/s = 120 rpm", close(w6, 4 * math.pi) and close(w6, 12.6) and close(w6 * 60 / (2 * math.pi), 120))

# ---------- 5.2 worked example: r = 0.40 m, alpha = 2.5 from rest, t = 1.0 s ----------
r, a_, t = 0.40, 2.5, 1.0
w = a_ * t
th = 0.5 * a_ * t ** 2
v = r * w
aT = r * a_
ac = w ** 2 * r
atot = math.hypot(aT, ac)
chk("5.2 WE omega 2.5, dtheta 1.25", close(w, 2.5) and close(th, 1.25))
chk("5.2 WE v = 1.0", close(v, 1.0))
chk("5.2 WE aT 1.0, ac 2.5, a 2.69", close(aT, 1.0) and close(ac, 2.5) and close(atot, 2.69))
chk("5.2 WE s = 0.50", close(r * th, 0.50))
chk("5.2 WE checks v^2/r and 1/2 aT t^2", close(v ** 2 / r, ac) and close(0.5 * aT * t ** 2, r * th))
# figure: P at (0,3) on a radius-3 circle; a_c 2.5 units toward O, a_T 1.0 unit tangent (CCW at top = left)
chk("5.2 WE figure arrows to scale", close(math.hypot(0 - 0, 0.5 - 3), 2.5) and close(math.hypot(-1 - 0, 0), 1.0)
    and close(math.hypot(-1, 0.5 - 3), atot))
# ---------- 5.2 Try It: belt, r1 = 0.050 at 120 rad/s, r2 = 0.20 ----------
vb = 0.050 * 120
w2 = vb / 0.20
chk("5.2 TI belt 6.00 m/s, omega2 30.0", close(vb, 6.0) and close(w2, 30.0))
chk("5.2 TI rim a_c 180 m/s^2", close(w2 ** 2 * 0.20, 180) and close(vb ** 2 / 0.20, 180))

# ---------- 5.3 worked example: 3.0 m board hinged at left ----------
def torque(rvec, F, ang_deg):
    """z-torque of force size F at direction ang_deg applied at x = rvec on a horizontal bar (axis at 0)."""
    Fx, Fy = F * math.cos(math.radians(ang_deg)), F * math.sin(math.radians(ang_deg))
    return rvec * Fy - 0 * Fx


t1 = torque(1.0, 40, 90)
t2 = torque(2.0, 25, -90)
t3 = torque(3.0, 20, 30)
chk("5.3 WE +40, -50, +30", close(t1, 40) and close(t2, -50) and close(t3, 30))
chk("5.3 WE net +20 N m", close(t1 + t2 + t3, 20))
chk("5.3 WE lever arm 1.5 m", close(3.0 * math.sin(math.radians(30)), 1.5))
chk("5.3 WE component check 10 N x 3.0", close(20 * math.sin(math.radians(30)) * 3.0, 30))
# ---------- 5.3 Try It: 2.0 m bar pivoted at center ----------
tt1 = torque(-1.0, 30, -90)  # left end, down
tt2 = torque(0.80, 50, -90)  # 0.80 m right, down
tt3 = torque(1.0, 40, 60)    # right end, 60 deg above the bar
chk("5.3 TI +30, -40, +34.6", close(tt1, 30) and close(tt2, -40) and close(tt3, 34.6))
chk("5.3 TI net +24.6 counterclockwise", close(tt1 + tt2 + tt3, 24.6) and tt1 + tt2 + tt3 > 0)
chk("5.3 TI lever arm 0.866 m", close(1.0 * math.sin(math.radians(60)), 0.866))

# ---------- 5.4 worked example: two 2.0 kg balls on a light 1.0 m rod ----------
Ic = 2.0 * 0.5 ** 2 + 2.0 * 0.5 ** 2
Ie = 2.0 * 0 ** 2 + 2.0 * 1.0 ** 2
chk("5.4 WE center 1.0, end 2.0", close(Ic, 1.0) and close(Ie, 2.0))
chk("5.4 WE parallel-axis check", close(Ic + 4.0 * 0.5 ** 2, Ie))
# ---------- 5.4 Try It ----------
masses = [(2.0, 0.0), (1.0, 0.40), (3.0, 0.80)]
I0 = sum(m * (x - 0.0) ** 2 for m, x in masses)
I4 = sum(m * (x - 0.40) ** 2 for m, x in masses)
chk("5.4 TI (a) about x=0: 2.08", close(I0, 2.08))
chk("5.4 TI (a) about x=0.40: 0.800", close(I4, 0.80))
M, L = 2.0, 1.5
Icm = M * L ** 2 / 12
d = L / 2 - 0.25
chk("5.4 TI (b) Icm 0.375, d 0.50", close(Icm, 0.375) and close(d, 0.50))
chk("5.4 TI (b) I' = 0.875", close(Icm + M * d ** 2, 0.875))
# independent: integrate the rod numerically about the axis 0.25 m from the end
N = 200000
dm = M / N
Inum = sum(dm * ((i + 0.5) * L / N - 0.25) ** 2 for i in range(N))
chk("5.4 TI (b) numeric integral", close(Inum, 0.875, 1e-4))

# ---------- 5.5 worked example: 6.0 m, 20 kg beam on end supports, 50 kg crate at 2.0 m ----------
Wb, Wc = 20 * g, 50 * g
FR = (Wb * 3.0 + Wc * 2.0) / 6.0
FL = Wb + Wc - FR
chk("5.5 WE weights 196, 490", close(Wb, 196) and close(Wc, 490))
chk("5.5 WE F_R = 261, F_L = 425", close(FR, 261) and close(FL, 425))
chk("5.5 WE check about right support", abs(-FL * 6.0 + Wb * 3.0 + Wc * 4.0) < 1e-9)
chk("5.5 WE 1568 and 686", close(Wb * 3.0 + Wc * 2.0, 1568) and close(Wb + Wc, 686))
# ---------- 5.5 Try It: 5.0 m, 15 kg plank, supports at 0 and 4.0 m; 40 kg painter ----------
Wp, Wm = 15 * g, 40 * g
F2 = (Wp * 2.5 + Wm * 3.0) / 4.0
F1 = Wp + Wm - F2
chk("5.5 TI (a) F2 = 386, F1 = 153", close(F2, 386) and close(F1, 153))
chk("5.5 TI (a) check about right support", abs(-F1 * 4.0 + Wp * 1.5 + Wm * 1.0) < 1e-9)
dtip = Wp * (4.0 - 2.5) / Wm
chk("5.5 TI (b) tips 0.563 m past the support", close(dtip, 0.563))
chk("5.5 TI (b) cannot reach the end (1.0 m past)", dtip < 1.0 and close(4.0 + dtip, 4.56))
# at the tipping point F1 = 0: torques about the right support balance
chk("5.5 TI (b) F1 = 0 at tipping", abs((Wp * 2.5 + Wm * (4.0 + dtip)) / 4.0 - (Wp + Wm)) < 1e-9)

# ---------- 5.6 worked example: Atwood 3.0 / 5.0 kg, disk pulley 2.0 kg, R = 0.10 ----------
m1, m2, Mp, R = 3.0, 5.0, 2.0, 0.10
I = 0.5 * Mp * R ** 2
# solve the three equations as a linear system: unknowns a, T1, T2
#  T1 - m1 a = m1 g ; T2 + m2 a = m2 g ; (T2 - T1) R - I a / R = 0
A = [[-m1, 1, 0], [m2, 0, 1], [-I / R, -R, R]]
b = [m1 * g, m2 * g, 0]


def solve3(A, b):
    def det(M):
        return (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
                - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
                + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
    D = det(A)
    res = []
    for k in range(3):
        Mk = [row[:] for row in A]
        for i in range(3):
            Mk[i][k] = b[i]
        res.append(det(Mk) / D)
    return res


a, T1, T2 = solve3(A, b)
chk("5.6 WE I = 0.010, I/R^2 = 1.0", close(I, 0.010) and close(I / R ** 2, 1.0))
chk("5.6 WE a = 2.18", close(a, 2.18))
chk("5.6 WE T1 = 35.9, T2 = 38.1", close(T1, 35.9) and close(T2, 38.1))
chk("5.6 WE alpha = 21.8", close(a / R, 21.8))
chk("5.6 WE T2 - T1 = (1.0 kg) a", close(T2 - T1, 1.0 * a))
chk("5.6 WE massless limit 2.45 > a", close((m2 - m1) * g / (m1 + m2), 2.45) and a < 2.45)
# ---------- 5.6 Try It: 1.0 kg block on string wrapped on disk pulley 4.0 kg, R = 0.20 ----------
m, Mp, R = 1.0, 4.0, 0.20
I = 0.5 * Mp * R ** 2
A = [[m, 1], [I / R, -R]]  # m a + T = m g ; T R - I a / R = 0
det = A[0][0] * A[1][1] - A[0][1] * A[1][0]
a = (m * g * A[1][1] - A[0][1] * 0) / det
T = (A[0][0] * 0 - A[1][0] * m * g) / det
chk("5.6 TI I = 0.080, I/R^2 = 2.0", close(I, 0.080) and close(I / R ** 2, 2.0))
chk("5.6 TI a = 3.27", close(a, 3.27))
chk("5.6 TI T = 6.53", close(T, 6.53))
chk("5.6 TI alpha = 16.3", close(a / R, 16.3))
chk("5.6 TI T < mg", T < m * g)

# ---------- pictures: arrow lengths proportional to the forces they show ----------
chk("pic 5.3 WE arrows 0.04 per N", all(close(0.04 * F, L) for F, L in [(40, 1.6), (25, 1.0), (20, 0.8)]))
chk("pic 5.3 TI arrows 0.02 per N", all(close(0.02 * F, L) for F, L in [(30, 0.6), (50, 1.0), (40, 0.8)]))
chk("pic 5.5 WE arrows 0.004 per N", all(close(0.004 * F, L, 1e-2) for F, L in [(FL, 1.7), (FR, 1.05), (Wb, 0.78), (Wc, 1.96)]))
chk("pic 5.6 WE FBD arrows 0.03 per N", all(close(0.03 * F, L, 1e-2) for F, L in [(T1, 1.08), (m1 * g, 0.88), (T2, 1.14), (m2 * g, 1.47)]))

for name, ok in out:
    print(ok, name)
print("ALL TRUE" if all(ok for _, ok in out) else "SOME FALSE", f"({len(out)} checks)")
