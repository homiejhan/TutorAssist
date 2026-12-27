# AP Physics 1 study guide, Unit 6 (Energy and Momentum of Rotating Systems): recompute
# every worked-example result and every Try It answer from the problem statements.
# SI units, g = 9.8 m/s^2, G = 6.67e-11, M_E = 5.97e24 kg, R_E = 6.37e6 m.  True/False per item.
import math

g = 9.8
G, ME, RE = 6.67e-11, 5.97e24, 6.37e6
out = []


def close(x, y, rel=5e-3):
    return abs(x - y) <= rel * max(abs(y), 1e-12)


def chk(name, ok):
    out.append((name, bool(ok)))


# ---------- 6.1 worked example: rod 1.2 kg, 1.0 m, pivot at one end, 3.0 rad/s ----------
M, L, w = 1.2, 1.0, 3.0
Iend = M * L ** 2 / 3
K1 = 0.5 * Iend * w ** 2
vcm = (L / 2) * w
Icm = M * L ** 2 / 12
K2 = 0.5 * M * vcm ** 2 + 0.5 * Icm * w ** 2
chk("6.1 WE I_end 0.40, K 1.8 J", close(Iend, 0.40) and close(K1, 1.8))
chk("6.1 WE v_cm 1.5, I_cm 0.10, 1.35 + 0.45", close(vcm, 1.5) and close(Icm, 0.10)
    and close(0.5 * M * vcm ** 2, 1.35) and close(0.5 * Icm * w ** 2, 0.45))
chk("6.1 WE two ways agree", close(K1, K2))
chk("6.1 WE double count gives 3.15", close(K1 + 0.5 * M * vcm ** 2, 3.15))
# independent: sum 1/2 dm v^2 over the rod
N = 100000
Ksum = sum(0.5 * (M / N) * (((i + 0.5) * L / N) * w) ** 2 for i in range(N))
chk("6.1 WE numeric sum of 1/2 dm v^2", close(Ksum, 1.8, 1e-4))
# diagram arrows proportional to speed: v_cm 0.75 at x=2, v_end 1.5 at x=4 (4 units = 1.0 m)
chk("6.1 WE arrows v_end = 2 v_cm", close(1.5 / 0.75, (L * w) / vcm))
# ---------- 6.1 Try It ----------
I = 0.5 * 3.0 * 0.20 ** 2
w = 150 * 2 * math.pi / 60
chk("6.1 TI (a) I 0.060, omega 5 pi = 15.7", close(I, 0.060) and close(w, 5 * math.pi) and close(w, 15.7))
chk("6.1 TI (a) K = 7.40 J", close(0.5 * I * w ** 2, 7.40))
Kt = 0.5 * 0.80 * 2.0 ** 2
Ih = 0.80 * 0.30 ** 2
Kr = 0.5 * Ih * 10 ** 2
chk("6.1 TI (b) K_trans 1.60, I 0.072, K_rot 3.60", close(Kt, 1.60) and close(Ih, 0.072) and close(Kr, 3.60))
chk("6.1 TI (b) total 5.20 J", close(Kt + Kr, 5.20))

# ---------- 6.2 worked example: tau-theta polygon (0,0)(4,8)(6,8)(6,0), I = 0.25, from rest ----------
pts = [(0, 0), (4, 8), (6, 8)]
W = sum(0.5 * (pts[i][1] + pts[i + 1][1]) * (pts[i + 1][0] - pts[i][0]) for i in range(2))
chk("6.2 WE work 16 + 16 = 32 J", close(W, 32) and close(0.5 * 4 * 8, 16) and close(2 * 8, 16))
wf = math.sqrt(2 * W / 0.25)
chk("6.2 WE omega 16 rad/s", close(wf, 16))
# independent: integrate d(omega^2)/dtheta = 2 tau / I step by step
w2, th, dth = 0.0, 0.0, 1e-4
while th < 6 - 1e-12:
    tau = 2 * th if th < 4 else 8
    w2 += 2 * tau / 0.25 * dth
    th += dth
chk("6.2 WE numeric integration", close(math.sqrt(w2), 16, 1e-3))
chk("6.2 WE average-torque check", close(4 * 4, 16))
# ---------- 6.2 Try It: I = 0.80 at 25 rad/s ----------
K0 = 0.5 * 0.80 * 25 ** 2
d1 = K0 / 4.0
chk("6.2 TI (a) K0 = 250 J", close(K0, 250))
chk("6.2 TI (a) 62.5 rad = 9.95 rev", close(d1, 62.5) and close(d1 / (2 * math.pi), 9.95))
alpha = -4.0 / 0.80
chk("6.2 TI (a) kinematics check", close((0 - 25 ** 2) / (2 * alpha), 62.5))
d2 = K0 / (6.0 - 4.0)
chk("6.2 TI (b) 125 rad = 19.9 rev", close(d2, 125) and close(d2 / (2 * math.pi), 19.9))
chk("6.2 TI (b) motor work 750 J, friction -500 J", close(6.0 * d2, 750) and close(-4.0 * d2, -500)
    and close(6.0 * d2 - 4.0 * d2, K0))

# ---------- 6.3 worked example ----------
m, v, rperp = 0.40, 5.0, 1.2
Q = (1.6, 1.2)
r = math.hypot(*Q)
Lz = Q[0] * (m * 0) - Q[1] * (m * v)  # r x p, z-component, velocity +x
chk("6.3 WE (a) Q is 2.0 m from O", close(r, 2.0))
chk("6.3 WE (a) L = -2.4 (clockwise)", close(Lz, -2.4))
chk("6.3 WE (a) r m v sin(theta) check", close(r * m * v * (rperp / r), 2.4))
L0 = 0.30 * 4.0
Lf = L0 + 0.80 * 3.0
chk("6.3 WE (b) L0 1.2, impulse 2.4, L 3.6", close(L0, 1.2) and close(0.80 * 3.0, 2.4) and close(Lf, 3.6))
chk("6.3 WE (b) omega 12", close(Lf / 0.30, 12))
chk("6.3 WE (b) tau = I alpha check", close(4.0 + 0.80 / 0.30 * 3.0, 12))
# ---------- 6.3 Try It ----------
chk("6.3 TI (a) L = 0.900", close(0.20 * 6.0 * 0.75, 0.900))
tau = 30 * 1.5
J = tau * 4.0
L0 = 180 * 0.50
chk("6.3 TI (b) tau 45, impulse 180, L0 90", close(tau, 45) and close(J, 180) and close(L0, 90))
chk("6.3 TI (b) omega 1.50", close((L0 + J) / 180, 1.50))
chk("6.3 TI (b) alpha check", close(0.50 + tau / 180 * 4.0, 1.50))

# ---------- 6.4 worked example: rod 0.30 kg, 0.60 m, pin at center; clay 0.050 kg at 4.0 m/s ----------
mr, Lr, mc, vc = 0.30, 0.60, 0.050, 4.0
Li = mc * vc * (Lr / 2)
If = mr * Lr ** 2 / 12 + mc * (Lr / 2) ** 2
wf = Li / If
Ki = 0.5 * mc * vc ** 2
Kf = 0.5 * If * wf ** 2
chk("6.4 WE L_i = 0.060", close(Li, 0.060))
chk("6.4 WE I_f = 0.0090 + 0.0045 = 0.0135", close(mr * Lr ** 2 / 12, 0.0090) and close(mc * 0.09, 0.0045) and close(If, 0.0135))
chk("6.4 WE omega_f = 4.44", close(wf, 4.44))
chk("6.4 WE K_i 0.40, K_f 0.133, lost 67%", close(Ki, 0.40) and close(Kf, 0.133) and close((Ki - Kf) / Ki, 0.667))
chk("6.4 WE clay speed after 1.33 m/s (arrows 2.4 and 0.8 at 0.6 per m/s)", close(wf * 0.30, 1.333) and close(0.6 * vc, 2.4) and close(0.6 * wf * 0.30, 0.8))
chk("6.4 WE sense: clay +y at +x end -> counterclockwise", (Lr / 2) * vc > 0)
# ---------- 6.4 Try It: turntable 0.050 at 30 rad/s, ring 0.025 dropped on ----------
Li = 0.050 * 30
wf = Li / (0.050 + 0.025)
Ki = 0.5 * 0.050 * 30 ** 2
Kf = 0.5 * 0.075 * wf ** 2
chk("6.4 TI (a) omega_f = 20.0", close(wf, 20.0))
chk("6.4 TI (b) K 22.5 -> 15.0, lost 1/3", close(Ki, 22.5) and close(Kf, 15.0) and close((Ki - Kf) / Ki, 1 / 3))

# ---------- 6.5 worked example: solid cylinder 2.0 kg on 30 deg ----------
M, th = 2.0, math.radians(30)
# unknowns a, f: M a + f = M g sin ; f - (1/2) M a = 0
a = M * g * math.sin(th) / (M + 0.5 * M)
f = 0.5 * M * a
FN = M * g * math.cos(th)
chk("6.5 WE a = 3.27", close(a, 3.27))
chk("6.5 WE f_s = 3.27 N", close(f, 3.27))
chk("6.5 WE F_N 17.0, mu_s 0.192", close(FN, 17.0) and close(f / FN, 0.192))
chk("6.5 WE general a = g sin/(1+beta)", close(g * math.sin(th) / 1.5, a))
h = 1.5 * math.sin(th)
vb = math.sqrt(2 * g * h / 1.5)
chk("6.5 WE (b) h = 0.75, v = 3.13", close(h, 0.75) and close(vb, 3.13))
chk("6.5 WE (b) kinematics check v^2 = 2 a d = 9.8", close(2 * a * 1.5, 9.8) and close(vb ** 2, 9.8))
# FBD arrow lengths: Mg -> 1.6 and F_N -> 1.386 are to scale (F_N / Mg = cos 30); f_s is drawn
# longer than scale (0.45) so it stays visible, and the text does not claim it is to scale.
chk("6.5 WE FBD: F_N / Mg arrow ratio = cos 30", close(1.386 / 1.6, math.cos(th), 1e-3))
# ---------- 6.5 Try It: hollow sphere, h = 1.2 m ----------
beta = 2 / 3
v = math.sqrt(2 * g * 1.2 / (1 + beta))
chk("6.5 TI (a) v = 3.76", close(v, 3.76))
# independent: energy bookkeeping per kg with v and omega = v/R (R = 1)
chk("6.5 TI (a) energy check", close(0.5 * v ** 2 + 0.5 * beta * v ** 2, g * 1.2))
chk("6.5 TI (b) rotational fraction 40%", close((0.5 * beta * v ** 2) / (g * 1.2), 0.40))

# ---------- 6.6 worked example: ellipse rp 7.0e6, ra 2.1e7, vp 9.24e3 ----------
rp, ra, vp = 7.0e6, 2.1e7, 9.24e3
va = vp * rp / ra
GM = G * ME
Ep = 0.5 * vp ** 2 - GM / rp
Ea = 0.5 * va ** 2 - GM / ra
chk("6.6 WE v_a = 3.08e3", close(va, 3.08e3))
chk("6.6 WE energy per kg -1.42e7 at both points", close(Ep, -1.42e7) and close(Ea, -1.42e7))
# independent: vp from the two conservation laws together
vp_exact = math.sqrt(2 * GM * ra / (rp * (rp + ra)))
chk("6.6 WE stated v_p consistent with both laws", close(vp_exact, vp, 2e-3))
# graph: semi-major 14, centre (7, 0), focus at the origin, b = 12.124
a_, c_ = (7 + 21) / 2, (21 - 7) / 2
chk("6.6 WE graph ellipse a 14, c 7, b 12.124", close(a_, 14) and close(c_, 7) and close(math.sqrt(a_ ** 2 - c_ ** 2), 12.124, 1e-4))
chk("6.6 WE graph arrows 0.5 per km/s", close(0.5 * vp / 1e3, 4.62) and close(0.5 * va / 1e3, 1.54))
# ---------- 6.6 Try It: 600 km circular orbit ----------
r = RE + 6.0e5
v = math.sqrt(GM / r)
T = 2 * math.pi * r / v
vesc = math.sqrt(2 * GM / r)
chk("6.6 TI (a) r = 6.97e6", close(r, 6.97e6))
chk("6.6 TI (a) v = 7.56e3", close(v, 7.56e3))
chk("6.6 TI (a) T = 5.79e3 s = 96.6 min", close(T, 5.79e3) and close(T / 60, 96.6))
chk("6.6 TI (a) T from Kepler form 2 pi sqrt(r^3/GM)", close(2 * math.pi * math.sqrt(r ** 3 / GM), T))
chk("6.6 TI (b) v_esc = 1.07e4 = sqrt(2) v", close(vesc, 1.07e4) and close(vesc / v, math.sqrt(2)))
chk("6.6 TI (b) E = 0 at v_esc", abs(0.5 * vesc ** 2 - GM / r) < 1e-6 * GM / r)
chk("6.6 TI (b) extra speed 3.13e3", close(vesc - v, 3.13e3))

for name, ok in out:
    print(ok, name)
print("ALL TRUE" if all(ok for _, ok in out) else "SOME FALSE", f"({len(out)} checks)")
