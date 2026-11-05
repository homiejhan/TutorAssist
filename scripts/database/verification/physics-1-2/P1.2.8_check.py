"""P1.2.8 Universal Gravitation — direct evaluation of F = G m1 m2 / r^2 from the givens,
ratio items recomputed by evaluating the full formula twice (not by the factor rule)."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from chk import chk, chk_true, summary, g, G
import sympy as sp

ME, MM, D = 5.97e24, 7.35e22, 3.84e8
RE = 6.37e6
MS, DS = 1.99e30, 1.50e11
Fg = lambda m1, m2, r: G * m1 * m2 / r**2

# Example A
chk("Ex A numerator", G * ME * MM, 2.93e37, "N m^2")
chk("Ex A r^2", D**2, 1.47e17, "m^2", rel=5e-3)
chk("Ex A F", Fg(ME, MM, D), 1.98e20, "N")
chk("Ex A ratio check: Moon weight at surface", MM * g, 7.20e23, "N")
chk("Ex A ratio check: D/RE", D / RE, 60.3, "")
chk("Ex A ratio check: force", MM * g / (D / RE)**2, 1.98e20, "N")

# Example B
chk("Ex B F", Fg(70, 70, 1.0), 3.27e-7, "N")
chk("Ex B weight", 70 * g, 686, "N")
chk("Ex B ratio", Fg(70, 70, 1.0) / (70 * g), 4.8e-10, "", rel=1e-2)

# Example C — evaluate with a planet whose surface pull on 1000 kg is exactly 9800 N
GM = 9.8 * RE**2           # so that G M / RE^2 = 9.8
chk("Ex C (i)", GM * 1000 / (2 * RE)**2, 2450, "N")
chk("Ex C (ii)", GM * 3000 / (2 * RE)**2, 7350, "N")

# Practice
chk("(a)", Fg(5.0, 5.0, 0.50), 6.67e-9, "N")
chk("(b) numerator", G * MS * ME, 7.92e44, "")
chk("(b)", Fg(MS, ME, DS), 3.52e22, "N")
chk("(c) factor", Fg(1, 1, 3.0) / Fg(1, 1, 1.0), 1 / 9, "")
chk("(d) factor", Fg(2, 1, 0.5) / Fg(1, 1, 1.0), 8, "")
m = sp.symbols("m", positive=True)
msol = float(sp.solve(sp.Eq(G * m**2 / 2.0**2, 1.0e-8), m)[0])
chk("(e) mass", msol, 24.5, "kg")
GM5 = 4900 / 500 * RE**2
chk("(f) force at altitude 3RE", GM5 * 500 / (4 * RE)**2, 306, "N")
chk_true("(g) CER equal (symmetric formula / third law)", math.isclose(Fg(ME, MM, D), Fg(MM, ME, D)))
x = sp.symbols("x", positive=True)
xs = [float(s) for s in sp.solve(sp.Eq(G * ME / x**2, G * MM / (D - x)**2), x) if 0 < float(s) < D]
chk("(h) balance point", xs[0], 3.46e8, "m")
chk("(h) sqrt mass ratio", math.sqrt(MM / ME), 0.111, "")
chk("(h) fraction of the way", xs[0] / D, 0.90, "", rel=1e-2)
chk("shown numerator", G * ME * MM, 2.927e37, "", rel=1e-3)
chk("shown D^2", D**2, 1.475e17, "", rel=1e-3)
summary()
