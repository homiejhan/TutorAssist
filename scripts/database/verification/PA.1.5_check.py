"""PA.1.5 Order of Operations — recompute every example and answer-key value from the problem.
Python's precedence (** then * / then + -, ties left to right) is the textbook order, and
Fraction keeps every division exact."""
from fractions import Fraction as F
import itertools

# ---- Key idea
print(2 * 5 + 3 * 4 == 22 and (2 * 5 + 3) * 4 == 52)
print(F(8 + 10, 7 - 4) == 6)
# gold box
print(F(20, 4) * 5 == 25 and 12 - 5 + 3 == 10)

# ---- Example A
print(7 + 3 * 2**3 - F(10, 5) == 29 and 2**3 == 8 and 3 * 8 == 24)
# ---- Example B
print(5 * (14 - 2**2) + (3 + 1)**2 == 66 and 14 - 2**2 == 10 and (3 + 1)**2 == 16)
# ---- Example C
print(3 * (40 - 2 * (7 - 3)**2) == 24 and 2 * 4**2 == 32 and (2 * 4)**2 == 64)
# ---- Example D
print(F(6**2 - 4 * 3, 2 * 5 + 2) + 9 == 11 and 6**2 - 4 * 3 == 24 and 2 * 5 + 2 == 12)

# ---- Common mistakes
print(2 * 3**2 == 18 and (2 * 3)**2 == 36 and F(8 + 10, 7 - 4) == 6 and 8 + F(10, 7) - 4 != 6)

# ---- Practice
print(18 - F(12, 3) * 2 == 10)                                   # (a)
print(4 + 6 * 5 - 3**2 == 25)                                    # (b)
print((4 + 6) * 5 - 3**2 == 41)                                  # (c)
print(2**4 - F((9 - 5)**2, 8) == 14)                             # (d)
print(50 - 3 * (2 + (6 - 4)**3) == 20)                           # (e)
print(F(3 * 8 + 6, 5**2 - 15) == 3)                              # (f)
# (g) every way to place one pair of parentheses in 3 + 5 * 2 - 1; only (3 + 5) gives 15
toks = ["3", "+", "5", "*", "2", "-", "1"]
vals = {}
for i, j in itertools.combinations(range(0, 7, 2), 2):
    expr = " ".join(toks[:i] + ["("] + toks[i:j + 1] + [")"] + toks[j + 1:])
    vals[expr] = eval(expr)
print(3 + 5 * 2 - 1 == 12 and [e for e, v in vals.items() if v == 15] == ["( 3 + 5 ) * 2 - 1"])
print(sorted(set(vals.values())) == [8, 12, 15])
print(100 - (2 * 12 + 3 * 8) == 52 and 2 * 12 + 3 * 8 == 48)     # (h)
