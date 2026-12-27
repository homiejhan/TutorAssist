"""A1.7.2 Multiplication Properties of Exponents — recompute every example and answer-key result (sympy)."""
from sympy import symbols, simplify, Rational, Integer, expand
from fractions import Fraction as F
x, y, a, b, m, k, p = symbols("x y a b m k p", positive=True)


def same(e1, e2):
    return simplify(e1 - e2) == 0


R = []
# Key idea
R.append(("key (3a^2b)(-5a^4b^3)", same((3*a**2*b)*(-5*a**4*b**3), -15*a**6*b**4)))
R.append(("key (3x^2)^3", same((3*x**2)**3, 27*x**6)))
R.append(("key (x^6)^4", same((x**6)**4, x**24)))
R.append(("gold 2^3*2^4=128 != 4^7", 2**3 * 2**4 == 128 and 4**7 != 128))
R.append(("gold (x+y)^2 != x^2+y^2 at 1,1", (1 + 1)**2 != 1**2 + 1**2))
# Example A
R.append(("Ex A x^4 x^3", same(x**4 * x**3, x**7)))
R.append(("Ex A 2^5 2^-2 = 8", F(2)**5 * F(2)**-2 == 8))
R.append(("Ex A monomials", same((3*a**2*b)*(-5*a**4*b**3), -15*a**6*b**4)))
R.append(("Ex A y^-3 y^5 y", same(y**-3 * y**5 * y, y**3)))
# Example B
R.append(("Ex B (x^3)^5", same((x**3)**5, x**15)))
R.append(("Ex B (2^4)^-1 = 1/16", F(2**4)**-1 == F(1, 16)))
R.append(("Ex B (m^-2)^-3", same((m**-2)**-3, m**6)))
# Example C
R.append(("Ex C (3x^2)^3", same((3*x**2)**3, 27*x**6)))
R.append(("Ex C (-2a^3b)^4", same((-2*a**3*b)**4, 16*a**12*b**4)))
R.append(("Ex C (-5y^3)^3", same((-5*y**3)**3, -125*y**9)))
R.append(("Ex C (xy^-2)^-3", same((x*y**-2)**-3, y**6/x**3)))
R.append(("Ex C check x=2,y=1", F(2)**-3 == F(1, 8)))
# Example D
R.append(("Ex D(i) 1.5e11", F(3)*10**8 * F(5)*10**2 == F(15, 10)*10**11))
R.append(("Ex D(ii) 3e8", 6*10**3 * 5*10**4 == 3*10**8))
# Practice
R.append(("(a) m^7", same(m**5*m**2, m**7)))
R.append(("(b) 9", F(3)**-4 * F(3)**6 == 9))
R.append(("(c) 8x^4y^6", same((2*x**3*y)*(4*x*y**5), 8*x**4*y**6)))
R.append(("(d) k^12", same((k**4)**3, k**12)))
R.append(("(e) 1/p^8", same((p**-2)**4, 1/p**8)))
R.append(("(f) -27a^6b^12", same((-3*a**2*b**4)**3, -27*a**6*b**12)))
R.append(("(g) 4x^3y^6", same((2*x**-1*y**3)**2 * x**5, 4*x**3*y**6)))
R.append(("(h) 3e8", F(75, 10)*10**3 * 4*10**4 == 3*10**8 and 7500*40000 == 300000000))
for n, ok in R:
    print(ok, n)
print("ALL", all(ok for _, ok in R))
