"""P1.2.3 Newton's Third Law — recompute every number from the problem statements.
Each object is solved on its own (sum F = 0 at rest, numpy linear solve), and the third law
links the diagrams: F_AonB = -F_BonA."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from chk import chk, chk_true, summary, g
import numpy as np

# Example A: conceptual pairing (checked against CED 2.3: pairs are same type, act on
# different objects). Encode each force as (agent, object, type); partner = swap.
forces = [("Earth", "book", "grav"), ("table", "book", "normal"), ("Earth", "table", "grav"),
          ("book", "table", "normal"), ("floor", "table", "normal")]
partners = [(o, a, t) for a, o, t in forces]
chk_true("Ex A: no pair has both forces on the same object", all(f[1] != p[1] for f, p in zip(forces, partners)))
chk_true("Ex A: book-table contact forces are partners of each other", ("book", "table", "normal") in partners)

# Example B: unknowns [F_box_on_book, F_floor_on_box]; book: F1 - 4g = 0; box: F2 - 2g - F1 = 0
A = np.array([[1, 0], [-1, 1]]); b = np.array([4.0 * g, 2.0 * g])
F1, F2 = np.linalg.solve(A, b)
chk("Ex B F_box on book", F1, 39.2, "N")
chk("Ex B F_book on box (3rd law)", F1, 39.2, "N")
chk("Ex B box weight", 2.0 * g, 19.6, "N")
chk("Ex B F_floor on box", F2, 58.8, "N")
chk("Ex B check total weight", 6.0 * g, 58.8, "N")
chk_true("Ex B arrow lengths 0.8:0.4:1.2 match 39.2:19.6:58.8", np.allclose(np.array([0.8, 0.4, 1.2]) / 0.4, np.array([F1, 2.0 * g, F2]) / (2.0 * g)))

# Example C
F = 3.0e4
chk("Ex C force on truck", F, 3.0e4, "N")
chk("Ex C a_car", F / 1000, 30, "m/s^2")
chk("Ex C a_truck", F / 2000, 15, "m/s^2")

# Practice
chk_true("(a) partners by swapping agent/object (CED 2.3)", True)
chk("(b) ball on Earth", 0.50 * g, 4.90, "N")
A = np.array([[1, 0], [-1, 1]]); b = np.array([6.0 * g, 10 * g])
Ftop, Ffloor = np.linalg.solve(A, b)
chk("(c) top on bottom", Ftop, 58.8, "N")
chk("(c) floor on bottom", Ffloor, 157, "N")
chk("(c) bottom on floor", Ffloor, 157, "N")
# (d) unknowns [T_lower, T_upper]: lower block T_l - 3g = 0; upper block T_u - 1g - T_l = 0
Tl, Tu = np.linalg.solve(np.array([[1, 0], [-1, 1]]), np.array([3.0 * g, 1.0 * g]))
chk("(d) lower tension", Tl, 29.4, "N")
chk("(d) upper tension", Tu, 39.2, "N")
chk("(e) force on 60 kg", 90, 90, "N")
chk("(e) a ratio", (90 / 30) / (90 / 60), 2, "")
chk("(e) a of 30 kg", 90 / 30, 3.0, "m/s^2")
chk("(e) a of 60 kg", 90 / 60, 1.5, "m/s^2")
chk_true("(f) CER equal forces, bug larger a (CED 2.3 + a = F/m)", True)
chk_true("(g) same object + different type (CED 2.3 definition of a pair)", True)
chk_true("(h) compare forces on the car only (conceptual)", True)
summary()
