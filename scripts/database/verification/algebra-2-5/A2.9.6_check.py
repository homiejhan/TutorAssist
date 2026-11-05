"""A2.9.6 Binomial theorem — expand with sympy and compare; coefficients via math.comb; term extraction by degree."""
import sympy as sp
from math import comb, factorial
from decimal import Decimal, getcontext
getcontext().prec = 30
x, y, a, b, m, n = sp.symbols('x y a b m n')
res = []

def expand_eq(expr, target):
    return sp.expand(expr - target) == 0

# Example A
res.append(("ExA", expand_eq((x + 2)**5, x**5 + 10*x**4 + 40*x**3 + 80*x**2 + 80*x + 32) and sum([1, 10, 40, 80, 80, 32]) == 243))
# Example B
res.append(("ExB", expand_eq((2*a - b)**4, 16*a**4 - 32*a**3*b + 24*a**2*b**2 - 8*a*b**3 + b**4) and 16 - 32 + 24 - 8 + 1 == 1))
# Example C: 4th term of (x+3y)^7 ; term with b^6 in (a-2b)^8
P = sp.Poly(sp.expand((x + 3*y)**7), x, y)
res.append(("ExC1", P.coeff_monomial(x**4 * y**3) == 945 and comb(7, 3) == 35))
Q = sp.Poly(sp.expand((a - 2*b)**8), a, b)
res.append(("ExC2", Q.coeff_monomial(a**2 * b**6) == 1792 and comb(8, 6) == 28))
# Example D
res.append(("ExD", comb(10, 3) == 120 and comb(12, 10) == 66 and [comb(7, k) for k in range(8)] == [1, 7, 21, 35, 35, 21, 7, 1] and sum(comb(7, k) for k in range(8)) == 128))
res.append(("ExD row pattern", 8*7/2 == 28 and 28*6/3 == 56 and 56*5/4 == 70))
# (a)
res.append(("(a)", factorial(6) == 720 and factorial(8)//factorial(5) == 336 and comb(9, 2) == 36 and comb(11, 8) == comb(11, 3) == 165))
# (b)
res.append(("(b)", [comb(8, k) for k in range(9)] == [1, 8, 28, 56, 70, 56, 28, 8, 1] and [comb(9, k) for k in range(10)] == [1, 9, 36, 84, 126, 126, 84, 36, 9, 1]))
# (c)
res.append(("(c)", expand_eq((x + 3)**4, x**4 + 12*x**3 + 54*x**2 + 108*x + 81) and 1 + 12 + 54 + 108 + 81 == 256))
# (d)
res.append(("(d)", expand_eq((3*m - n)**5, 243*m**5 - 405*m**4*n + 270*m**3*n**2 - 90*m**2*n**3 + 15*m*n**4 - n**5)))
# (e)
res.append(("(e)", expand_eq((x**2 + y)**6, x**12 + 6*x**10*y + 15*x**8*y**2 + 20*x**6*y**3 + 15*x**4*y**4 + 6*x**2*y**5 + y**6)))
# (f) 5th term of (a+2b)^9
R = sp.Poly(sp.expand((a + 2*b)**9), a, b)
res.append(("(f)", R.coeff_monomial(a**5 * b**4) == 2016 and comb(9, 4) == 126))
# (g) x^3 term of (2x-1)^7
S = sp.Poly(sp.expand((2*x - 1)**7), x)
res.append(("(g)", S.coeff_monomial(x**3) == 280 and comb(7, 4) == 35))
# (h)
four = sum(Decimal(comb(6, k)) * Decimal('0.01')**k for k in range(4))
exact = Decimal('1.01')**6
res.append(("(h)", round(four, 4) == Decimal('1.0615') and round(exact, 4) == Decimal('1.0615') and str(four)[:7] == '1.06152' and Decimal(comb(6, 4)) * Decimal('0.01')**4 == Decimal('0.00000015')))

for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
