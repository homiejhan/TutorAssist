"""Independent check for lesson A2.3.4 — sympy recomputes every result from the statement."""
from sympy import I, sqrt, simplify, expand, solve, symbols, Rational, re, im, conjugate, Eq
x, y = symbols('x y', real=True)
def eq(a, b): return simplify(expand(a - b)) == 0
z1 = 3 - 5*I; z2 = -2 + 7*I
print("A sum", eq(z1 + z2, 1 + 2*I), "diff", eq(z1 - z2, 5 - 12*I), "prod", eq(z1*z2, 29 + 31*I), "check 2z1", eq((1+2*I)+(5-12*I), 2*z1))
print("B square", eq((4 - 3*I)**2, 7 - 24*I), "conj prod", eq((6+5*I)*(6-5*I), 61), "7/(2i)", eq(Rational(7)/(2*I), -Rational(7,2)*I))
print("B checks", eq(2*I*(-Rational(7,2)*I), 7), eq((7-24*I)/(4-3*I), 4-3*I), eq((7-24*I)*(4+3*I), 100-75*I))
print("C (2+5i)/(3+i)", eq((2+5*I)/(3+I), Rational(11,10) + Rational(13,10)*I), "(29+31i)/(3-5i)", eq((29+31*I)/(3-5*I), -2+7*I))
print("C check", eq((3+I)*(Rational(11,10)+Rational(13,10)*I), 2+5*I))
lhs = expand((x + 2*I)*(3 - I))
sol = solve([Eq(re(lhs), 17), Eq(im(lhs), y)], [x, y])
print("D x=5,y=1", sol == {x: 5, y: 1}, "check", eq((5+2*I)*(3-I), 17+I))
# gold box & mistakes
print("gold", eq((3+sqrt(-16))*(3-sqrt(-16)), 25), "mistake", eq((2+3*I)*(4-I), 11+10*I), eq(sqrt(-16)*sqrt(-16), -16))
# practice
print("(a)", eq((5-2*I)+(-3+6*I), 2+4*I))
print("(b)", eq((6+2*I)-(9-5*I), -3+7*I))
print("(c)", eq(3*I*(2-5*I), 15+6*I))
print("(d)", eq((3+2*I)*(5-I), 17+7*I), eq((17+7*I)/(5-I), 3+2*I), eq((85+17*I+35*I+7*I**2)/26, 3+2*I))
print("(e)", eq((5-2*I)**2, 21-20*I))
print("(f)", eq((2+sqrt(-25))*(2-sqrt(-25)), 29), sqrt(-25) == 5*I)
print("(g)", eq((1+3*I)/(2-I), -Rational(1,5)+Rational(7,5)*I), eq((2-I)*(-Rational(1,5)+Rational(7,5)*I), 1+3*I))
solh = solve([Eq(x - 3, 4), Eq(2*y, y + 5)], [x, y]); print("(h)", solh == {x: 7, y: 5})
