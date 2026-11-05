"""GE.14.3 verification: three perpendiculars, projections, angle with a plane — with explicit 3-D coordinates."""
import math
import numpy as np

def v(a, b): return np.array(b, float) - np.array(a, float)
def d(a, b): return float(np.linalg.norm(v(a, b)))
def ang(u, w): return math.degrees(math.acos(np.dot(u, w) / (np.linalg.norm(u) * np.linalg.norm(w))))
def close(a, b, tol=1e-6): return abs(a - b) < tol

out = []
# key fig 1: AB perp P, BC perp DE at C => AC perp DE
A, B, C, D, E = (2.5, 2.5, 4), (2.5, 2.5, 0), (5.5, 2.5, 0), (5.5, 0.6, 0), (5.5, 5.4, 0)
out.append(('fig1 three perps', np.dot(v(B, A), v(B, C)) == 0 and np.dot(v(C, B), v(C, E)) == 0 and abs(np.dot(v(C, A), v(C, E))) < 1e-12))
# general random check of the theorem
rng = np.random.default_rng(1); okk = True
for _ in range(200):
    Bp = np.r_[rng.normal(size=2), 0]; Ap = Bp + np.array([0, 0, abs(rng.normal()) + 0.1])
    Cp = np.r_[rng.normal(size=2), 0]; t = np.cross(v(Bp, Cp), [0, 0, 1]); Ep = Cp + t
    okk &= abs(np.dot(v(Cp, Ap), v(Cp, Ep))) < 1e-9
out.append(('theorem random', bool(okk)))
# key fig 3: angle ACB is least among angles with lines through C in the plane (D sample)
A2, B2, C2, D2 = (2.0, 3.5, 3.5), (2.0, 3.5, 0), (6.5, 2.0, 0), (7.2, 5.4, 0)
out.append(('fig3 least angle', ang(v(C2, A2), v(C2, B2)) < ang(v(C2, A2), v(C2, D2))))
# Example A
A, B = (0, 0, 8), (0, 0, 0); ell = lambda t: np.array([6.0, t, 0])
dist = min(d(A, ell(t)) for t in np.linspace(-20, 20, 40001))
out.append(('Ex A', close(dist, 10, 1e-6) and close(d(A, (6, 0, 0)), 10)))
# Example B
p = math.sqrt(100 - 36); th = math.degrees(math.asin(0.6))
out.append(('Ex B', close(p, 8) and round(th, 2) == 36.87 and close(math.tan(math.radians(th)), 0.75)))
# Example C box 4x3x12
Ab, Bb, Cb, Eb = (0, 0, 0), (4, 0, 0), (4, 3, 0), (0, 0, 12)
out.append(('Ex C (i)', np.dot(v(Bb, Eb), v(Bb, Cb)) == 0))
out.append(('Ex C (ii)', round(ang(v(Cb, Eb), v(Cb, Ab)), 2) == 67.38 and close(d(Eb, Cb), 13)))
# (a) iii
out.append(('(a)', close(10*math.cos(math.radians(60)), 5)))
# (b)
A = (0, 0, 5); out.append(('(b)', close(min(d(A, (12, t, 0)) for t in np.linspace(-5, 5, 10001)), 13)))
# (c)
out.append(('(c)', close(math.sqrt(15**2 - 81), 12)))
# (d)
h = math.sqrt(400 - 256); out.append(('(d)', close(h, 12) and round(math.degrees(math.acos(0.8)), 2) == 36.87))
# (e)
Eb, Cb, Ab = (0, 0, 10), (6, 8, 0), (0, 0, 0)
out.append(('(e)', close(ang(v(Cb, Eb), v(Cb, Ab)), 45)))
# (f) A at origin, C=(8,0,0), B=(8,7.5,0), D=(0,0,6)
A, C, B, D = (0, 0, 0), (8, 0, 0), (8, 7.5, 0), (0, 0, 6)
out.append(('(f)', np.dot(v(C, D), v(C, B)) == 0 and close(d(D, C), 10) and close(d(D, B), 12.5)))
# (g)
out.append(('(g)', round(math.degrees(math.asin(5/13)), 2) == 22.62 and close(math.sqrt(169 - 25), 12)))
for n, ok in out: print(n, ok)
print('ALL', all(ok for _, ok in out))
