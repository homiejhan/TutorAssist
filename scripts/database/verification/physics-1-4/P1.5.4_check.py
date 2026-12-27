# P1.5.4 Rotational Inertia — recompute from problem statements (sympy integrals for the standard shapes)
from math import isclose
import sympy as sp
def ok(name, got, want, rel=5e-3):
    got = float(got); print(name, isclose(got, want, rel_tol=rel, abs_tol=1e-12), round(got, 6))
def I_pts(masses, axis): return sum(m*(x - axis)**2 for m, x in masses)
# standard-shape table re-derived by integration
x, r, M, R, L = sp.symbols('x r M R L', positive=True)
lam = M/L
print("rod center 1/12", sp.simplify(sp.integrate(lam*x**2, (x, -L/2, L/2)) - M*L**2/12) == 0)
print("rod end 1/3", sp.simplify(sp.integrate(lam*x**2, (x, 0, L)) - M*L**2/3) == 0)
sig = M/(sp.pi*R**2)
print("disk 1/2", sp.simplify(sp.integrate(sig*r**2*2*sp.pi*r, (r, 0, R)) - M*R**2/2) == 0)
rho = M/(sp.Rational(4, 3)*sp.pi*R**3); z = sp.symbols('z')
print("sphere 2/5", sp.simplify(sp.integrate(rho*sp.pi*(R**2 - z**2)**2/2, (z, -R, R)) - sp.Rational(2, 5)*M*R**2) == 0)
th = sp.symbols('th'); s_ = M/(4*sp.pi*R**2)
print("shell 2/3", sp.simplify(sp.integrate(s_*(R*sp.sin(th))**2*2*sp.pi*R**2*sp.sin(th), (th, 0, sp.pi)) - sp.Rational(2, 3)*M*R**2) == 0)
# Example A
ok("A center 1.0", I_pts([(2, 0), (2, 1)], 0.5), 1.0); ok("A end 2.0", I_pts([(2, 0), (2, 1)], 0), 2.0); ok("A parallel 2.0", 1.0 + 4*0.25, 2.0)
# Example B
ok("B hoop 0.18", 2*0.3**2, 0.18); ok("B disk 0.090", 0.5*2*0.3**2, 0.09)
# Example C
Icm = 0.9*1.2**2/12; ok("C Icm 0.108", Icm, 0.108); ok("C end 0.432", Icm + 0.9*0.36, 0.432); ok("C table 0.432", 0.9*1.44/3, 0.432)
# Example D
Id = 0.5*1.5*0.04 + 0.2*0.04; ok("D 0.038", Id, 0.038); ok("D 12% mass", 0.2/1.7, 0.12, 0.03); ok("D 27% of I", 0.008/0.030, 0.27, 0.02)
# (a)(b)
pts = [(1, 0), (2, 0.5), (3, 1.0)]
ok("a 3.50", I_pts(pts, 0), 3.5); ok("b 1.00", I_pts(pts, 0.5), 1.0)
# (c)
ok("c disk 0.125", 0.5*4*0.25**2, 0.125); ok("c hoop 0.250", 4*0.25**2, 0.25)
# (d)
Icm = 1.5*4/12; ok("d i 0.500", Icm, 0.5); ok("d ii 2.00", Icm + 1.5*1, 2.0); ok("d iii 0.875", Icm + 1.5*0.25, 0.875)
# (e)
ok("e 0.0700", 0.4*5*0.01 + 5*0.01, 0.07)
# (f)
ok("f R doubled x4", (0.5*1*(2*0.3)**2)/(0.5*1*0.3**2), 4); ok("f M doubled x2", (0.5*2*0.09)/(0.5*1*0.09), 2)
# (g) conceptual: pipe I = M R^2 (thin) > cylinder 1/2 M R^2 (table / CED 5.4)
print("g pipe larger", 1.0 > 0.5)
# (h)
ok("h 15.6", 10*1.44/12 + 2*20*0.36, 15.6)
