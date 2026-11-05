# P1.4.2 Impulse and Change in Momentum - recompute from problem statements.
import numpy as np
def sf3(x, t, rel=0.005): return abs(x - t) <= rel * abs(t)
trap = np.trapezoid if hasattr(np, "trapezoid") else np.trapz

# Ex A
dp = 0.15*(0 - 30)
print("Ex A", abs(dp + 4.5) < 1e-12, abs(dp/0.020 + 225) < 1e-9, abs(dp/0.10 + 45) < 1e-9)
# Ex B
dpB = 0.060*(-16 - 20); dpStop = 0.060*(0 - 20)
print("Ex B", abs(dpB + 2.16) < 1e-12, abs(dpB/0.0050 + 432) < 1e-9, sf3(0.060*9.8, 0.59), abs(dpB/dpStop - 1.8) < 1e-12)
# Ex C: integrate the triangle numerically (t in s)
t = np.linspace(0, 0.005, 500001)
F = np.where(t <= 0.002, 800*t/0.002, 800*(0.005 - t)/0.003)
J = trap(F, t)
print("Ex C", abs(J - 2.0) < 1e-6, abs(J/0.50 - 4.0) < 1e-5, abs(J/0.005 - 400) < 1e-3)

# Practice
Ja = 0.43*25
print("(a)", sf3(Ja, 10.8))
print("(b)", sf3(Ja/0.0080, 1.34e3))
print("(c)", sf3(1200*15/0.12, 1.50e5))
print("(d)", sf3(70*15/0.15, 7.00e3), sf3(70*15/0.010, 1.05e5), abs((70*15/0.010)/(70*15/0.15) - 15) < 1e-9)
Je = 0.50*(4.0 - (-6.0))
print("(e)", abs(Je - 5.0) < 1e-12, abs(Je/0.025 - 200) < 1e-9)
t = np.linspace(0, 0.040, 400001)
F = np.interp(t, [0, 0.010, 0.030, 0.040], [0, 300, 300, 0])
Jf = trap(F, t)
print("(f)", abs(Jf - 9.0) < 1e-6, abs(2.0 + Jf/1.5 - 8.0) < 1e-5)
m, dv, dt = 4.0, 6.0, 0.02
print("(g)", abs((m*dv/(3*dt))/(m*dv/dt) - 1/3) < 1e-12, abs((2*m*dv/dt)/(m*dv/dt) - 2) < 1e-12)
# (h) larger dt with same F -> larger J -> larger v (impulse-momentum theorem, CED 4.2)
print("(h)", 50*0.0006/0.046 < 50*0.0009/0.046)
