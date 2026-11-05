"""A1.1.2 The Real Number System — recompute every classification, ordering and closure claim."""
from fractions import Fraction as F
from sympy import sqrt, Rational, nsimplify, pi, S, Integer, N
import math

def classify(x):
    """x a sympy number -> set of names"""
    names = set()
    if x.is_rational:
        names.add('rational')
        if x.is_integer:
            names.add('integer')
            if x >= 0: names.add('whole')
            if x >= 1: names.add('natural')
    else:
        names.add('irrational')
    return names

# Example A
print(classify(sqrt(36)) == {'natural','whole','integer','rational'})
print(classify(Integer(-4)) == {'integer','rational'})
print(classify(Rational(2,3)) == {'rational'})           # 0.\overline{6} = 2/3
print(nsimplify('0.6666666666666666', rational=True, tolerance=1e-12) == Rational(2,3))
print(classify(sqrt(11)) == {'irrational'})
print(classify(Integer(0)) == {'whole','integer','rational'})
# Example B: integers between -3 and 2; integers between 0 and 1 is empty
print([k for k in range(-3, 3) if -3 < k < 2] == [-2, -1, 0, 1])
print([k for k in range(0, 2) if 0 < k < 1] == [])
# Example C: order of -sqrt5, -2.2, -9/4, -2.\overline{2}
vals = {'-sqrt5': -math.sqrt(5), '-2.2': -2.2, '-9/4': -2.25, '-2.(2)': -20/9}
order = sorted(vals, key=vals.get)
print(order == ['-9/4', '-sqrt5', '-2.(2)', '-2.2'])
print(round(-math.sqrt(5), 4) == -2.2361 and round(-20/9, 4) == -2.2222)
print(2.25**2 == 5.0625 and 5.0625 > 5)
# Example D: closure checks
S01 = {0, 1}
print(all(a*b in S01 for a in S01 for b in S01))          # closed under *
print(not all(a+b in S01 for a in S01 for b in S01) and 1+1 == 2)
print(sqrt(2)*sqrt(2) == 2)                                # irrationals not closed under *

# Practice
# (a)
print(Rational(-18,6) == -3 and classify(Rational(-18,6)) == {'integer','rational'})
print(classify(sqrt(7)) == {'irrational'})
print(nsimplify('0.454545454545454545', rational=True, tolerance=1e-12) == Rational(5,11))
print(classify(Rational(5,11)) == {'rational'})
print(classify(sqrt(81)) == {'natural','whole','integer','rational'})
# (b)
print(Rational('0.125') == Rational(1,8))
print(sqrt(Rational(49,100)) == Rational(7,10) and Rational('0.7')**2 == Rational('0.49'))
print(sqrt(Rational(1,4)) == Rational(1,2) and Rational(-12,4) == -3)   # key idea / watch-out: sqrt(0.25) = 0.5, -12/4 = -3
print((sqrt(3)/2).is_rational is False)
print(Rational(-5,9).is_rational)
# (c)
print([k for k in range(-3, 4) if -2.5 < k < 3] == [-2, -1, 0, 1, 2])
# (c, second half) conceptual: set-builder {x | x <= 10} — checked against Blakely-ACA §1.5 Example 4
# (d)
vals = {'sqrt15': math.sqrt(15), '3.9': 3.9, '23/6': 23/6, '3.(8)': 35/9}
print(sorted(vals, key=vals.get) == ['23/6', 'sqrt15', '3.(8)', '3.9'])
print(round(math.sqrt(15), 4) == 3.8730 and round(23/6, 4) == 3.8333 and round(35/9, 4) == 3.8889)
print(round(3.8889**2, 2) == 15.12 and 3.8889**2 > 15)
# (e)
Sm = {-1, 1}
print(all(a*b in Sm for a in Sm for b in Sm))
print(not all(a+b in Sm for a in Sm for b in Sm) and 1 + 1 == 2)
# (f)
print(F(1, 2) == F(1,2) and F(1,2).denominator != 1 and F(3, 4).denominator != 1)
# (g)
print(sqrt(2)*sqrt(8) == 4 and 4**2 == 2*8)
# Common mistakes: 0.\overline{27} = 3/11
print(nsimplify('0.272727272727272727', rational=True, tolerance=1e-12) == Rational(3,11))
print(sqrt(49) == 7 and Rational(10,2) == 5 and sqrt(25) == 5 and sqrt(Rational(1,4)) == Rational(1,2))
