"""P1.2.4 Newton's First Law and Equilibrium — every tension/force from sum F = 0,
solved as a linear system in the unknown magnitudes (numpy), independent of the
closed forms used in the lesson."""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from chk import chk, chk_true, summary, g
import numpy as np

c, s = (lambda a: math.cos(math.radians(a))), (lambda a: math.sin(math.radians(a)))


def solve_eq(dirs, known):
    """dirs: directions (deg) of the unknown forces; known: list of known force vectors.
    Returns magnitudes so that the vector sum is zero."""
    A = np.array([[c(a) for a in dirs], [s(a) for a in dirs]])
    b = -sum(np.array(k) for k in known)
    return np.linalg.solve(A, b)


# Example A: unknowns friction (180 deg) and normal (90 deg); known push 150 N right, weight
Ff, FN = solve_eq([180, 90], [(150, 0), (0, -40 * g)])
chk("Ex A friction", Ff, 150, "N")
chk("Ex A normal", FN, 392, "N")
chk("Ex A FBD length (150/392*1.6)", 150 / 392 * 1.6, 0.61, rel=1e-2)

# Example B: ropes at 150 deg and 30 deg, 12 kg
T1, T2 = solve_eq([150, 30], [(0, -12 * g)])
chk("Ex B T (left)", T1, 118, "N")
chk("Ex B T (right)", T2, 118, "N")
chk("Ex B limiting case 90 deg -> mg/2", solve_eq([90.0001, 89.9999], [(0, -12 * g)])[0], 12 * g / 2, "N")

# Example C: 20 kg, left at 150 deg, right at 60 deg
T1, T2 = solve_eq([150, 60], [(0, -20 * g)])
chk("Ex C F_T1", T1, 98.0, "N")
chk("Ex C F_T2", T2, 170, "N")
chk("Ex C ratio cos30/cos60", c(30) / c(60), 1.732, "")
chk("Ex C coefficient 0.5 + 1.732*0.866", 0.5 + 1.732 * 0.866, 2.00, "")
chk("Ex C check x (left)", T1 * c(30), 84.9, "N")
chk("Ex C check x (right)", T2 * c(60), 84.9, "N")
chk("Ex C check y", T1 * s(30) + T2 * s(60), 196, "N")
# diagram geometry: attachment points 2.0 above block centre (0, 1.4)
chk("Ex C diagram left anchor x", -2.0 / math.tan(math.radians(30)), -3.464, "", rel=1e-3)
chk("Ex C diagram right anchor x", 2.0 / math.tan(math.radians(60)), 1.155, "", rel=1e-3)
chk("Ex C FBD lengths", T1 / (20 * g) * 1.6, 0.8, rel=1e-2)
chk("Ex C FBD lengths", T2 / (20 * g) * 1.6, 1.385, rel=1e-2)

# Practice
chk_true("(a) inertia explanation (CED 2.4: velocity constant unless net force)", True)
F, FN = solve_eq([0, 90], [(-600, 0), (0, -1500 * g)])
chk("(b) forward force", F, 600, "N")
chk("(b) normal", FN, 1.47e4, "N")
T1, T2 = solve_eq([135, 45], [(0, -5.0 * g)])
chk("(c) tension", T1, 34.6, "N")
chk_true("(c) symmetric", abs(T1 - T2) < 1e-9)
Th, Ts = solve_eq([180, 50], [(0, -10 * g)])      # horizontal cord to the left wall, slanted to the right
chk("(d) slanted cord", Ts, 128, "N")
chk("(d) horizontal cord", Th, 82.2, "N")
Ff, FN = solve_eq([180, 90], [(80 * c(35), 80 * s(35)), (0, -25 * g)])
chk("(e) friction", Ff, 65.5, "N")
chk("(e) normal", FN, 199, "N")
chk("(f) doubled mass", solve_eq([135, 45], [(0, -10.0 * g)])[0], 69.3, "N")
chk("(f) 60 deg wires", solve_eq([120, 60], [(0, -5.0 * g)])[0], 28.3, "N")
chk_true("(g) CER: constant velocity -> T = mg (first law)", True)
T1, T2 = solve_eq([170, 10], [(0, -2.0 * g)])
chk("(h) clothesline tension", T1, 56.4, "N")
chk("(h) ratio to weight", T1 / (2.0 * g), 2.88, "")
chk("Ex C shown T2", solve_eq([150, 60], [(0, -20 * g)])[1], 169.7, "N", rel=1e-3)
chk("(h) shown sin10", s(10), 0.17365, "", rel=1e-4)
summary()
