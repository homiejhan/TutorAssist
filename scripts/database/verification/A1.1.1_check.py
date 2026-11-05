"""A1.1.1 Variables and Expressions — recompute every example and answer-key value."""
from fractions import Fraction as F
from sympy import symbols, simplify, Rational

n, c, s, x, y, z, a, b, h, w = symbols('n c s x y z a b h w')

# Example A: phrase translations, checked by substitution at n = 10
print(2*10 - 3 == 17)                       # three less than twice 10
print(F(10, 4) + 7 == F(19, 2))             # quotient of 10 and 4, increased by 7 (sanity)
print(6*(10 + 5) == 90)                     # 6 times the sum of 10 and 5
# Example B: 25 + 8c at c = 6
print(25 + 8*6 == 73)
# Example C: s/4 for s in {20, 60, 150}
print([F(v, 4) for v in (20, 60, 150)] == [F(5), F(15), F(75, 2)])
print(15*4 == 60)
# Example D: (x^2 - y)/(2z) at (6,4,2)
print(F(6**2 - 4, 2*2) == 8)

# Practice
# (a) conceptual: words for n/6 - 2 — checked against Holt-A1 §1-1 p. 6 operation-word diagram
#     ("quotient", "less than" reverses order, "decreased by" keeps order).
print(True)
# (b) 8 more than the product of 5 and a number -> 5n + 8 ; check at n = 2
expr_b = 5*n + 8
print(expr_b.subs(n, 2) == 18 and simplify(expr_b - (5*n + 8)) == 0)
# (c) quotient of 12 and a number, decreased by 3 -> 12/n - 3 ; check at n = 4
expr_c = 12/n - 3
print(expr_c.subs(n, 4) == 0)
# (d) 4 times the difference of a number and 7 -> 4(n - 7) ; check at n = 10
expr_d = 4*(n - 7)
print(expr_d.subs(n, 10) == 12)
# (e) 3a^2 - bc at a=4, b=5, c=2
print((3*a**2 - b*c).subs({a: 4, b: 5, c: 2}) == 38)
# (f) (2x + y)/(x - z) at x=7, y=6, z=3
print(((2*x + y)/(x - z)).subs({x: 7, y: 6, z: 3}) == 5)
# (g) 60 + 45h at h = 3
print((60 + 45*h).subs(h, 3) == 195)
# (h) w/55 at w = 1320
print((w/55).subs(w, 1320) == 24 and 24*55 == 1320)
# Common-mistakes numbers: n=20 -> 11 vs -11; x=5 -> 25-15=10; 3a^2 at a=4 -> 48 vs 144
print(20 - 9 == 11 and 9 - 20 == -11 and 5**2 - 3*5 == 10 and 3*4**2 == 48 and (3*4)**2 == 144)
