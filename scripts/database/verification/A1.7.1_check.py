"""A1.7.1 Integer Exponents — recompute every example and answer-key value with exact fractions / sympy."""
from fractions import Fraction as F
from sympy import symbols, simplify, Rational

R = []
# Key idea table
R.append(("table 5^4..5^-2", [F(5)**n for n in (4, 3, 2, 1, 0, -1, -2)] == [625, 125, 25, 5, 1, F(1, 5), F(1, 25)]))
# Example A
R.append(("Ex A 2^-3", F(2)**-3 == F(1, 8)))
R.append(("Ex A 7^0, (-12)^0, 0.4^0", F(7)**0 == 1 and F(-12)**0 == 1 and F(2, 5)**0 == 1))
R.append(("Ex A (-2)^-3", F(-2)**-3 == F(-1, 8)))
R.append(("Ex A -2^-4", -(F(2)**-4) == F(-1, 16)))
R.append(("Ex A pattern", [F(2)**n for n in (1, 0, -1, -2, -3)] == [2, 1, F(1, 2), F(1, 4), F(1, 8)]))
# gold box
R.append(("gold (-3)^-4 = 1/81", F(-3)**-4 == F(1, 81)))
R.append(("gold -3^-4 = -1/81", -(F(3)**-4) == F(-1, 81)))
# Example B
R.append(("Ex B 5^-2", F(5)**-2 == F(1, 25)))
R.append(("Ex B 4^0 (-2)^-3", F(4)**0 * F(-2)**-3 == F(-1, 8)))
R.append(("Ex B 3*6^-1*(-9)^0", 3 * F(6)**-1 * F(-9)**0 == F(1, 2)))
R.append(("Ex B check 5^-2*5^2", F(5)**-2 * F(5)**2 == 1))
# Example C (symbolic)
y, k, x, a, b, c = symbols("y k x a b c", positive=True)
R.append(("Ex C 4y^-3", simplify(4*y**-3 - 4/y**3) == 0))
R.append(("Ex C 2/k^-5", simplify(2/k**-5 - 2*k**5) == 0))
R.append(("Ex C x^0 y^-2", simplify(x**0*y**-2 - 1/y**2) == 0))
R.append(("Ex C a^-3 b^2 / c^-1", simplify(a**-3*b**2/c**-1 - b**2*c/a**3) == 0))
R.append(("Ex C check k=2: 64", F(2)/F(2)**-5 == 64 and 2*2**5 == 64))
# Example D
R.append(("Ex D 10^-4", F(10)**-4 == F(1, 10000) and float(F(1, 10000)) == 0.0001))
# Common mistakes
R.append(("mistake 5x^-3 = 5/x^3", simplify(5*x**-3 - 5/x**3) == 0))
# Practice
R.append(("(a) 1/16", F(4)**-2 == F(1, 16)))
R.append(("(b) 1", F(-5)**0 == 1))
R.append(("(c) -1/32", F(-2)**-5 == F(-1, 32)))
R.append(("(d) -1/36", -(F(6)**-2) == F(-1, 36)))
R.append(("(e) 1/27", F(3)**-3 == F(1, 27)))
R.append(("(f) 5/16", 5 * F(7)**0 * F(-4)**-2 == F(5, 16)))
m, n = symbols("m n", positive=True)
R.append(("(g) 3/x^4", simplify(3*x**-4 - 3/x**4) == 0))
R.append(("(g) 7y^2", simplify(7/y**-2 - 7*y**2) == 0))
R.append(("(g) k^2/n^5", simplify(m**0*n**-5/k**-2 - k**2/n**5) == 0))
R.append(("(h) 10^-7", F(10)**-7 == F(1, 10**7) and float(F(1, 10**7)) == 1e-7))
for nme, ok in R:
    print(ok, nme)
print("ALL", all(ok for _, ok in R))
