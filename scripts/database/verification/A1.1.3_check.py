"""A1.1.3 Properties of Real Numbers — recompute every numeric claim from the statements."""
from fractions import Fraction as F
from sympy import symbols, expand, simplify, Rational

x, y, a, b = symbols('x y a b')

# Gold box
print(8 - 3 != 3 - 8)
print((24/6)/2 != 24/(6/2))
print(2*(3*4) == 24 and (2*3)*(2*4) == 48)
# Example A checks
print(7 + (3 + 1) == (7 + 3) + 1 == 11)
print(F(5)*F(1,5) == 1)
print(2*(8 - 5) == 6 and 2*8 - 10 == 6)
print(simplify(expand(2*(y-5)) - (2*y - 10)) == 0)
# Example B: 3(x+4)+5x = 8x+12 ; x=2 -> 28
print(simplify(expand(3*(x+4) + 5*x) - (8*x + 12)) == 0)
print((3*(x+4)+5*x).subs(x, 2) == 28 and (8*x+12).subs(x, 2) == 28)
# Example C
print(4*(7*25) == 700 and 7*25 == 175 and 4*175 == 700)
print(19*6 == 114 and (20-1)*6 == 120 - 6 == 114)
print(F('5.7') + F('2.9') + F('4.3') == F('12.9') and F('5.7') + F('4.3') == 10 and F('5.7') + F('2.9') == F('8.6'))
# Example D
print((10-4)-3 == 3 and 10-(4-3) == 9)
print(10/2 == 5 and 2/10 == 0.2)
# Common mistakes
print(expand(3*(x+4)) == 3*x + 12)

# Practice
# (a), (b) conceptual: property names — checked against Foerster-AT §1-2 Field Axioms table (pp. 3–4):
#     grouping change = Associative; a·1 = a = multiplicative identity; product 1 = multiplicative inverse;
#     order swap = Commutative; a(b+c)=ab+ac = Distributive; 0 + a = a = additive identity.
print((2+9)+1 == 2+(9+1))
print(F(-2,3) * F(-3,2) == 1)
# (c)
print(F(-5,8) + F(5,8) == 0 and F(-5,8) * F(-8,5) == 1)
print(F('0.4') == F(2,5) and F('0.4') + F('-0.4') == 0 and F('0.4') * F(5,2) == 1 and F(5,2) == F('2.5'))
# (d)
print(simplify(expand(2*(3*y+1) + 4*y) - (10*y + 2)) == 0)
print((2*(3*y+1)+4*y).subs(y, 1) == 12 and (10*y+2).subs(y, 1) == 12)
# (e)
print(F(8)*(F('12.5')*3) == 300 and F('12.5')*3 == F('37.5') and 8*F('37.5') == 300)
print(7*98 == 686 and 7*(100-2) == 700 - 14 == 686)
print(F('2.75') + F('6.4') + F('1.25') == F('10.4') and F('2.75') + F('1.25') == 4 and F('2.75') + F('6.4') == F('9.15'))
# (f)
print((16/4)/2 == 2 and 16/(4/2) == 8)
# (g)
print(5 - 2 == 3 and 2 - 5 == -3)
# (h) conceptual: 0·x = 0 ≠ 1 — checked against Foerster-AT §1-2 Exercise 4 / Inverses axiom ("except zero")
print(all(0*k == 0 for k in range(-5, 6)))
