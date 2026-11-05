"""P1.2.11 Spring Forces and Hooke's Law — Hooke's law and force balances from the givens;
graph slopes recomputed with numpy least squares."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from chk import chk, chk_true, summary, g
import numpy as np
import sympy as sp

k, dx = sp.symbols("k dx", positive=True)

# Example A
stretch = 0.270 - 0.200
chk("Ex A stretch", stretch, 0.070, "m")
kA = float(sp.solve(sp.Eq(k * stretch, 0.50 * g), k)[0])
chk("Ex A k", kA, 70, "N/m")
d2 = float(sp.solve(sp.Eq(kA * dx, 0.80 * g), dx)[0])
chk("Ex A new stretch", d2, 0.112, "m")
chk("Ex A new length", 0.200 + d2, 0.312, "m")
chk("Ex A ratio", d2 / stretch, 1.6, "")

# Example B
x = np.array([0, 0.02, 0.04, 0.06, 0.08]); F = np.array([0, 1.0, 2.1, 2.9, 4.0])
k_origin = (x @ F) / (x @ x)
chk("Ex B slope from line", (4.0 - 0) / (0.080 - 0), 50, "N/m")
chk("Ex B least squares through origin", k_origin, 49.8, "N/m")
chk_true("Ex B all points within 0.1 N of F = 50 x", np.all(np.abs(F - 50 * x) <= 0.1 + 1e-9))

# Example C
Fs = 150 * 0.040
chk("Ex C spring force", Fs, 6.0, "N")
chk("Ex C static friction", Fs, 6.0, "N")
fmax = 0.40 * 2.0 * g
chk("Ex C max static", fmax, 7.84, "N")
chk("Ex C max stretch", fmax / 150, 0.0523, "m")
chk("Ex C FBD length", Fs / (2.0 * g) * 1.4, 0.43, rel=1e-2)

# Practice
chk("(a)", 250 * 0.040, 10.0, "N")
kb = 0.30 * g / 0.060
chk("(b) k", kb, 49.0, "N/m")
chk("(c) force", kb * 0.030, 1.47, "N")
xd = np.array([0.010, 0.020, 0.030, 0.040]); Fd = np.array([0.9, 2.0, 3.1, 3.9])
k0 = (xd @ Fd) / (xd @ xd)
k1 = np.polyfit(xd, Fd, 1)[0]
chk("(d) LSQ through origin", k0, 99, "N/m", rel=1e-2)
chk("(d) LSQ with intercept", k1, 101, "N/m", rel=1e-2)
chk("(d) estimate", 4.0 / 0.040, 1.0e2, "N/m")
chk("(e) triple mass", (3 * 1.0 * g / 10) / (1.0 * g / 10), 3, "")
chk("(e) double k", (1.0 * g / 20) / (1.0 * g / 10), 0.5, "")
chk("(f) up", 1.5 * (g + 2.0) / 300, 0.059, "m")
chk("(f) down", 1.5 * (g - 2.0) / 300, 0.039, "m")
chk("(g) k_A", 1.0 * g / 0.020, 490, "N/m")
chk("(g) k_B", 1.0 * g / 0.050, 196, "N/m")
chk("(h) friction", 0.30 * 5.0 * g, 14.7, "N")
chk("(h) stretch", 0.30 * 5.0 * g / 400, 0.0368, "m")
summary()
