"""A1.7.3 Division Properties of Exponents — recompute every example and answer-key result (sympy + fractions)."""
from sympy import symbols, simplify, Rational
from fractions import Fraction as F
x, y, a, b, m, n, k = symbols("x y a b m n k", positive=True)


def same(e1, e2):
    return simplify(e1 - e2) == 0


R = []
R.append(("key a^2/a^5", same(a**2/a**5, 1/a**3)))
R.append(("key (2a/b)^3", same((2*a/b)**3, 8*a**3/b**3)))
R.append(("gold 12m^5/4m^2", same(12*m**5/(4*m**2), 3*m**3)))
# Example A
R.append(("Ex A x^7/x^3", same(x**7/x**3, x**4)))
R.append(("Ex A 5^9/5^6 = 125", F(5**9, 5**6) == 125 and 5**9 == 1953125 and 5**6 == 15625))
R.append(("Ex A a^2/a^5", same(a**2/a**5, 1/a**3)))
R.append(("Ex A 12m^5n^2/4m^2n^6", same(12*m**5*n**2/(4*m**2*n**6), 3*m**3/n**4)))
# Example B
R.append(("Ex B (x/3)^4", same((x/3)**4, x**4/81)))
R.append(("Ex B (2a^2/b)^3", same((2*a**2/b)**3, 8*a**6/b**3)))
R.append(("Ex B (3/y)^-2", same((3/y)**-2, y**2/9)))
R.append(("Ex B check y=3", F(3, 3)**-2 == 1 and F(9, 9) == 1))
# Example C
R.append(("Ex C (2x^3)^2/(4x^4)", same((2*x**3)**2/(4*x**4), x**2)))
R.append(("Ex C check x=2", F((2*8)**2, 4*16) == 4))
R.append(("Ex C (a^4b/(ab^3))^2", same((a**4*b/(a*b**3))**2, a**6/b**4)))
R.append(("Ex C inner", same(a**4*b/(a*b**3), a**3/b**2)))
# Example D
R.append(("Ex D(i) 4.2e5", F(84, 10)*10**9 / (2*10**4) == F(42, 10)*10**5))
R.append(("Ex D(ii) 5e5", F(2*10**12, 4*10**6) == 5*10**5))
R.append(("Ex D(ii) check", 5*10**5 * 4*10**6 == 2*10**12))
# Practice
R.append(("(a) y^5", same(y**9/y**4, y**5)))
R.append(("(b) 1/16", F(2**3, 2**7) == F(1, 16)))
R.append(("(c) 3a^4/b^5", same(15*a**6*b**3/(5*a**2*b**8), 3*a**4/b**5)))
R.append(("(d) m^3/125", same((m/5)**3, m**3/125)))
R.append(("(e) 9x^8/y^4", same((3*x**4/y**2)**2, 9*x**8/y**4)))
R.append(("(f) k^3/8", same((2/k)**-3, k**3/8)))
R.append(("(g) x^5/y^2", same((x**2*y)**3/(x*y**5), x**5/y**2)))
R.append(("(h) 3.2e3", F(96, 10)*10**8 / (3*10**5) == 3200 and 3200*300000 == 960000000))
for nme, ok in R:
    print(ok, nme)
print("ALL", all(ok for _, ok in R))
