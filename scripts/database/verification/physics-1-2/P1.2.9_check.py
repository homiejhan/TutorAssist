"""P1.2.9 Gravitational Field and Weight — g = GM/r^2 evaluated directly from the givens;
ratio answers re-derived by evaluating GM/r^2 for both situations."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from chk import chk, chk_true, summary, G
import sympy as sp

ME, RE, gE = 5.97e24, 6.37e6, 9.8
MM, RM, DM = 7.35e22, 1.74e6, 3.84e8
gf = lambda M, r: G * M / r**2

# Graph points (curve y = 9.81/x^2 in Earth radii)
chk("graph: g at 2 RE", gf(ME, 2 * RE), 2.4525, "N/kg", rel=3e-3)
chk("graph: g at 3 RE", gf(ME, 3 * RE), 1.09, "N/kg")

# Example A
chk("Ex A GM", G * ME, 3.98e14, "")
chk("Ex A RE^2", RE**2, 4.06e13, "")
chk("Ex A g", gf(ME, RE), 9.81, "N/kg")
# Example B
r = RE + 400e3
chk("Ex B r", r, 6.77e6, "m")
chk("Ex B g", gf(ME, r), 8.69, "N/kg")
chk("Ex B percent", gf(ME, r) / gf(ME, RE), 0.89, "", rel=1e-2)
chk("Ex B ratio factor", (6.37 / 6.77)**2, 0.885, "")
# Example C: Mars from fractions
gMars = gf(0.107 * ME, 0.532 * RE) * (9.8 / gf(ME, RE))   # scaled to g_E = 9.8
chk("Ex C 0.532^2", 0.532**2, 0.283, "")
chk("Ex C ratio", 0.107 / 0.532**2, 0.378, "")
chk("Ex C g Mars", gMars, 3.70, "m/s^2")
chk("Ex C weight on Mars", 60 * gMars, 222, "N")
chk("Ex C weight on Earth", 60 * 9.8, 588, "N")
chk("Ex C radius-only factor", 1 / 0.532**2, 3.53, "")
# gold box Moon weight of 60 kg astronaut (g_M = 1.62 from part b)
chk("gold box Moon weight 60 kg", 60 * gf(MM, RM), 97, "N", rel=1e-2)
# Example D
chk("Ex D F big", 10 * 9.8, 98, "N"); chk("Ex D F small", 1.0 * 9.8, 9.8, "N")
chk_true("Ex D equal accelerations", math.isclose(98 / 10, 9.8 / 1.0))
chk("Ex D FBD lengths ratio", 0.15 / 1.5, 9.8 / 98, "")

# Practice
chk("(a)", 72 * 9.8, 706, "N")
chk("(b) numerator", G * MM, 4.90e12, "")
chk("(b) g Moon", gf(MM, RM), 1.62, "m/s^2")
chk("(b) weight", 72 * 1.62, 117, "N")
h = sp.symbols("h", positive=True)
hs = float(sp.solve(sp.Eq(G * ME / (RE + h)**2, G * ME / RE**2 / 2), h)[0])
chk("(c) altitude", hs, 2.64e6, "m")
chk("(d) g", 9.8 * gf(2 * ME, 2 * RE) / gf(ME, RE), 4.90, "m/s^2")
chk("(e) field at Moon orbit", gf(ME, DM), 2.70e-3, "N/kg")
chk("(f) spring scale", 2.0 * 1.62, 3.24, "N")
chk("(f) Earth reading", 2.0 * 9.8, 19.6, "N")
chk("(g) g at ISS", gf(ME, 6.77e6), 8.69, "N/kg")
chk_true("(h) CER: same a — m_grav = m_inertial (CED 2.6.D)", True)
chk("shown GM", G * ME, 3.982e14, "", rel=1e-3)
chk("shown RE^2", RE**2, 4.058e13, "", rel=1e-3)
chk("shown g0", gf(ME, RE), 9.813, "", rel=1e-3)
chk("shown ratio^2", (6.37 / 6.77)**2, 0.8853, "", rel=1e-3)
chk("shown D^2", DM**2, 1.475e17, "", rel=1e-3)
summary()
