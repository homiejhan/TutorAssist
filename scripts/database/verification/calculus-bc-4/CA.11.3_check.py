"""CA.11.3 checks: values, identities, derivatives, integrals recomputed with sympy from the
exponential definitions (not from the hyperbolic rules the lesson states)."""
import sympy as sp

x, y = sp.symbols('x y', real=True)
E = sp.exp
S = lambda t: (E(t) - E(-t)) / 2
C = lambda t: (E(t) + E(-t)) / 2
T = lambda t: S(t) / C(t)
z = lambda e: sp.simplify(sp.expand(sp.simplify(e))) == 0

res = []
# Key-idea identities and derivative table (from definitions)
res.append(("identities", z(C(x)**2 - S(x)**2 - 1) and z(1 - T(x)**2 - 1/C(x)**2)
            and z(S(x + y) - (S(x)*C(y) + C(x)*S(y))) and z(C(x + y) - (C(x)*C(y) + S(x)*S(y)))))
res.append(("derivs", z(sp.diff(S(x), x) - C(x)) and z(sp.diff(C(x), x) - S(x)) and z(sp.diff(T(x), x) - 1/C(x)**2)
            and z(sp.diff(1/S(x), x) + (1/S(x))*(C(x)/S(x))) and z(sp.diff(1/C(x), x) + (1/C(x))*T(x))
            and z(sp.diff(C(x)/S(x), x) + 1/S(x)**2)))
asinh = lambda t: sp.log(t + sp.sqrt(t**2 + 1))
acosh = lambda t: sp.log(t + sp.sqrt(t**2 - 1))
atanh = lambda t: sp.log((1 + t)/(1 - t))/2
res.append(("inverses", all(abs(float(asinh(v) - sp.asinh(v))) < 1e-12 for v in (-2, 0.3, 5))
            and all(abs(float(acosh(v) - sp.acosh(v))) < 1e-12 for v in (1, 1.5, 7))
            and all(abs(float(atanh(v) - sp.atanh(v))) < 1e-12 for v in (-0.9, 0.2, 0.6))
            and all(abs(float(sp.diff(asinh(x), x).subs(x, v) - 1/sp.sqrt(1 + v**2))) < 1e-12 for v in (-1, .5, 3))
            and all(abs(float(sp.diff(acosh(x), x).subs(x, v) - 1/sp.sqrt(v**2 - 1))) < 1e-12 for v in (1.2, 4))
            and all(abs(float(sp.diff(atanh(x), x).subs(x, v) - 1/(1 - v**2))) < 1e-12 for v in (-.5, .7))))
# Example A
l3 = sp.log(3)
res.append(("A", sp.simplify(S(l3) - sp.Rational(4, 3)) == 0 and sp.simplify(C(l3) - sp.Rational(5, 3)) == 0
            and sp.simplify(T(l3) - sp.Rational(4, 5)) == 0 and z(2*S(x)*C(x) - S(2*x))
            and sp.simplify(S(2*l3) - sp.Rational(40, 9)) == 0))
# Example B
res.append(("B", z(sp.diff(x**2*C(3*x), x) - (2*x*C(3*x) + 3*x**2*S(3*x))) and z(sp.diff(sp.log(C(x)), x) - T(x))))
# Example C
res.append(("C", sp.simplify(sp.integrate(S(x), (x, 0, sp.log(2))) - sp.Rational(1, 4)) == 0
            and z(sp.diff(T(3*x)/3, x) - 1/C(3*x)**2)))
# Example D
mid = sum(1/sp.sqrt(1 + ((k + 0.5)*0.0075)**2) for k in range(100)) * 0.0075
res.append(("D", sp.simplify(atanh(sp.Rational(3, 5)) - sp.log(2)) == 0 and sp.simplify(T(sp.log(2)) - sp.Rational(3, 5)) == 0
            and sp.simplify(sp.integrate(1/sp.sqrt(1 + x**2), (x, 0, sp.Rational(3, 4))).rewrite(sp.log) - sp.log(2)) == 0
            and abs(float(mid) - 0.69315) < 5e-6))
# Common mistake: cosh y = 5/3 -> y = +-ln 3
res.append(("mistakes", set(sp.solve(sp.Eq(C(y), sp.Rational(5, 3)), y)) == {sp.log(3), -sp.log(3)}
            and z(sp.diff(S(2*x)/2, x) - C(2*x))))
# Practice
l5 = sp.log(5)
res.append(("(a)", [sp.simplify(S(l5)), sp.simplify(C(l5)), sp.simplify(T(l5))] == [sp.Rational(12, 5), sp.Rational(13, 5), sp.Rational(12, 13)]))
res.append(("(b)", z(C(2*x) - (C(x)**2 + S(x)**2)) and z(C(2*x) - (1 + 2*S(x)**2))))
res.append(("(c)", z(sp.diff(S(x**3), x) - 3*x**2*C(x**3))))
res.append(("(d)", z(sp.diff(C(4*x)**2, x) - 4*S(8*x))))
res.append(("(e)", z(sp.diff(atanh(x/2), x) - 2/(4 - x**2))))
res.append(("(f)", z(sp.diff(S(x**2)/2, x) - x*C(x**2))))
res.append(("(g)", sp.simplify(sp.integrate(C(x), (x, 0, sp.log(4))) - sp.Rational(15, 8)) == 0))
sag = 20*sp.cosh(sp.Rational(1, 2)) - 20
slope = sp.diff(20*C(x/20), x).subs(x, 10)
res.append(("(h)", abs(float(sag) - 2.553) < 5e-4 and abs(float(20*sp.cosh(0.5)) - 22.553) < 5e-4
            and abs(float(slope) - 0.521) < 5e-4 and sp.simplify(slope - sp.sinh(sp.Rational(1, 2))) == 0))
for n, ok in res:
    print(n, ok)
