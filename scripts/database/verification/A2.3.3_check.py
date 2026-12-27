"""Independent check for lesson A2.3.3 — sympy recomputes every result from the statement."""
from sympy import I, sqrt, simplify, expand, solve, symbols, Rational, S
x = symbols('x')
def eq(a, b): return simplify(expand(a - b)) == 0

# Example A
print("A sqrt(-49)=7i", eq(sqrt(-49), 7*I))
print("A sqrt(-12)=2i sqrt3", eq(sqrt(-12), 2*I*sqrt(3)))
print("A -sqrt(-200)=-10i sqrt2", eq(-sqrt(-200), -10*I*sqrt(2)))
print("A (4+sqrt(-36))/2 = 2+3i", eq((4 + sqrt(-36))/2, 2 + 3*I))
print("A checks", eq((7*I)**2, -49) and eq((2*I*sqrt(3))**2, -12))
# Example B
print("B i^27=-i", eq(I**27, -I), "i^50=-1", eq(I**50, -1), "i^101=i", eq(I**101, I), "(2i)^4=16", eq((2*I)**4, 16))
print("B check i^25=i", eq(I**25, I))
# Example C
print("C sqrt(-3)sqrt(-12)=-6", eq(sqrt(-3)*sqrt(-12), -6), "sqrt(-8)sqrt(2)=4i", eq(sqrt(-8)*sqrt(2), 4*I))
# Example D
print("D 3x^2+48=0", set(solve(3*x**2 + 48, x)) == {4*I, -4*I})
print("D (x-2)^2=-12", set(solve((x - 2)**2 + 12, x)) == {2 + 2*I*sqrt(3), 2 - 2*I*sqrt(3)})
print("D checks", eq(3*(4*I)**2 + 48, 0) and eq((2 + 2*I*sqrt(3) - 2)**2, -12))
# Gold box / mistakes
print("gold sqrt(-4)sqrt(-9)=-6", eq(sqrt(-4)*sqrt(-9), -6), "sqrt(-5)^2=-5", eq(sqrt(-5)*sqrt(-5), -5), "i^6=-1", eq(I**6, -1))
# Practice
print("(a)", eq(sqrt(-64), 8*I))
print("(b)", eq(sqrt(-45), 3*I*sqrt(5)))
print("(c)", eq(-2*sqrt(-98), -14*I*sqrt(2)))
print("(d)", eq(I**35, -I))
print("(e)", eq(I**122 + I**8, 0))
print("(f)", eq(sqrt(-6)*sqrt(-24), -12))
print("(g)", set(solve(2*x**2 + 72, x)) == {6*I, -6*I}, eq(2*(6*I)**2 + 72, 0))
print("(h)", set(solve((x + 5)**2 + 20, x)) == {-5 + 2*I*sqrt(5), -5 - 2*I*sqrt(5)}, eq((2*I*sqrt(5))**2, -20))
