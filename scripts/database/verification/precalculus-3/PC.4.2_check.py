"""PC.4.2 checks: conversions, arc length, sector area, angular/linear speed — from the statements."""
import sympy as sp
pi = sp.pi
rad = lambda deg: sp.nsimplify(deg) * pi / 180
deg = lambda r: sp.nsimplify(r) * 180 / pi
out = []
# Example A
out.append(("A(i) 150 -> 5pi/6", sp.simplify(rad(150) - 5*pi/6) == 0))
out.append(("A(ii) -225 -> -5pi/4", sp.simplify(rad(-225) + 5*pi/4) == 0))
out.append(("A(iii) 7pi/4 -> 315", sp.simplify(7*pi/4*180/pi - 315) == 0))
out.append(("A(iv) 2.5 rad ~ 143.2", round(float(2.5*180/sp.pi), 1) == 143.2))
# Example B
out.append(("B(i) 21/6=3.5 rad ~200.5 deg", sp.Rational(21, 6) == sp.Rational(7, 2) and round(float(deg(sp.Rational(7, 2))), 1) == 200.5))
out.append(("B(ii) s = 2pi ~ 6.28", sp.simplify(9*rad(40) - 2*pi) == 0 and round(float(2*pi), 2) == 6.28))
out.append(("B check fraction of circumference", sp.simplify(sp.Rational(40, 360)*2*pi*9 - 2*pi) == 0))
# Example C
A = sp.Rational(1, 2)*15**2*rad(135)
out.append(("C(i) 675pi/8 ~ 265.1", sp.simplify(A - 675*pi/8) == 0 and round(float(A), 1) == 265.1))
th = sp.symbols('th')
out.append(("C(ii) theta=3", sp.solve(sp.Eq(24, sp.Rational(1, 2)*16*th), th) == [3]))
out.append(("C check 3/8 of disk", sp.simplify(sp.Rational(135, 360)*pi*225 - 675*pi/8) == 0))
# Example D
w = 6*2*pi; v = sp.Rational(5, 2)*w
out.append(("D omega 12pi, v 30pi ~94.2, pi/2 m/s", w == 12*pi and sp.simplify(v - 30*pi) == 0 and round(float(v), 1) == 94.2 and sp.simplify(v/60 - pi/2) == 0))
out.append(("D inner horse 18pi", sp.simplify(sp.Rational(3, 2)*w - 18*pi) == 0))
out.append(("D check 6 circumferences", sp.simplify(6*2*pi*sp.Rational(5, 2) - 30*pi) == 0))
# Common mistake: r=10, 20 deg
out.append(("mistake 10pi/9 ~ 3.49", sp.simplify(10*rad(20) - 10*pi/9) == 0 and round(float(10*pi/9), 2) == 3.49))
# Practice
out.append(("(a)", [sp.simplify(rad(d)) for d in (210, -120, 72, 540)] == [7*pi/6, -2*pi/3, 2*pi/5, 3*pi]))
out.append(("(b)", [sp.simplify(x*180/pi) for x in (5*pi/12, -3*pi/2, 11*pi/9)] == [75, -270, 220] and round(float(4*180/sp.pi), 1) == 229.2))
cot = lambda a: a - 2*pi*sp.floor(a/(2*pi))
out.append(("(c)", sp.simplify(cot(19*pi/6) - 7*pi/6) == 0 and sp.simplify(cot(-7*pi/4) - pi/4) == 0))
out.append(("(d)", sp.Rational(18, 8) == sp.Rational(9, 4) and round(float(deg(sp.Rational(9, 4))), 2) == 128.92))
s = 12*rad(105)
out.append(("(e) 7pi ~ 21.99", sp.simplify(s - 7*pi) == 0 and round(float(s), 2) == 21.99))
A1 = sp.Rational(1, 2)*100*2*pi/5
r = sp.symbols('r', positive=True)
out.append(("(f) 20pi ~ 62.83; r = 4sqrt5 ~ 8.94", sp.simplify(A1 - 20*pi) == 0 and round(float(A1), 2) == 62.83 and sp.solve(sp.Eq(50, sp.Rational(1, 2)*r**2*sp.Rational(5, 4)), r) == [4*sp.sqrt(5)] and round(float(4*sp.sqrt(5)), 2) == 8.94))
wg = 180*2*pi/60; vg = 26*wg/12
out.append(("(g) 6pi ~18.85 rad/s; 13pi ~ 40.84 ft/s", sp.simplify(wg - 6*pi) == 0 and round(float(wg), 2) == 18.85 and sp.simplify(vg - 13*pi) == 0 and round(float(vg), 2) == 40.84))
vin = sp.Rational(45*5280*12, 60)
wh = vin/14
out.append(("(h) 47520 in/min, 3394.3 rad/min, 540.2 rpm", vin == 47520 and round(float(wh), 1) == 3394.3 and round(float(wh/(2*pi)), 1) == 540.2))
for n, ok in out:
    print(ok, n)
