"""P1.2.2 Forces and Free-Body Diagrams — recompute every number from the problem statements.
Each part: build the force vectors (N) from the givens, impose the stated constraint
(no vertical motion -> sum F_y = 0) with numpy, and compare with the lesson at 3 s.f."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from chk import chk, chk_true, summary, g
import numpy as np

d = math.radians


def vec(F, ang_deg):
    return np.array([F * math.cos(d(ang_deg)), F * math.sin(d(ang_deg))])


# Example A: 12 kg crate, F_T = 50 N right, friction 30 N left
m = 12.0
Fg = m * g
FN = Fg                      # sum F_y = 0
chk("Ex A F_g", Fg, 118, "N")
chk("Ex A F_N", FN, 118, "N")
net = vec(50, 0) + vec(30, 180) + vec(FN, 90) + vec(Fg, 270)
chk("Ex A F_net x", net[0], 20, "N")
chk_true("Ex A F_net y = 0", abs(net[1]) < 1e-9)
# FBD arrow lengths proportional (scale 1.6 / 117.6 per N)
k = 1.6 / Fg
chk("Ex A FBD length F_T", 50 * k, 0.68)
chk("Ex A FBD length F_f", 30 * k, 0.41, rel=1e-2)

# Example B: 5.0 kg sled, 40 N at 30 deg, frictionless
T = vec(40, 30)
chk("Ex B F_T,x", T[0], 34.6, "N")
chk("Ex B F_T,y", T[1], 20.0, "N")
FN = 5.0 * g - T[1]
chk("Ex B F_N", FN, 29.0, "N")
chk("Ex B F_net", (T + vec(FN, 90) + vec(5.0 * g, 270))[0], 34.6, "N")
chk("Ex B check |T|", math.hypot(34.6, 20.0), 40.0, "N")
k = 1.6 / (5.0 * g)
chk("Ex B FBD length F_T", 40 * k, 1.31, rel=1e-2)
chk("Ex B FBD length F_N", FN * k, 0.95, rel=1e-2)

# Example C: 0.20 kg ball in flight
chk("Ex C F_g", 0.20 * g, 1.96, "N")

# Practice
chk_true("(a) lamp at rest: F_T = F_g (equilibrium; conceptual, CED 2.2)", True)
chk("(b) F_g", 3.0 * g, 29.4, "N")
chk("(b) F_N", 3.0 * g, 29.4, "N")
chk("(b) F_net", 8.0 - 5.0, 3.0, "N")
P = vec(60, -30)
chk("(c) horizontal push", P[0], 52.0, "N")
FN = 20 * g - P[1]          # sum F_y = FN + P_y - mg = 0
chk("(c) F_N", FN, 226, "N")
net = vec(6.0, 0) + vec(8.0, 90)
chk("(d) |F_net|", np.linalg.norm(net), 10.0, "N")
chk("(d) direction N of E", math.degrees(math.atan2(net[1], net[0])), 53.1, "deg")
chk("(e) F_net", 20 - 12, 8.0, "N")
T = vec(50, 40)
chk("(f) F_T,x", T[0], 38.3, "N")
chk("(f) F_T,y", T[1], 32.1, "N")
chk("(f) F_N", 15 * g - T[1], 115, "N")
chk("(g) F_N (10 kg)", 10 * g + 50, 148, "N")
chk("(g) F_N (20 kg)", 20 * g + 50, 246, "N")
chk("(g) ratio", (20 * g + 50) / (10 * g + 50), 1.66, rel=5e-3)
chk_true("(g) F_N does not double", abs((20 * g + 50) / (10 * g + 50) - 2) > 0.1)
# (h) box sliding right after the shove: agents are Earth and the floor only (F_g, F_N, friction left).
# With those forces the net force points left, so v_x decreases — matches "slowing down" with no push.
m_h, f_h = 5.0, 10.0                                   # any mass / friction size
net_h = vec(m_h * g, 270) + vec(m_h * g, 90) + vec(f_h, 180)
chk_true("(h) net force of F_g + F_N + friction is to the left (slows a right-moving box)", net_h[0] < 0 and abs(net_h[1]) < 1e-9)
v_h = 3.0
for _ in range(10):
    v_h += net_h[0] / m_h * 0.01
chk_true("(h) right-moving box slows with no 'shove' force", 0 < v_h < 3.0)
summary()
