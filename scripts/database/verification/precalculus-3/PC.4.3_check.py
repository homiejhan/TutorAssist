"""PC.4.3 checks: unit-circle values recomputed with sympy from the problem statements."""
import sympy as sp
pi, sqrt, R = sp.pi, sp.sqrt, sp.Rational
eq = lambda a, b: sp.simplify(a - b) == 0
P = lambda t: (sp.cos(t), sp.sin(t))
peq = lambda p, q: eq(p[0], q[0]) and eq(p[1], q[1])
out = []
# Key idea: Quadrant I table
tab = {0: (1, 0), pi/6: (sqrt(3)/2, R(1, 2)), pi/4: (sqrt(2)/2, sqrt(2)/2), pi/3: (R(1, 2), sqrt(3)/2), pi/2: (0, 1)}
out.append(("QI table", all(peq(P(t), v) for t, v in tab.items())))
x = sp.symbols('x', positive=True)
out.append(("pi/4 from 2x^2=1", sp.solve(2*x**2 - 1, x) == [sqrt(2)/2]))
# Example A
x0, y0 = R(-8, 17), R(-15, 17)
out.append(("A on circle", x0**2 + y0**2 == 1))
out.append(("A six functions", (y0, x0, y0/x0, 1/y0, 1/x0, x0/y0) == (R(-15, 17), R(-8, 17), R(15, 8), R(-17, 15), R(-17, 8), R(8, 15))))
# Example B
out.append(("B(i) 5pi/6", peq(P(5*pi/6), (-sqrt(3)/2, R(1, 2))) and eq(sp.tan(5*pi/6), -sqrt(3)/3)))
out.append(("B(ii) 4pi/3", peq(P(4*pi/3), (-R(1, 2), -sqrt(3)/2)) and eq(sp.tan(4*pi/3), sqrt(3))))
out.append(("B(iii) 11pi/6", peq(P(11*pi/6), (sqrt(3)/2, -R(1, 2))) and eq(sp.tan(11*pi/6), -sqrt(3)/3)))
out.append(("B ref numbers", eq(pi - 5*pi/6, pi/6) and eq(4*pi/3 - pi, pi/3) and eq(2*pi - 11*pi/6, pi/6)))
# Example C
out.append(("C(i) 3pi/4", peq(P(3*pi/4), (-sqrt(2)/2, sqrt(2)/2))))
out.append(("C(ii) -pi/4", peq(P(-pi/4), (sqrt(2)/2, -sqrt(2)/2)) and peq(P(-pi/4), P(7*pi/4))))
t = 3*pi/2
out.append(("C(iii) 3pi/2", sp.sin(t) == -1 and sp.cos(t) == 0 and 1/sp.sin(t) == -1 and sp.cos(t)/sp.sin(t) == 0 and sp.tan(t) is sp.zoo))
# Example D
tip = (6*sp.cos(2*pi/3), 6*sp.sin(2*pi/3))
out.append(("D tip (-3, 3sqrt3) ~ 5.20", peq(tip, (-3, 3*sqrt(3))) and round(float(3*sqrt(3)), 2) == 5.20 and eq(sqrt(tip[0]**2 + tip[1]**2), 6)))
# Common mistakes
out.append(("mistakes values", eq(sp.cos(2*pi/3), -R(1, 2)) and eq(sp.sin(pi/6), R(1, 2))))
# Practice
y = sp.symbols('y')
ys = [s for s in sp.solve(R(20, 29)**2 + y**2 - 1, y) if s < 0]
out.append(("(a) y=-21/29, tan -21/20", ys == [R(-21, 29)] and R(-21, 29)/R(20, 29) == R(-21, 20)))
xb, yb = -sqrt(5)/3, -R(2, 3)
out.append(("(b) on circle & six", eq(xb**2 + yb**2, 1) and eq(yb/xb, 2*sqrt(5)/5) and eq(1/yb, -R(3, 2)) and eq(1/xb, -3*sqrt(5)/5) and eq(xb/yb, sqrt(5)/2)))
out.append(("(c)", peq(P(7*pi/6), (-sqrt(3)/2, -R(1, 2))) and peq(P(5*pi/3), (R(1, 2), -sqrt(3)/2)) and peq(P(9*pi/4), (sqrt(2)/2, sqrt(2)/2)) and eq(9*pi/4 - 2*pi, pi/4) and peq(P(5*pi/4), (-sqrt(2)/2, -sqrt(2)/2))))
out.append(("(d)", eq(sp.sin(5*pi/3), -sqrt(3)/2) and eq(sp.cos(5*pi/4), -sqrt(2)/2) and eq(sp.tan(7*pi/6), sqrt(3)/3) and eq(sp.sec(7*pi/6), -2*sqrt(3)/3) and eq(sp.csc(5*pi/4), -sqrt(2))))
out.append(("(e)", (sp.sin(pi), sp.cos(pi), sp.tan(pi)) == (0, -1, 0) and (sp.sin(-pi/2), sp.cos(-pi/2)) == (-1, 0) and sp.tan(-pi/2) is sp.zoo and (sp.sin(3*pi), sp.cos(3*pi), sp.tan(3*pi)) == (0, -1, 0)))
out.append(("(f)", peq(P(-2*pi/3), (-R(1, 2), -sqrt(3)/2)) and peq(P(-7*pi/6), (-sqrt(3)/2, R(1, 2)))))
tt = sp.symbols('t')
s1 = sp.solveset(sp.Eq(sp.cos(tt), -R(1, 2)), tt, sp.Interval.Ropen(0, 2*pi))
s2 = sp.solveset(sp.Eq(sp.sin(tt), -sqrt(2)/2), tt, sp.Interval.Ropen(0, 2*pi))
out.append(("(g)", s1 == sp.FiniteSet(2*pi/3, 4*pi/3) and s2 == sp.FiniteSet(5*pi/4, 7*pi/4)))
car = (20*sp.cos(7*pi/6), 20*sp.sin(7*pi/6))
out.append(("(h) (-10sqrt3, -10)", peq(car, (-10*sqrt(3), -10)) and round(float(-10*sqrt(3)), 2) == -17.32))
for n, ok in out:
    print(ok, n)
