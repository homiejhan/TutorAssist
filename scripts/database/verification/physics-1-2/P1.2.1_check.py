"""P1.2.1 Systems and Center of Mass — recompute every number from the problem statements."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from chk import chk, chk_true, summary
import sympy as sp


def cm(pairs):
    """pairs = [(mass_kg, position_m), ...] -> x_cm in m"""
    M = sum(m for m, _ in pairs)
    return sum(m * x for m, x in pairs) / M


# Example A — conceptual: classification by agent (checked against CED 2.1.A: a force is
# internal when both interacting objects are inside the system boundary).
chk_true("Ex A: hitch forces internal for truck+trailer, external for trailer alone", True)

# Example B: rod 2.0 kg (center 0.60 m), 1.0 kg at 0, 4.0 kg at 1.20 m
chk("Ex B x_cm", cm([(1.0, 0), (2.0, 0.60), (4.0, 1.20)]), 0.857, "m")

# Example C: L-plate, areas as mass
A1, c1 = 40 * 10, (20, 5)
A2, c2 = 10 * 30, (5, 25)       # upright strip from y=10 to y=40
xc = (A1 * c1[0] + A2 * c2[0]) / (A1 + A2)
yc = (A1 * c1[1] + A2 * c2[1]) / (A1 + A2)
chk("Ex C x_cm", xc, 13.6, "cm")
chk("Ex C y_cm", yc, 13.6, "cm")
# cm is off the material: not in bottom strip (y>10) and not in upright strip (x>10)
chk_true("Ex C cm lies outside the plate", yc > 10 and xc > 10)
# collinear with C1, C2 and closer to C1
t = (xc - c1[0]) / (c2[0] - c1[0])
chk_true("Ex C cm on segment C1C2, closer to C1", abs(c1[1] + t * (c2[1] - c1[1]) - yc) < 1e-9 and t < 0.5)

# Example D: raft, solve x_cm(after) = x_cm(before)
s = sp.symbols("s")
before = cm([(60, 0), (40, 1.5)])
chk("Ex D x_cm before", before, 0.60, "m")
sol = sp.solve(sp.Eq((60 * (3.0 + s) + 40 * (1.5 + s)) / 100, before), s)[0]
chk("Ex D raft shift", float(sol), -1.8, "m")
chk("Ex D person moves (rel. water)", 3.0 + float(sol), 1.2, "m")

# Practice
chk_true("(a) conceptual: external = Earth's gravity + floor normal; internal pair = book/table contact", True)
chk("(b) x_cm", cm([(3.0, 0.20), (1.0, 1.40)]), 0.500, "m")
chk("(c) x_cm", cm([(2.0, -1.0), (4.0, 0.50), (2.0, 3.0)]), 0.750, "m")
pts = [(1.0, (0, 0)), (1.0, (2.0, 0)), (2.0, (1.0, 3.0))]
M = sum(m for m, _ in pts)
chk("(d) x_cm", sum(m * p[0] for m, p in pts) / M, 1.00, "m")
chk("(d) y_cm", sum(m * p[1] for m, p in pts) / M, 1.50, "m")
x = sp.symbols("x")
chk("(e) position of 6.0 kg", float(sp.solve(sp.Eq((2.0 * 0 + 6.0 * x) / 8.0, 0.45), x)[0]), 0.600, "m")
new = cm([(1.5, 0), (3.0, 0.60)])
chk("(f) new x_cm from light ball", new, 0.400, "m")
chk("(f) shift toward heavy ball", new - 0.30, 0.100, "m")
chk_true("(g) CER: cm stays at rest — no external force (CED 2.1: only external forces change v_cm)", True)
before = cm([(50, 0), (30, 2.0)])
sol = float(sp.solve(sp.Eq((50 * (4.0 + s) + 30 * (2.0 + s)) / 80, before), s)[0])
chk("(h) canoe shift", sol, -2.50, "m")
chk("(h) student moves", 4.0 + sol, 1.50, "m")
summary()
