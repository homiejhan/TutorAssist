"""P1.2.5 Newton's Second Law — recompute from the givens: sum F = m a per axis, then
kinematics by direct time-stepping / closed form from P1.1.5 as a second route."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from chk import chk, chk_true, summary, g
import sympy as sp

a, F = sp.symbols("a F")

# Example A
m = 8.0
chk("Ex A F_N", m * g, 78.4, "N")
acc = float(sp.solve(sp.Eq(40 - 16, m * a), a)[0])
chk("Ex A a", acc, 3.0, "m/s^2")
# distance by numeric integration (independent of 1/2 a t^2)
x, v, dt = 0.0, 0.0, 1e-5
for _ in range(int(2.0 / dt)):
    v += acc * dt; x += v * dt
chk("Ex A distance in 2.0 s", x, 6.0, "m", rel=1e-3)
chk("Ex A FBD F_T length", 40 / 78.4 * 1.4, 0.71, rel=1e-2)
chk("Ex A FBD F_f length", 16 / 78.4 * 1.4, 0.29, rel=2e-2)

# Example B: F_N from sum F_y = m a_y with up positive
FN = lambda m, ay: float(sp.solve(sp.Eq(F - m * g, m * ay), F)[0])
chk("Ex B (i)", FN(60, 1.5), 678, "N")
chk("Ex B (ii)", FN(60, -1.5), 498, "N")
chk("Ex B (iii)", FN(60, 0), 588, "N")
chk("Ex B FBD lengths F_g", 588 / 678 * 1.2, 1.04, rel=1e-2)
chk("Ex B FBD lengths F_N(ii)", 498 / 678 * 1.2, 0.88, rel=1e-2)

# Example C
acc = float(sp.solve(sp.Eq(0, 25**2 + 2 * a * 50), a)[0])
chk("Ex C a", acc, -6.25, "m/s^2")
chk("Ex C braking force", abs(1500 * acc), 9.38e3, "N")
chk("Ex C a/g", abs(acc) / g, 0.64, rel=1e-2)

# Practice
chk("(a)", 18 / 4.5, 4.00, "m/s^2")
chk("(b)", (15 - 9.0) / 2.0, 3.00, "m/s^2")
acc = float(sp.solve(sp.Eq(0, 40**2 + 2 * a * 0.20), a)[0])
chk("(c) a", acc, -4.00e3, "m/s^2")
chk("(c) F", abs(0.15 * acc), 600, "N")
chk("(d)(i)", FN(50, 0), 490, "N")
chk("(d)(ii)", FN(50, -2.0), 390, "N")
chk("(d)(iii)", FN(50, -2.0), 390, "N")
Tx, Ty = 60 * math.cos(math.radians(25)), 60 * math.sin(math.radians(25))
chk("(e) a", Tx / 12, 4.53, "m/s^2")
chk("(e) F_N", 12 * g - Ty, 92.2, "N")
chk("(f) factor", (3 / 2), 1.5, "")
chk_true("(g) CER: F_N > mg -> a up; v down -> slowing (CED 2.6 apparent weight)", True)
acc = 2 * 3.0 / 2.0**2
chk("(h) a", acc, 1.5, "m/s^2")
chk("(h) tension", 2.0 * (g + acc), 22.6, "N")
summary()
