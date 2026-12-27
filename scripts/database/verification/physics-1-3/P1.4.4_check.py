# P1.4.4 Elastic and Inelastic Collisions - recompute from problem statements.
import sympy as sp
def sf3(x, t, rel=0.005): return abs(x - t) <= rel * abs(t)
K = lambda m, v: 0.5*m*v**2
g = 9.8

def elastic(m1, m2, u1, u2):
    """Solve momentum + kinetic energy conservation with sympy (independent of the relative-velocity rule)."""
    v1, v2 = sp.symbols('v1 v2')
    sols = sp.solve([sp.Eq(m1*u1 + m2*u2, m1*v1 + m2*v2),
                     sp.Eq(sp.Rational(1, 2)*m1*u1**2 + sp.Rational(1, 2)*m2*u2**2,
                           sp.Rational(1, 2)*m1*v1**2 + sp.Rational(1, 2)*m2*v2**2)], [v1, v2])
    # discard the trivial "no collision" solution
    return [s for s in sols if not (sp.simplify(s[0] - u1) == 0 and sp.simplify(s[1] - u2) == 0)][0]

# Ex A
vf = 2.0*3.0/3.0
print("Ex A", vf == 2.0, K(2.0, 3.0) == 9.0, K(3.0, vf) == 6.0)
# Ex B
v2 = (0.50*4.0 - 0.50*1.5)/0.30
Kf = K(0.50, 1.5) + K(0.30, v2)
print("Ex B", sf3(v2, 4.17), sf3(K(0.50, 1.5), 0.56, 0.01), sf3(K(0.30, v2), 2.60), sf3(Kf, 3.17), sf3(4.0 - Kf, 0.83, 0.01), Kf > K(0.80, 2.0/0.80), K(0.80, 2.5) == 2.5)
# Ex C
s = elastic(sp.Rational(1, 2), sp.Rational(3, 10), 4, 0)
print("Ex C", s[0] == 1 and s[1] == 5)

# Practice
va = 1500*18/2500
print("(a)", sf3(va, 10.8))
Ki, Kf = K(1500, 18), K(2500, va)
print("(b)", abs(Ki - 243000) < 1e-6, sf3(Kf, 145800), sf3(Ki - Kf, 9.72e4), sf3((Ki - Kf)/Ki, 0.400))
print("(c)", sf3((80*5.0 + 100*(-3.0))/180, 0.556))
v2d = (2.0*4.0 - 2.0*(-0.80))/3.0
s = elastic(2, 3, 4, 0)
print("(d)", sf3(v2d, 3.20), abs(K(2.0, 4.0) - (K(2.0, -0.80) + K(3.0, v2d))) < 1e-9, float(s[0]) == -0.8 and abs(float(s[1]) - 3.2) < 1e-12)
s = elastic(sp.Rational(17, 100), sp.Rational(17, 100), 2, 0)
print("(e)", s[0] == 0 and s[1] == 2)
m, v = 1.3, 2.7
frac = lambda M: K(m + M, m*v/(m + M))/K(m, v)
print("(f)", abs(frac(m) - 0.5) < 1e-12, abs(frac(3*m) - 0.25) < 1e-12)
vg = 0.010*300/2.010; h = vg**2/(2*g)
print("(g)", sf3(vg, 1.49), sf3(h, 0.114))
print("(h)", abs(1500*18 - 2500*va) < 1e-9)
