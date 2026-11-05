# P1.3.1 Translational Kinetic Energy - recompute every result from the problem statements.
import math

def sf3(x, target, rel=0.005):
    return abs(x - target) <= rel * abs(target)

def K(m, v):  # kg, m/s -> J
    return 0.5 * m * v**2

# Example A: 0.145 kg at 38 m/s -> ~105 J
print("Ex A", sf3(K(0.145, 38), 105))
# Example B: ratio K2/K1 = 1.5, K1 = 108000, K2 = 162000
K1, K2 = K(1500, 12), K(1000, 18)
print("Ex B", K1 == 108000 and K2 == 162000 and abs(K2 / K1 - 1.5) < 1e-12)
# Example C: v from K = 27 J, m = 0.060 kg -> 30 m/s
print("Ex C", abs(math.sqrt(2 * 27 / 0.060) - 30) < 1e-9)
# Example D: 9 + 8 = 17 J
print("Ex D", abs(K(2.0, 3.0) + K(1.0, -4.0) - 17) < 1e-9)
# Graph text: K = v^2 for m = 2.0 kg; 1->2 m/s adds 3 J, 2->3 adds 5 J
print("Graph", abs(K(2.0, 2) - K(2.0, 1) - 3) < 1e-12 and abs(K(2.0, 3) - K(2.0, 2) - 5) < 1e-12)

# Practice
print("(a)", sf3(K(0.42, 22), 102))
v_b = 90 * 1000 / 3600
print("(b)", v_b == 25 and sf3(K(1350, v_b), 4.22e5))
print("(c)", sf3(math.sqrt(2 * 45 / 0.0500), 42.4))
print("(d)", abs(K(3.0, -4.0) - 24) < 1e-12)
# (e) mass doubles, speed halves -> factor 1/2 (recompute with arbitrary m, v)
m, v = 2300.0, 17.0
print("(e)", abs(K(2 * m, v / 2) / K(m, v) - 0.5) < 1e-12)
print("(f)", abs(K(0.16, 5.0) + K(0.16, -5.0) - 4.0) < 1e-12)
print("(g)", K(60, 0) == 0 and sf3(K(60, 12), 4.32e3))
print("(h)", K(1000, 20) == K(4000, 10) == 2.0e5)
