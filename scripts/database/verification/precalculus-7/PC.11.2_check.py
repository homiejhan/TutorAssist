# Independent check: brute-force sums with Python integers/Fractions; polynomial models by sympy
# interpolation on the given terms (and the stated degree from the difference table).
from fractions import Fraction as Fr
from sympy import symbols, interpolate, expand, factor, simplify, Rational, summation
n, k = symbols('n k', integer=True, positive=True)
def diffs(seq):
    rows = [list(seq)]
    while len(rows[-1]) > 1 and len(set(rows[-1])) > 1:
        r = rows[-1]; rows.append([r[i+1] - r[i] for i in range(len(r) - 1)])
    return rows
def degree_by_table(seq):
    rows = diffs(seq); last = rows[-1]
    return len(rows) - 1 if len(last) > 1 and len(set(last)) == 1 else None
out = []
out.append(("A", sum(3*j*j - 2*j + 5 for j in range(1, 21)) == 8290 and sum(3*j*j - 2*j + 5 for j in range(1, 3)) == 19))
out.append(("B", simplify(summation(6*k**2 - 2*k, (k, 1, n)) - 2*n**2*(n+1)) == 0 and sum(j**3 for j in range(11, 31)) == 213200 and sum(j**3 for j in range(1, 31)) == 216225 and sum(j**3 for j in range(1, 11)) == 3025))
seq = [4, 9, 18, 31, 48]
out.append(("C", degree_by_table(seq) == 2 and diffs(seq)[2] == [4, 4, 4] and expand(interpolate(list(zip(range(1, 6), seq)), n) - (2*n**2 - n + 3)) == 0))
S = [sum(j*j for j in range(1, m + 1)) for m in range(1, 6)]
model = interpolate(list(zip(range(1, 6), S)), n)
rest = [Fr(S[m-1]) - Fr(m**3, 3) for m in range(1, 5)]
out.append(("D", S == [1, 5, 14, 30, 55] and degree_by_table(S) == 3 and diffs(S)[3] == [2, 2] and expand(model - n*(n+1)*(2*n+1)/6) == 0 and rest == [Fr(2,3), Fr(7,3), Fr(5), Fr(26,3)]))
out.append(("a", sum(range(1, 41)) == 820 and sum(j*j for j in range(1, 13)) == 650 and sum(j**3 for j in range(1, 11)) == 3025))
out.append(("b", sum(2*j*j + 3*j - 1 for j in range(1, 16)) == 2825))
out.append(("c", sum(j*j for j in range(21, 51)) == 40055))
out.append(("d", simplify(summation(3*k**2 + k, (k, 1, n)) - n*(n+1)**2) == 0 and sum(3*j*j + j for j in range(1, 3)) == 18))
seq = [3, 10, 21, 36, 55]
out.append(("e", degree_by_table(seq) == 2 and expand(interpolate(list(zip(range(1, 6), seq)), n) - (2*n**2 + n)) == 0))
seq = [1, 10, 33, 76, 145]
out.append(("f", degree_by_table(seq) == 3 and expand(interpolate(list(zip(range(1, 6), seq)), n) - (n**3 + n**2 - n)) == 0 and [seq[m-1] - m**3 for m in range(1, 6)] == [0, 2, 6, 12, 20]))
s1, s2, s3 = [5, 8, 11, 14, 17], [2**m for m in range(1, 9)], [0, 6, 24, 60, 120]
out.append(("g", degree_by_table(s1) == 1 and degree_by_table(s2) is None and degree_by_table(s3) == 3 and all(m**3 - m == s3[m-1] for m in range(1, 6))))
tot = lambda m: sum(j*j for j in range(1, m + 1))
layers = max(m for m in range(1, 50) if tot(m) <= 2000)
out.append(("h", tot(12) == 650 and layers == 17 and tot(17) == 1785 and tot(18) == 2109 and 2000 - tot(17) == 215))
for k_, v in out: print(k_, v)
