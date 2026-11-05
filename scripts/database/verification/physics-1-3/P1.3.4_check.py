# P1.3.4 Potential Energy - recompute from problem statements.
import math
g, G, ME, RE = 9.8, 6.67e-11, 5.97e24, 6.37e6
def sf3(x, t, rel=0.005): return abs(x - t) <= rel * abs(t)
Ug = lambda m, y: m * g * y
Us = lambda k, dx: 0.5 * k * dx**2
UG = lambda m1, m2, r: -G * m1 * m2 / r

# Ex A
print("Ex A", sf3(Ug(2.0, 1.8), 35.3), sf3(Ug(2.0, 1.8 - 0.80), 19.6),
      sf3(Ug(2.0, 0 - 0.80) - Ug(2.0, 1.0), -35.3), sf3(Ug(2.0, -0.80), -15.7), sf3(Ug(2.0, 0) - Ug(2.0, 1.8), -35.3))
# work by gravity on falling book = m g h, and dU = -W
print("Ex A2", abs((Ug(2.0, 0) - Ug(2.0, 1.8)) + 2.0*g*1.8) < 1e-12)
# Ex B
print("Ex B", abs(Us(250, 0.12) - 1.8) < 1e-12, abs(Us(250, -0.12) - 1.8) < 1e-12, abs(Us(250, 0.24) - 7.2) < 1e-12)
# Ex C
r = RE + 4.0e5
dU = UG(ME, 1000, r) - UG(ME, 1000, RE)
mgh = 1000 * g * 4.0e5
print("Ex C", sf3(r, 6.77e6), sf3(UG(ME, 1000, r), -5.88e10), sf3(dU, 3.69e9), sf3(mgh, 3.92e9), 0.05 < (mgh - dU)/dU < 0.07)

# Practice
print("(a)", sf3(Ug(55, 12), 6.47e3))
print("(b)", sf3(Ug(0.30, 3.5), 10.3), sf3(Ug(0.30, 2.0), 5.88),
      sf3(Ug(0.30, 0) - Ug(0.30, 3.5), -10.3), sf3(Ug(0.30, -1.5) - Ug(0.30, 2.0), -10.3), sf3(Ug(0.30, -1.5), -4.41))
print("(c)", sf3(Us(400, 0.26 - 0.20), 0.720))
dx = math.sqrt(2 * 3.2 / 1600)
print("(d)", sf3(dx, 0.0632), abs(Us(1600, dx) - 3.2) < 1e-12)
k1, x1 = 310.0, 0.07
print("(e)", abs(Us(2*k1, x1/2) / Us(k1, x1) - 0.5) < 1e-12)
print("(f)", sf3(UG(ME, 7.35e22, 3.84e8), -7.62e28))
dUg = UG(ME, 500, 4*RE) - UG(ME, 500, 2*RE)
print("(g)", sf3(dUg, 7.81e9), dUg > 0)
print("(h)", sf3(Ug(1.0, 1.2), 11.8), sf3(Ug(1.0, -1.2) - Ug(1.0, 0), -11.8), sf3(Ug(1.0, 0) - Ug(1.0, 1.2), -11.8))
