"""A2.5.2 check — recompute every example result and answer-key answer from the problem statement."""
from sympy import Rational, symbols, cbrt, root, sqrt, simplify, pi, N, S, nsimplify, Abs
x, y, a, b, m = symbols('x y a b m', positive=True)
res = []
def same(e1, e2):
    return simplify(e1 - e2) == 0
# Example A
res.append(("A cbrt(54x^7y^5)=3x^2y cbrt(2xy^2)", same(cbrt(54*x**7*y**5), 3*x**2*y*cbrt(2*x*y**2))))
# Example B
res.append(("B 5cbrt16-2cbrt54+cbrt250 = 9cbrt2", same(5*cbrt(16)-2*cbrt(54)+cbrt(250), 9*cbrt(2))))
res.append(("B numeric", abs(float(5*cbrt(16)-2*cbrt(54)+cbrt(250)) - 11.339) < 0.001))
# Example C
res.append(("C(i) cbrt(4x^2)cbrt(6x^2)=2x cbrt(3x)", same(cbrt(4*x**2)*cbrt(6*x**2), 2*x*cbrt(3*x))))
res.append(("C(ii) sqrt(x)cbrt(x)=x^(5/6)", same(sqrt(x)*cbrt(x), x**Rational(5, 6))))
res.append(("C(ii) numeric 64 -> 32", sqrt(64)*cbrt(64) == 32 and root(64**5, 6) == 32))
# Example D
res.append(("D(i) cbrt(5/(4x)) = cbrt(10x^2)/(2x)", same(cbrt(S(5)/(4*x)), cbrt(10*x**2)/(2*x))))
res.append(("D(i) numeric", abs(float(cbrt(S(5)/4)) - 1.0772) < 1e-3 and abs(float(cbrt(10)/2) - 1.0772) < 1e-3))
res.append(("D(ii) 6/root4(8y) = 3 root4(2y^3)/y", same(6/root(8*y, 4), 3*root(2*y**3, 4)/y)))
res.append(("D(ii) numeric", abs(float(6/root(8, 4)) - 3.5676) < 1e-3))
res.append(("D(iii) root6(25)=cbrt5", same(root(25, 6), cbrt(5)) and abs(float(root(25, 6)) - 1.7100) < 1e-3))
# Common mistakes numerics
res.append(("CM cbrt2+cbrt3 approx 2.70 vs cbrt5 1.71", abs(float(cbrt(2)+cbrt(3)) - 2.70) < 0.01 and abs(float(cbrt(5)) - 1.71) < 0.01))
res.append(("CM cbrt(9) approx 2.08", abs(float(cbrt(9)) - 2.08) < 0.01))
# Practice
res.append(("4a cbrt(-40a^4b^9) = -2ab^3 cbrt(5a)", same(-cbrt(40*a**4*b**9), -2*a*b**3*cbrt(5*a))))
res.append(("4b root4(48x^9y^4) = 2x^2y root4(3x)", same(root(48*x**9*y**4, 4), 2*x**2*y*root(3*x, 4))))
res.append(("4c 4cbrt24 - cbrt81 + 2cbrt3 = 7cbrt3", same(4*cbrt(24)-cbrt(81)+2*cbrt(3), 7*cbrt(3))))
res.append(("4c numeric 10.096", abs(float(7*cbrt(3)) - 10.096) < 0.001))
res.append(("4d cbrt(9m^2)cbrt(6m^2) = 3m cbrt(2m)", same(cbrt(9*m**2)*cbrt(6*m**2), 3*m*cbrt(2*m))))
res.append(("4e root6(9y^4) = cbrt(3y^2)", same(root(9*y**4, 6), cbrt(3*y**2))))
res.append(("4f cbrt(3/(4x^2)) = cbrt(6x)/(2x)", same(cbrt(S(3)/(4*x**2)), cbrt(6*x)/(2*x))))
res.append(("4f numeric 0.9086", abs(float(cbrt(S(3)/4)) - 0.9086) < 1e-3))
res.append(("4g 10/root4(8x) = 5 root4(2x^3)/x", same(10/root(8*x, 4), 5*root(2*x**3, 4)/x)))
res.append(("4g numeric 5.946", abs(float(10/root(8, 4)) - 5.946) < 1e-3))
r = cbrt(3*72*pi/(4*pi))
res.append(("4h r = 3cbrt2", same(r, 3*cbrt(2)) and abs(float(r) - 3.78) < 0.005))
res.append(("4h volume check", abs(float(Rational(4, 3)*pi*r**3 - 72*pi)) < 1e-9))
for name, ok in res:
    print(ok, name)
print("ALL", all(ok for _, ok in res))
