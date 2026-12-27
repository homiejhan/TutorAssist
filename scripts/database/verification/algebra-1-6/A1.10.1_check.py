"""A1.10.1 Simplifying Radical Expressions — recompute every example and answer-key result."""
from sympy import sqrt, Rational, symbols, simplify, Integer, factorint, N

x, y, a, b = symbols('x y a b', positive=True)

def same(lhs, rhs):
    return simplify(lhs - rhs) == 0

def simple_form(n):
    """largest square factor of n and leftover, from prime factorization"""
    sq, left = 1, 1
    for p, e in factorint(n).items():
        sq *= p ** (e // 2)
        left *= p ** (e % 2)
    return sq, left

# Example A: sqrt(288) = 12 sqrt 2
print(same(sqrt(288), 12*sqrt(2)), simple_form(288) == (12, 2))
# Example B: sqrt(18 x^5 y^2) = 3 x^2 y sqrt(2x)
print(same(sqrt(18*x**5*y**2), 3*x**2*y*sqrt(2*x)))
# Example C: sqrt(7/25) = sqrt7/5 ; sqrt(3/8) = sqrt6/4 ≈ 0.612
print(same(sqrt(Rational(7, 25)), sqrt(7)/5))
print(same(sqrt(Rational(3, 8)), sqrt(6)/4), round(float(N(sqrt(6)/4)), 3) == 0.612)
print(round(float(N(sqrt(6))), 3) == 2.449)
# Example D: sqrt(128) = 8 sqrt 2 ≈ 11.31
print(same(sqrt(128), 8*sqrt(2)), round(float(N(sqrt(128))), 2) == 11.31)
# gold box / mistakes: sqrt(16+9)=5 vs 7; sqrt(72)=6sqrt2 ; 2 sqrt 18 = 6 sqrt 2
print(sqrt(16 + 9) == 5 and sqrt(16) + sqrt(9) == 7)
print(same(2*sqrt(18), 6*sqrt(2)), sqrt(4**2 + 9) == 5)

# Practice
print(same(sqrt(112), 4*sqrt(7)), simple_form(112) == (4, 7))  # (a)
print(same(sqrt(180), 6*sqrt(5)))                         # (b)
print(same(sqrt(x**9), x**4*sqrt(x)))                     # (c)
print(same(sqrt(50*a**3*b**6), 5*a*b**3*sqrt(2*a)))       # (d)
print(same(sqrt(Rational(7, 16)), sqrt(7)/4))             # (e)
print(same(sqrt(Rational(5, 8)), sqrt(10)/4))             # (f)
print(simple_form(15) == (1, 15), same(2*sqrt(12), 4*sqrt(3)), same(sqrt(Rational(5, 9)), sqrt(5)/3))  # (g)
t = sqrt(Rational(40, 16))
print(same(t, sqrt(10)/2), round(float(N(t)), 2) == 1.58, round(float(N(sqrt(10))), 3) == 3.162)  # (h)
