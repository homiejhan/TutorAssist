"""PC.4.11 checks: compositions evaluated directly by sympy/numerics (independent of the triangle method)."""
import math
import sympy as sp
pi, R, sqrt = sp.pi, sp.Rational, sp.sqrt
x = sp.symbols('x', real=True)
eq = lambda a, b: sp.simplify(a - b) == 0
num = lambda a, b: abs(float(a) - float(b)) < 1e-12
out = []
# inverse property facts (spot checks)
out.append(("inverse props", all(num(sp.asin(sp.sin(v)), v) for v in [-1.5, 0, 1.2]) and not num(sp.asin(sp.sin(2.5)), 2.5) and all(num(sp.acos(sp.cos(v)), v) for v in [0, 1, 3]) and num(sp.atan(sp.tan(1.2)), 1.2)))
# Case 2 lead example and Case 3
out.append(("cos(atan 5/12) = 12/13", eq(sp.cos(sp.atan(R(5, 12))), R(12, 13))))
out.append(("sin(acos x) = sqrt(1-x^2)", all(num(sp.sin(sp.acos(v)), sp.sqrt(1 - v**2)) for v in [-0.9, -0.3, 0, 0.5, 1])))
out.append(("gold", eq(sp.asin(sp.sin(5*pi/6)), pi/6)))
# Example A
out.append(("A", num(sp.sin(sp.asin(0.4)), 0.4) and sp.acos(2).is_real is not True and eq(sp.asin(sp.sin(5*pi/6)), pi/6) and eq(sp.atan(sp.tan(3*pi/4)), -pi/4)))
# Example B
out.append(("B", eq(sp.tan(sp.acos(R(8, 17))), R(15, 8)) and eq(sp.csc(sp.atan(R(7, 24))), R(25, 7)) and round(math.acos(8/17), 4) == 1.0808 and round(math.tan(1.0808), 3) == 1.875))
# Example C
out.append(("C", eq(sp.cos(sp.asin(-R(5, 13))), R(12, 13)) and eq(sp.tan(sp.acos(-R(2, 3))), -sqrt(5)/2) and round(math.acos(-2/3), 4) == 2.3005 and round(math.tan(2.3005), 3) == -1.118))
# Example D
out.append(("D tan(asin x) = x/sqrt(1-x^2)", all(num(sp.tan(sp.asin(v)), v/sp.sqrt(1 - v**2)) for v in [-0.95, -0.4, 0.2, 0.6, 0.99]) and eq(sp.tan(sp.asin(R(3, 5))), R(3, 4))))
# mistakes
out.append(("mistake acos(cos 7pi/4) = pi/4", eq(sp.acos(sp.cos(7*pi/4)), pi/4) and math.sqrt(7**2 + 24**2) == 25))
# Practice
out.append(("(a)", num(sp.cos(sp.acos(-0.3)), -0.3) and num(sp.tan(sp.atan(25)), 25) and -2.5 < -1 and eq(sp.acos(sp.cos(2*pi/3)), 2*pi/3)))
out.append(("(b)", eq(sp.asin(sp.sin(2*pi/3)), pi/3) and eq(sp.cos(-pi/3), R(1, 2)) and eq(sp.acos(sp.cos(-pi/3)), pi/3) and eq(sp.atan(sp.tan(5*pi/6)), -pi/6) and eq(sp.asin(sp.sin(7*pi/4)), -pi/4)))
out.append(("(c)", eq(sp.sin(sp.atan(R(3, 4))), R(3, 5)) and eq(sp.cos(sp.asin(R(20, 29))), R(21, 29)) and eq(sp.tan(sp.asin(R(20, 29))), R(20, 21))))
out.append(("(d)", eq(sp.sin(sp.acos(-R(7, 25))), R(24, 25)) and eq(sp.tan(sp.asin(-R(1, 4))), -sqrt(15)/15) and eq(sp.cos(sp.atan(-sqrt(3))), R(1, 2))))
vals = [-0.95, -0.5, -0.1, 0.3, 0.8]
out.append(("(e)", all(num(sp.cos(sp.atan(v*7)), 1/sp.sqrt(1 + (v*7)**2)) for v in vals) and all(num(sp.sec(sp.asin(v)), 1/sp.sqrt(1 - v**2)) for v in vals) and all(num(sp.tan(sp.acos(v)), sp.sqrt(1 - v**2)/v) for v in vals)))
out.append(("(f)", all(num(sp.sin(sp.acos(v/3)), sp.sqrt(9 - v**2)/3) for v in [-3, -2.2, 0, 1.4, 3])))
out.append(("(g) F T F", eq(sp.asin(sp.sin(pi)), 0) and all(num(sp.cos(sp.acos(v)), v) for v in [-1, -0.2, 0.7, 1]) and eq(sp.acos(sp.cos(-pi/4)), pi/4)))
out.append(("(h) h = sqrt(100-x^2), h(6) = 8", all(num(10*sp.sin(sp.acos(v/10)), sp.sqrt(100 - v**2)) for v in [0, 3, 6, 9.5]) and sp.sqrt(100 - 36) == 8))
for n, ok in out:
    print(ok, n)
