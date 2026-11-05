# P1.7.3 check: positions from x(t), graph readings re-derived from the plotted functions (sympy)
import math, sympy as sp
pi = math.pi
def close(x, y, rel=5e-3, ab=1e-9): return abs(x - y) <= max(rel*abs(y), ab)
t = sp.symbols('t', real=True)
out = []
# Example A: A=0.080, f=1.25
x = 0.080*sp.cos(2*sp.pi*1.25*t)
out.append(("A x(0.10)", close(float(x.subs(t, 0.10)), 0.0566)))
out.append(("A x(0.20)", close(float(x.subs(t, 0.20)), 0.0, ab=1e-9)))
out.append(("A x(0.40)", close(float(x.subs(t, 0.40)), -0.080)))
v = sp.diff(x, t); out.append(("A moving left at 0.10", float(v.subs(t, 0.10)) < 0))
out.append(("A T=0.80", close(1/1.25, 0.80)))
# Example B: x = 0.05 sin(pi t)
x = 0.05*sp.sin(sp.pi*t); v = sp.diff(x, t); a = sp.diff(v, t)
peaks = [p for p in [0.5, 2.5] if close(float(x.subs(t, p)), 0.05)]
out.append(("B peaks at 0.5 and 2.5 -> T=2", len(peaks) == 2 and close(2.5-0.5, 2.0)))
out.append(("B f", close(1/2.0, 0.50)))
out.append(("B t=0.5 v=0, a<0", abs(float(v.subs(t, 0.5))) < 1e-12 and float(a.subs(t, 0.5)) < 0))
out.append(("B t=1.0 v<0 max, a=0", float(v.subs(t, 1.0)) < 0 and abs(float(a.subs(t, 1.0))) < 1e-12 and close(abs(float(v.subs(t, 1.0))), 0.05*pi)))
# Example C / gold table: x = A cos -> v = -A w sin, a = -A w^2 cos
A, w = sp.symbols('A w', positive=True)
xc = A*sp.cos(w*t); vc = sp.diff(xc, t); ac = sp.diff(vc, t)
T = 2*sp.pi/w
row = [(sp.simplify(xc.subs(t, k*T/4)), sp.simplify(vc.subs(t, k*T/4)), sp.simplify(ac.subs(t, k*T/4))) for k in range(5)]
out.append(("table t=0", row[0] == (A, 0, -A*w**2)))
out.append(("table T/4", row[1] == (0, -A*w, 0)))
out.append(("table T/2", row[2] == (-A, 0, A*w**2)))
out.append(("table 3T/4", row[3] == (0, A*w, 0)))
out.append(("table T", row[4] == (A, 0, -A*w**2)))
out.append(("C v graph = -sin", sp.simplify(vc/(A*w) + sp.sin(w*t)) == 0))
out.append(("C a graph = -cos", sp.simplify(ac/(A*w**2) + sp.cos(w*t)) == 0))
# Degree-mode trap: cos(0.5*pi degrees)
out.append(("mistake degree mode", close(math.cos(math.radians(0.5*pi)), 1.0, rel=1e-3)))
# Practice (a) x = 0.12 cos(4 pi t)
f = 4*pi/(2*pi); out.append(("(a) f", close(f, 2.0))); out.append(("(a) T", close(1/f, 0.50)))
xa = 0.12*sp.cos(4*sp.pi*t); va = sp.diff(xa, t); aa = sp.diff(va, t)
out.append(("(b) x(0.10)", close(float(xa.subs(t, 0.10)), 0.0371)))
out.append(("(b) x(0.25)", close(float(xa.subs(t, 0.25)), -0.12)))
out.append(("(b) v=0, a>0 at 0.25", abs(float(va.subs(t, 0.25))) < 1e-12 and float(aa.subs(t, 0.25)) > 0))
# (c)
out.append(("(c) 2pi/1.5", close(2*pi/1.5, 4.19)))
out.append(("(c) x(0.5)", close(0.060*math.cos(2*pi*0.5/1.5), -0.030)))
# (d) x = -0.04 cos(2 pi t/0.6)
xd = -0.04*sp.cos(2*sp.pi*t/0.6); vd = sp.diff(xd, t); ad = sp.diff(vd, t)
out.append(("(d) A", close(max(abs(float(xd.subs(t, k/100))) for k in range(121)), 0.04)))
out.append(("(d) T,f", close(0.6, 0.60) and close(1/0.6, 1.67)))
ts = [k*0.15 for k in range(9)]
speeds = [abs(float(vd.subs(t, s))) for s in ts]
vmax = 0.04*2*pi/0.6
out.append(("(d) max speed times", [round(s, 2) for s, sv in zip(ts, speeds) if close(sv, vmax)] == [0.15, 0.45, 0.75, 1.05]))
amax = 0.04*(2*pi/0.6)**2
out.append(("(d) max +a times", [round(s, 2) for s in ts if close(float(ad.subs(t, s)), amax)] == [0.0, 0.6, 1.2]))
# (e)
out.append(("(e) t=0.30", close(float(xd.subs(t, 0.30)), 0.04) and abs(float(vd.subs(t, 0.30))) < 1e-9 and float(ad.subs(t, 0.30)) < 0))
out.append(("(e) t=0.45", abs(float(xd.subs(t, 0.45))) < 1e-9 and float(vd.subs(t, 0.45)) < 0 and abs(float(ad.subs(t, 0.45))) < 1e-9))
# (f) amplitude doubled: T unchanged (2 pi sqrt(m/k)), a_max = kA/m doubles, vmax = A w doubles
k_, m_ = 20.0, 0.5
out.append(("(f)", close(2*pi*math.sqrt(m_/k_), 2*pi*math.sqrt(m_/k_)) and close(k_*0.2/m_ / (k_*0.1/m_), 2) and close(0.2*math.sqrt(k_/m_)/(0.1*math.sqrt(k_/m_)), 2)))
# (g) released at +A: x = A cos(w t), trip +A -> -A is 0 < t < T/2. Sample v = x', a = x'' with sympy.
Ag, wg = 0.1, 2*sp.pi/1.0
xg = Ag*sp.cos(wg*t); vg = sp.diff(xg, t); ag = sp.diff(vg, t)
first = [float(z) for z in (0.05, 0.10, 0.20)]     # in (0, T/4): moving toward equilibrium
second = [float(z) for z in (0.30, 0.40, 0.45)]    # in (T/4, T/2): moving away from equilibrium
out.append(("(g) v < 0 on whole trip", all(float(vg.subs(t, z)) < 0 for z in first + second)))
out.append(("(g) +A -> 0: a same sign as v (speeds up)", all(float(ag.subs(t, z)) < 0 and float(xg.subs(t, z)) > 0 for z in first)))
out.append(("(g) 0 -> -A: a opposite to v (slows)", all(float(ag.subs(t, z)) > 0 and float(xg.subs(t, z)) < 0 for z in second)))
out.append(("(g) a = -(k/m) x everywhere", sp.simplify(ag + wg**2*xg) == 0))
# (h) x = A sin -> v = A w cos -> graph B (cos)
xs = A*sp.sin(w*t); out.append(("(h) v ~ +cos -> B", sp.simplify(sp.diff(xs, t)/(A*w) - sp.cos(w*t)) == 0))
for n, ok in out: print(ok, n)
print("ALL", all(ok for _, ok in out))
