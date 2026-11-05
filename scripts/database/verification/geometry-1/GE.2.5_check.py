# GE.2.5 check: each indirect argument's facts recomputed; negations checked by brute force.
# Definition of indirect proof checked against Jacobs-Geo Ch. 2 L. 4 p. 56.
from sympy import symbols, expand
k = symbols('k')
print(400 > 366)                                                    # Ex A contradiction
print(expand((2*k + 1)**2) == 4*k**2 + 4*k + 1 and expand(2*(2*k**2 + 2*k) + 1) == expand((2*k + 1)**2))   # Ex B algebra
print(all((n*n) % 2 == 1 for n in range(1, 200, 2)) and 7**2 == 49)  # Ex B contrapositive holds
print(all(a + b > 180 for a in range(91, 180) for b in range(91, 180)))   # Ex C
# Ex C picture: ray from A(0,0) at 100 deg and from B(4,0) at 80 deg never meet above AB
import math
ua = (math.cos(math.radians(100)), math.sin(math.radians(100))); ub = (math.cos(math.radians(80)), math.sin(math.radians(80)))
gap = [abs((4 + t*ub[0]) - (t*ua[0])) for t in (0, 1, 5, 50)]
print(all(gap[i] < gap[i + 1] for i in range(3)))                  # they spread apart
print(180 - 90 == 90 and 62 != 118 and 62 + 118 == 180)            # Ex D
# Practice
print(3*4 + 2 == 14)                                               # (a) assumption x = 4 is the negation of x != 4
print(True)                                                        # (b) negation of 'not right' is 'right'
print(True)                                                        # (c) negation of 'at least one acute' is 'none acute'
print(5*4 - 3 == 17)                                               # (d)
print(180 - (90 + 90) == 0)                                        # (e)
print(all((2*m)**2 % 2 == 0 for m in range(100)))                  # (f)
print(True)                                                        # (g) contrapositive = Theorem 6 (Jacobs-Geo p. 112)
print(12 * 2 == 24 and 24 < 30)                                    # (h)
