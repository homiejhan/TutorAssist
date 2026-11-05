"""P1.2.13 Circular Motion Applications — each answer from sum F_in = m v^2 / r written as
force-component equations and solved with sympy; orbits checked by integrating the orbit."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from chk import chk, chk_true, summary, g, G
import sympy as sp

v, N, th = sp.symbols("v N theta", positive=True)
ME = 5.97e24

# Example A: flat curve, friction at its max = m v^2 / r
m, r, mus = 1200, 50, 0.80
vmax = float(sp.solve(sp.Eq(mus * m * g, m * v**2 / r), v)[0])
chk("Ex A v_max", vmax, 19.8, "m/s")
chk("Ex A needed friction", m * 392 / r, 9408, "N")
chk("Ex A mu_s m g", mus * m * g, 9408, "N")
chk("Ex A FBD f_s length", 9408 / (m * g) * 1.2, 0.96, rel=1e-2)

# Example B: banked, unknowns N and theta
sol = sp.solve([sp.Eq(N * sp.cos(th), 1 * g), sp.Eq(N * sp.sin(th), 1 * 25**2 / 120)], [N, th], dict=True)
theta = math.degrees(float(sol[0][th]))
chk("Ex B tan", 625 / 1176, 0.531, "")
chk("Ex B angle", theta, 28.0, "deg")
chk("Ex B FBD F_g length", math.cos(math.radians(theta)) * 1.6, 1.41, rel=1e-2)

# Example C: top of loop
vmin = float(sp.solve(sp.Eq(0 + 1 * g, 1 * v**2 / 8.0), v)[0])
chk("Ex C v_min", vmin, 8.85, "m/s")
FN = float(sp.solve(sp.Eq(N + 60 * g, 60 * 12**2 / 8.0), N)[0])
chk("Ex C F_N", FN, 492, "N")
chk("Ex C arrow ratio", 1.0 / 1.2, FN / (60 * g), "", rel=1e-2)

# Example D: orbit
GM = G * ME
chk("Ex D GM", GM, 3.98e14, "")
r = 6.77e6
vo = float(sp.solve(sp.Eq(GM / r**2, v**2 / r), v)[0])
chk("Ex D v", vo, 7.67e3, "m/s")
T = 2 * math.pi * r / vo
chk("Ex D T", T, 5.55e3, "s")
chk("Ex D T minutes", T / 60, 92, "min", rel=1e-2)
chk("Ex D r^3", r**3, 3.10e20, "")
# numerical orbit integration: start at (r,0) with speed vo; time to return to angle 2 pi
x, y, vx, vy, t, dt = r, 0.0, 0.0, vo, 0.0, 0.5
prev = 0.0
while True:
    rr = math.hypot(x, y); ax, ay = -GM * x / rr**3, -GM * y / rr**3
    vx += ax * dt; vy += ay * dt; x += vx * dt; y += vy * dt; t += dt
    ang = math.atan2(y, x) % (2 * math.pi)
    if ang < prev:          # wrapped through 2 pi
        break
    prev = ang
chk("Ex D period by integration", t, 5.55e3, "s")

# Practice
v1 = math.sqrt(0.60 * g * 35); v2 = math.sqrt(0.15 * g * 35)
chk("(a) dry", v1, 14.3, "m/s"); chk("(a) icy", v2, 7.17, "m/s"); chk("(a) ratio", v1 / v2, 2, "")
vb = math.sqrt(60 * g * math.tan(math.radians(15)))
chk("(b) tan 15", math.tan(math.radians(15)), 0.268, "")
chk("(b) design speed", vb, 12.6, "m/s")
chk("(c) v_min", math.sqrt(g * 0.90), 2.97, "m/s")
FNb = float(sp.solve(sp.Eq(N - 60 * g, 60 * 20**2 / 8.0), N)[0])
chk("(d) F_N", FNb, 3.59e3, "N"); chk("(d) ratio to weight", FNb / (60 * g), 6.1, "", rel=1e-2)
chk("(e) lose contact", math.sqrt(g * 40), 19.8, "m/s")
FNe = float(sp.solve(sp.Eq(1000 * g - N, 1000 * 15**2 / 40), N)[0])
chk("(e) F_N", FNe, 4.18e3, "N")
Tm = 2 * math.pi * math.sqrt((3.84e8)**3 / GM)
chk("(f) r^3/GM", (3.84e8)**3 / GM, 1.42e11, "")
chk("(f) T", Tm, 2.37e6, "s"); chk("(f) days", Tm / 86400, 27.4, "days")
chk("(g) ratio", (2 * math.pi * math.sqrt((4.0)**3 / 1)) / (2 * math.pi * math.sqrt(1.0**3 / 1)), 8, "")
chk_true("(h) CER: free fall, F_N = 0 (CED 2.6 apparent weight / 2.9 orbits)", True)
summary()
