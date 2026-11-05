# P1.7.2 check (SI units, g = 9.8)
import math
g = 9.8; pi = math.pi
def close(x, y, rel=5e-3): return abs(x - y) <= rel * max(abs(y), 1e-12)
def Ts(m, k): return 2*pi*math.sqrt(m/k)
def Tp(l, g=9.8): return 2*pi*math.sqrt(l/g)
out = []
# A
T = Ts(0.50, 32); out.append(("A T", close(T, 0.785))); out.append(("A f", close(1/T, 1.27)))
# B
l = g*2.00**2/(4*pi**2); out.append(("B l", close(l, 0.993))); out.append(("B check", close(Tp(l), 2.00)))
# C
out.append(("C(i)", close(0.60*math.sqrt(4), 1.2)))
out.append(("C(ii)", close(0.60/math.sqrt(9), 0.20)))
out.append(("C(iv)", close(math.sqrt(9.8/1.6), 2.47)))
k = 4*pi**2*1/0.36; out.append(("C check k", close(k, 109.7))); out.append(("C check T", close(Ts(4, k), 1.20)))
# D: data generated from g=9.8 and rounded
ls = [0.2, 0.4, 0.6, 0.8]; Tt = [0.90, 1.27, 1.55, 1.80]
out.append(("D table T", all(abs(Tp(L) - t) < 0.006 for L, t in zip(ls, Tt))))
T2 = [round(t*t, 2) for t in Tt]; out.append(("D T^2 row", T2 == [0.81, 1.61, 2.40, 3.24]))
slope = sum(L*y for L, y in zip(ls, T2))/sum(L*L for L in ls)
out.append(("D slope 4.03", close(slope, 4.03))); out.append(("D g", close(4*pi**2/slope, 9.8, 2e-3)))
out.append(("D quick slopes", close(3.24/0.80, 4.05) and close(2.40/0.60, 4.00)))
# Practice
T = Ts(0.80, 200); out.append(("(a) T", close(T, 0.397))); out.append(("(a) f", close(1/T, 2.52)))
T = Tp(0.45); out.append(("(b) T", close(T, 1.35))); out.append(("(b) f", close(1/T, 0.743)))
k = 4*pi**2*0.25/0.5**2; out.append(("(c) k", close(k, 39.5))); out.append(("(c) back", close(1/Ts(0.25, k), 2.0)))
gx = 4*pi**2*0.50/(44/20)**2; out.append(("(d) g", close(gx, 4.08))); out.append(("(d) back", close(Tp(0.5, gx)*20, 44)))
k_e = 4*pi**2*1.0/0.80**2; out.append(("(e)(i)", close(Ts(3.0, k_e), 1.39))); out.append(("(e)(ii)", close(Ts(1.0, k_e/2), 1.13))); out.append(("(e) base T", close(Ts(1.0, k_e), 0.80)))
l = 9.8/(4*pi**2); out.append(("(f)(i)", close(l, 0.248)))
out.append(("(f)(ii)", close(Tp(l, 3.7), 1.63))); out.append(("(f)(ii) factor", close(math.sqrt(9.8/3.7), 1.63)))
out.append(("(f)(iii)", close(3.7/(4*pi**2), 0.0937))); out.append(("(f)(iii) back", close(Tp(3.7/(4*pi**2), 3.7), 1.00)))
# (g) integrate the full pendulum equation m*l*th'' = -m*g*sin(th) for each bob (mass kept, cancels) and time a period
def T_sim(l, m, th0_deg, dt=1e-5):
    th, w, t, last = math.radians(th0_deg), 0.0, 0.0, None
    crossings = []
    while len(crossings) < 3:
        acc = -(m*g*math.sin(th))/(m*l)
        w_new = w + acc*dt; th_new = th + w_new*dt
        if th > 0 >= th_new or th < 0 <= th_new:
            crossings.append(t + dt*th/(th - th_new))
        th, w, t = th_new, w_new, t + dt
    return crossings[2] - crossings[0]
TA, TB = T_sim(0.30, 0.20, 5), T_sim(1.20, 0.80, 10)
out.append(("(g) T_A 1.10", close(TA, 1.10))); out.append(("(g) T_B 2.20", close(TB, 2.20)))
out.append(("(g) ratio 2 (not 4)", close(TB/TA, 2.0))); out.append(("(g) formula T_A", close(Tp(0.30), 1.10))); out.append(("(g) formula T_B", close(Tp(1.20), 2.20)))
# (h)
ms = [0.10, 0.20, 0.30, 0.40]; Th = [0.44, 0.63, 0.77, 0.89]
out.append(("(h) data from k=20", all(abs(Ts(m, 20) - t) < 0.006 for m, t in zip(ms, Th))))
T2 = [t*t for t in Th]; out.append(("(h) T^2", all(abs(a - b) <= 0.0005 for a, b in zip(T2, [0.194, 0.397, 0.593, 0.792]))))
slope = sum(m*y for m, y in zip(ms, T2))/sum(m*m for m in ms)
out.append(("(h) slope 1.98", close(slope, 1.98))); out.append(("(h) k 19.9", close(4*pi**2/slope, 19.9, 4e-3)))
out.append(("(h) quick", close(0.792/0.40, 1.98)))
for n, ok in out: print(ok, n)
print("ALL", all(ok for _, ok in out))
