# GE.10.3 verification: build each triangle from its angles + given side with the Law of Sines
# (independent of the 1:1:sqrt2 / 1:sqrt3:2 ratios), compare with the lesson's exact answers.
import math
from sympy import sqrt, simplify
r3, r2 = math.sqrt(3), math.sqrt(2)
def sides(angles_deg, known_idx, known_len):
    """angles of a triangle; side i is opposite angle i (law of sines)."""
    k = known_len / math.sin(math.radians(angles_deg[known_idx]))
    return [k * math.sin(math.radians(a)) for a in angles_deg]
ok = lambda a, b: abs(a - b) < 1e-9
# Section 1 figure: B(-2,0) C(0,0) A(0,3.4641): angle A = 30, AB = 4 = 2*BC
print(abs(math.dist((-2, 0), (0, 3.4641)) - 4) < 1e-4, abs(math.degrees(math.atan2(2, 3.4641)) - 30) < 1e-3)
# Example A
print(ok(sides([45, 45, 90], 0, 7)[2], 7*r2))
print(ok(sides([45, 45, 90], 2, 10)[0], 5*r2), simplify(10/sqrt(2) - 5*sqrt(2)) == 0)
# Example B: hyp 14
s = sides([30, 60, 90], 2, 14); print(ok(s[0], 7), ok(s[1], 7*r3))
# Example B figure: right triangle legs 12.1244, 7 has a 30 deg angle at A
print(abs(math.degrees(math.atan2(7, 12.1244)) - 30) < 1e-3)
# Example C: longer leg 9
s = sides([30, 60, 90], 1, 9); print(ok(s[0], 3*r3), ok(s[2], 6*r3), simplify(9/sqrt(3) - 3*sqrt(3)) == 0)
# Example D: equilateral side 12: height by Pythagoras, area by Heron
h = math.sqrt(12**2 - 6**2); print(ok(h, 6*r3), round(h, 1) == 10.4)
sp = 18; area = math.sqrt(sp*(sp - 12)**3); print(ok(area, 36*r3), round(area, 1) == 62.4)
# Practice
print(ok(sides([45, 45, 90], 0, 11)[2], 11*r2))                        # (a)
print(ok(sides([45, 45, 90], 2, 8)[0], 4*r2))                          # (b)
s = sides([30, 60, 90], 0, 5); print(ok(s[1], 5*r3), ok(s[2], 10))      # (c)
s = sides([30, 60, 90], 2, 9); print(ok(s[0], 4.5), ok(s[1], 9*r3/2))   # (d)
s = sides([30, 60, 90], 1, 12); print(ok(s[0], 4*r3), ok(s[2], 8*r3))   # (e)
side = 18 / r2; print(ok(side, 9*r2), ok(4*side, 36*r2), round(4*side, 1) == 50.9)  # (f)
sg = 15 / math.sin(math.radians(60)); spg = 1.5*sg; ar = math.sqrt(spg*(spg - sg)**3)
print(ok(sg, 10*r3), ok(ar, 75*r3))                                     # (g)
print(ok(20*math.cos(math.radians(60)), 10), round(20*math.sin(math.radians(60)), 1) == 17.3)  # (h)
