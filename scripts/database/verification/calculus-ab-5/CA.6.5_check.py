from sympy import *
x = symbols('x', real=True)
u = symbols('u', real=True)
I = lambda f, a, b: integrate(f, (x, a, b))
# Example A
print(I(2 - x, -1, 4) == Rational(5, 2), I(Abs(2 - x), -1, 4) == Rational(13, 2))
# Example B (semicircle checked via u-shift-free exact integral)
print(simplify(I(3, -2, 2) + integrate(sqrt(4 - u**2), (u, -2, 2)) - (12 + 2*pi)) == 0)
# Example C: build concrete f, g consistent with the givens to test the rule results
a1, a2, a3 = symbols('a1 a2 a3')
f = Piecewise((a1, x < 3), (a2, True)); g = a3 + 0*x
sol = solve([I(f, 0, 3) - 4, I(f, 3, 7) + 6, I(g, 0, 7) - 5], [a1, a2, a3])
fs, gs = f.subs(sol), g.subs(sol)
print(I(fs, 7, 3) == 6, I(fs, 0, 7) == -2, I(3*fs - 2*gs, 0, 7) == -16)
# (iv) not determined: two functions with same givens, different int_0^5
f2 = fs + Piecewise((0, x < 3), (sin(pi*(x - 3)/2), True))  # adds zero over [3,7]
print(I(f2, 3, 7) == I(fs, 3, 7), I(f2, 0, 5) != I(fs, 0, 5))
# Example D
fD = Piecewise((3, x < 1), (2*x - 5, True))
print(I(fD, -1, 4) == 6)
# (a)-(c)
print(I(x + 1, -2, 3) == Rational(15, 2))
print(simplify(integrate(sqrt(16 - u**2), (u, -4, 0)) - 4*pi) == 0)
print(I(Abs(x), -2, 4) == 10)
# (d)
p, q, r = symbols('p q r')
fd = Piecewise((p, x < 4), (q, True)); gd = r + 0*x
s = solve([I(fd, 1, 4) - 7, I(fd, 4, 9) + 3, I(gd, 1, 9) - 10], [p, q, r])
print(I(fd.subs(s), 9, 1) == -4, I(2*fd.subs(s) - gd.subs(s) + 3, 1, 9) == 22)
# (e)
hc = symbols('hc'); hd = symbols('hd')
hh = Piecewise((hc, x < 1), (hd, True))
s = solve([I(hh, -2, 5) - 12, I(hh, 1, 5) - 4], [hc, hd])
print(I(hh.subs(s), -2, 1) == 8, I(3*hh.subs(s), 1, -2) == -24)
# (f)
gf = Piecewise((4, x <= 2), (6 - x, True))
print(I(gf, 0, 8) == 14)
# (g) graph formula matches description and integrals
seg = 1 - x/2 + Abs(x - 6)/2
print(seg.subs(x, 4) == 0, seg.subs(x, 6) == -2, seg.subs(x, 8) == -2, seg.subs(x, 5) == -1, seg.subs(x, 7) == -2)
semi = integrate(sqrt(4 - u**2), (u, -2, 2))   # semicircle centered at 2, shifted
tot = simplify(semi + I(seg, 4, 8))
print(simplify(tot - (2*pi - 6)) == 0, I(seg, 8, 4) == 6, abs(float(2*pi - 6) - 0.28) < 0.005)
# (h)
ff = Rational(2) + 0*x   # constant with integral 10 over [1,6]
print(I(ff, 1, 6) == 10, I(ff - 3, 1, 6) == -5)
