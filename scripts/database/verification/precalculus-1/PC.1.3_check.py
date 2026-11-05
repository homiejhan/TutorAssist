"""PC.1.3 checks: difference quotients recomputed from each f, compared with the lesson's answers."""
import sympy as sp

x, h, a, t = sp.symbols('x h a t')

def dq(f, var=x):
    return sp.simplify((f.subs(var, var + h) - f) / h)

def same(e1, e2):
    return sp.simplify(e1 - e2) == 0

out = []
# Example A
f = 3*x**2 - 2*x + 4
out.append(("A f(x+h) expansion", sp.expand(f.subs(x, x + h)) == sp.expand(3*x**2 + 6*x*h + 3*h**2 - 2*x - 2*h + 4)))
out.append(("A DQ = 6x + 3h - 2", same(dq(f), 6*x + 3*h - 2)))
out.append(("A check x=1,h=2: (f(3)-f(1))/2 = 10", (f.subs(x, 3) - f.subs(x, 1)) / 2 == 10 and (6*1 + 3*2 - 2) == 10))
out.append(("A f(3)=25, f(1)=5", f.subs(x, 3) == 25 and f.subs(x, 1) == 5))
# Example B
f = 5 / (x - 2)
out.append(("B DQ = -5/((x+h-2)(x-2))", same(dq(f), -5 / ((x + h - 2)*(x - 2)))))
out.append(("B check x=3,h=1: (f(4)-f(3))/1 = 5/2-5 = -5/2", f.subs(x, 4) - f.subs(x, 3) == sp.Rational(-5, 2)
            and sp.Rational(-5, (3 + 1 - 2)*(3 - 2)) == sp.Rational(-5, 2)))
# Example C
f = sp.sqrt(2*x + 1)
ans = 2 / (sp.sqrt(2*x + 2*h + 1) + sp.sqrt(2*x + 1))
diff = ((f.subs(x, x + h) - f) / h - ans)
ok = all(abs(float(diff.subs({x: xv, h: hv}))) < 1e-12 for xv, hv in [(4, 0.5), (1.3, 2.2), (0, 0.01), (7, 5)])
out.append(("C DQ = 2/(sqrt(2x+2h+1)+sqrt(2x+1)) numerically", ok))
num = sp.expand((sp.sqrt(2*x + 2*h + 1) - sp.sqrt(2*x + 1)) * (sp.sqrt(2*x + 2*h + 1) + sp.sqrt(2*x + 1)))
out.append(("C conjugate product numerator = 2h", sp.simplify(num - 2*h) == 0))
out.append(("C check x=4,h=0.5: (sqrt10 - 3)/0.5 vs 2/(sqrt10+3)",
            abs((float(sp.sqrt(10)) - 3) / 0.5 - 2 / (float(sp.sqrt(10)) + 3)) < 1e-12))
out.append(("C value ~ 0.3246", abs(2 / (float(sp.sqrt(10)) + 3) - 0.3246) < 1e-4))
out.append(("C h->0 gives 1/sqrt(2x+1)", same(sp.limit(ans, h, 0), 1 / sp.sqrt(2*x + 1))))

# Practice
out.append(("(a) 4x-7 -> 4", same(dq(4*x - 7), 4)))
fb = x**2 + 5*x
out.append(("(b) f(x+h) = x^2+2xh+h^2+5x+5h", sp.expand(fb.subs(x, x + h)) == sp.expand(x**2 + 2*x*h + h**2 + 5*x + 5*h)))
out.append(("(b) DQ = 2x + h + 5", same(dq(fb), 2*x + h + 5)))
out.append(("(c) -2x^2+3x-1 -> -4x - 2h + 3", same(dq(-2*x**2 + 3*x - 1), -4*x - 2*h + 3)))
out.append(("(d) x^3 -> 3x^2 + 3xh + h^2", same(dq(x**3), 3*x**2 + 3*x*h + h**2)))
out.append(("(e) 1/x -> -1/(x(x+h))", same(dq(1/x), -1 / (x*(x + h)))))
out.append(("(f) 3/(x+4) -> -3/((x+h+4)(x+4))", same(dq(3/(x + 4)), -3 / ((x + h + 4)*(x + 4)))))
fg = sp.sqrt(x - 3)
ansg = 1 / (sp.sqrt(x + h - 3) + sp.sqrt(x - 3))
okg = all(abs(float(((fg.subs(x, x + h) - fg) / h - ansg).subs({x: xv, h: hv}))) < 1e-12 for xv, hv in [(4, 1), (7, 2), (3.5, 0.1)])
out.append(("(g) sqrt(x-3) -> 1/(sqrt(x+h-3)+sqrt(x-3))", okg))
s = -16*t**2 + 64*t
dqs = sp.simplify((s.subs(t, a + h) - s.subs(t, a)) / h)
out.append(("(h) DQ = -32a - 16h + 64", same(dqs, -32*a - 16*h + 64)))
out.append(("(h) a=1,h=0.5 -> 24 ft/s; direct (s(1.5)-s(1))/0.5 = 24",
            dqs.subs({a: 1, h: sp.Rational(1, 2)}) == 24 and (s.subs(t, sp.Rational(3, 2)) - s.subs(t, 1)) / sp.Rational(1, 2) == 24))
out.append(("(h) s(1)=48, s(1.5)=60", s.subs(t, 1) == 48 and s.subs(t, sp.Rational(3, 2)) == 60))
out.append(("(h) h->0 at a=1 -> 32 ft/s", dqs.subs({a: 1, h: 0}) == 32))
out.append(("(h) h=0.01 -> 31.84", dqs.subs({a: 1, h: sp.Rational(1, 100)}) == sp.Rational(3184, 100)))

for name, ok in out:
    print(ok, name)
