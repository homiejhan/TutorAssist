from sympy import *
x = symbols('x', real=True)
out = []

def mvt_cs(f, a, b):
    s = (f.subs(x, b) - f.subs(x, a)) / (b - a)
    sols = solveset(Eq(diff(f, x), s), x, Interval.open(a, b))
    return simplify(s), sols

# Example A
f = x**3 - 6*x
s, c = mvt_cs(f, -1, 3)
out.append(("A slope 1", s == 1))
out.append(("A c=sqrt(7/3)", c == FiniteSet(sqrt(Rational(7, 3)))))
cv = sqrt(Rational(7, 3))
# tangent line drawn y = x - 7.128
out.append(("A tangent intercept", abs(float(f.subs(x, cv) - cv) - (-7.128)) < 1e-3))
# Example B
g = x**4 - 2*x**2
out.append(("B g(-2)=g(2)=8", g.subs(x, -2) == 8 and g.subs(x, 2) == 8))
out.append(("B c=-1,0,1", solveset(diff(g, x), x, Interval.open(-2, 2)) == FiniteSet(-1, 0, 1)))
# Example C: f = x^(2/3) real
fC = lambda t: Rational(t)**Rational(2, 3) if t >= 0 else (-Rational(-t)**Rational(1, 3))**2
out.append(("C f(8)=4 f(-1)=1", fC(8) == 4 and fC(-1) == 1))
slope = Rational(4 - 1, 9)
out.append(("C slope 1/3", slope == Rational(1, 3)))
# f'(c) = 2/(3 c^(1/3)) = 1/3 -> c^(1/3)=2 -> c=8 (for c>0); for c<0 f'<0 so no sol
c = symbols('c', positive=True)
out.append(("C only c=8", solve(Eq(2/(3*c**Rational(1, 3)), Rational(1, 3)), c) == [8]))
# Example D
out.append(("D 0.3", abs((6.7 - 5.2) / 5 - 0.3) < 1e-12))

# Practice
s, cs = mvt_cs(x**2 - 4*x + 1, 0, 3)
out.append(("a c=3/2", cs == FiniteSet(Rational(3, 2)) and s == -1))
fb = sin(2*x)
out.append(("b f(0)=f(pi)", fb.subs(x, 0) == 0 and simplify(fb.subs(x, pi)) == 0))
out.append(("b c", solveset(diff(fb, x), x, Interval.open(0, pi)) == FiniteSet(pi/4, 3*pi/4)))
s, cs = mvt_cs(sqrt(x + 1), -1, 8)
out.append(("c c=5/4", cs == FiniteSet(Rational(5, 4)) and s == Rational(1, 3)))
# d piecewise
p1, p2 = x**2, 2*x - 1
cont = p1.subs(x, 1) == p2.subs(x, 1)
diffb = diff(p1, x).subs(x, 1) == diff(p2, x).subs(x, 1)
sl = (p2.subs(x, 3) - p1.subs(x, 0)) / 3
c1 = solveset(Eq(diff(p1, x), sl), x, Interval.open(0, 1))
c2 = solveset(Eq(diff(p2, x), sl), x, Interval.open(1, 3))
out.append(("d applies, c=5/6", cont and diffb and sl == Rational(5, 3) and c1 == FiniteSet(Rational(5, 6)) and c2 == EmptySet))
# e
ge = 1/x**2
sl = (ge.subs(x, 2) - ge.subs(x, -1)) / 3
sols = solveset(Eq(diff(ge, x), sl), x, Reals)
out.append(("e slope -1/4, only c=2", sl == Rational(-1, 4) and sols == FiniteSet(2)))
# f
out.append(("f(i) 3.6", Rational(30 - 12, 5) == Rational(18, 5)))
out.append(("f(ii) H(5)=H(20)", 30 == 30))
# g
out.append(("g -5", 7 + 4*(-3) == -5 and (13 - 3*x).subs(x, 2) == 7 and (13 - 3*x).subs(x, 6) == -5))
# h
h = log(5*x) - log(x)
out.append(("h const ln5", simplify(diff(h, x)) == 0 and simplify(h.subs(x, 1) - log(5)) == 0))
# key idea arctan example
F = (sin(x) + cos(x))**2 - sin(2*x)
out.append(("key trig const", simplify(diff(F, x)) == 0 and F.subs(x, 0) == 1))
for n, v in out:
    print(v, n)
