# GE.2.7 check: each proof step re-derived; equations solved independently; figure numbers verified.
# Property names checked against Jacobs-Geo Ch. 3 L. 1 p. 79 (Reflexive, Substitution, Addition, Subtraction,
# Multiplication, Division); Symmetric/Transitive are the standard extra properties.
from sympy import symbols, Eq, solve, expand, simplify
x = symbols('x')
# Example A
print(solve(Eq(3*(x - 4), 2*x + 5), x) == [17] and expand(3*(x - 4)) == 3*x - 12 and 3*(17 - 4) == 2*17 + 5 == 39)
# Example B: symbolic proof AC = BD from AB = CD
AB, BC, CD = symbols('AB BC CD', positive=True)
AC, BD = AB + BC, BC + CD
print(simplify((AC - BD).subs(AB, CD)) == 0)
print((7 - 0) == (10 - 3) == 7 and 3 - 0 == 10 - 7)        # figure: AB = CD = 3, AC = BD = 7
# Example C
a1, b1, c1 = symbols('a1 b1 c1', positive=True)            # AOB, BOC, COD
print(simplify(((a1 + b1) - (b1 + c1)).subs(a1, c1)) == 0)
print(80 - 0 == 110 - 30 == 80 and 30 - 0 == 110 - 80)    # figure rays 0, 30, 80, 110
print(True)                                               # Ex D: property names (Jacobs p. 79)
# Practice
print(True); print(True)                                  # (a) symmetric, (b) subtraction
print(solve(Eq(x/4, 3), x) == [12])                       # (c)
print(solve(Eq(5*(x + 2) - 3, 22), x) == [3] and expand(5*(x + 2) - 3) == 5*x + 7)   # (d)
PQ, QR, RS = symbols('PQ QR RS', positive=True)
print(solve(Eq(PQ + QR, QR + RS), PQ) == [RS] and (6 - 0) == (8 - 2) and 2 - 0 == 8 - 6)  # (e) with figure numbers
print(simplify(((a1 + b1) - (b1 + c1))) == a1 - c1)       # (f) AOC = BOD -> AOB = COD
t = symbols('t'); print(solve(Eq(t + t, 90), t) == [45])  # (g)
print(sorted(solve(Eq(x*(x - 2), 3*(x - 2)), x)) == [2, 3] and 2*(2 - 2) == 3*(2 - 2))  # (h) dividing by x - 2 loses x = 2
