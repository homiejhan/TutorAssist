#!/usr/bin/env python3
"""A1.4.6 — recompute every example result and answer-key answer from the sequences themselves."""
from fractions import Fraction as Fr
import sympy as sp

n = sp.symbols("n", integer=True, positive=True)


def diffs(seq):
    return [b - a for a, b in zip(seq, seq[1:])]


def arithmetic(seq):
    d = diffs(seq)
    return (len(set(d)) == 1 and d[0] != 0), (d[0] if d else None)


def nth(a1, d, k):
    return a1 + (k - 1) * d


checks = []
# Example A
ok, d = arithmetic([7, 3, -1, -5])
checks.append(("ExA(i) arithmetic d=-4", ok and d == -4))
checks.append(("ExA(i) next -9,-13,-17", [nth(7, -4, k) for k in (5, 6, 7)] == [-9, -13, -17]))
ok2, _ = arithmetic([2, 6, 18, 54])
checks.append(("ExA(ii) not arithmetic; diffs 4,12,36", not ok2 and diffs([2, 6, 18, 54]) == [4, 12, 36]))
# Example B: 4, 11, 18, 25 -> d=7; a_n = 7n - 3; a_30 = 207
ok, d = arithmetic([4, 11, 18, 25])
checks.append(("ExB d=7", ok and d == 7))
checks.append(("ExB explicit 7n-3", sp.expand(4 + (n - 1) * 7) == 7 * n - 3))
checks.append(("ExB a30=207", nth(4, 7, 30) == 207 and 7 * 30 - 3 == 207))
checks.append(("ExB rule reproduces a1,a4", 7 * 1 - 3 == 4 and 7 * 4 - 3 == 25))
# Example C: 26, +3, row 15 -> 68
checks.append(("ExC a15=68", nth(26, 3, 15) == 68 and 14 * 3 == 42))
# Example D: 3, 8, 13, 18 -> 98 is the 20th term
sol = sp.solve(sp.Eq(3 + (n - 1) * 5, 98), n)
checks.append(("ExD n=20", sol == [20] and nth(3, 5, 20) == 98))
# gold box: a_22 = a_1 + 21 d  (rule gives a_1 at n = 1)
checks.append(("gold n=1 gives a1", nth(sp.Symbol("a1"), sp.Symbol("d"), 1) == sp.Symbol("a1")))
# Watch out: 1, 4, 9, 16 diffs 3, 5, 7
checks.append(("watch 1,4,9,16 diffs", diffs([1, 4, 9, 16]) == [3, 5, 7]))
# Practice
ok, d = arithmetic([15, 9, 3, -3])
checks.append(("(a) d=-6, next -9,-15,-21", ok and d == -6 and [nth(15, -6, k) for k in (5, 6, 7)] == [-9, -15, -21]))
ok2, _ = arithmetic([2, 5, 10, 17])
checks.append(("(b) not arithmetic; diffs 3,5,7", not ok2 and diffs([2, 5, 10, 17]) == [3, 5, 7]))
seqc = [Fr(3, 2), Fr(9, 4), Fr(3), Fr(15, 4)]
ok, d = arithmetic(seqc)
checks.append(("(c) d=0.75, next 4.5,5.25,6", ok and d == Fr(3, 4) and [nth(Fr(3, 2), Fr(3, 4), k) for k in (5, 6, 7)] == [Fr(9, 2), Fr(21, 4), Fr(6)]))
ok, d = arithmetic([9, 14, 19, 24])
checks.append(("(d) d=5; explicit 5n+4; a4=24", ok and d == 5 and sp.expand(9 + (n - 1) * 5) == 5 * n + 4 and 5 * 4 + 4 == 24))
ok, d = arithmetic([6, 2, -2, -6])
checks.append(("(e) d=-4; a40=-150", ok and d == -4 and nth(6, -4, 40) == -150))
checks.append(("(f) a18=29", nth(3.5, 1.5, 18) == 29))
checks.append(("(g) a26=187", nth(12, 7, 26) == 187 and 25 * 7 == 175))
seq_h = [5, 13, 21, 29]
checks.append(("(h) d=8", all(b - a == 8 for a, b in zip(seq_h, seq_h[1:]))))
sol = sp.solve(sp.Eq(5 + (n - 1) * 8, 293), n)
checks.append(("(h) n=37", sol == [37] and nth(5, 8, 37) == 293 and 293 - 5 == 288 and 288 // 8 == 36))
# definitions (sequence, term, arithmetic sequence, common difference, a_n = a_{n-1} + d, a_n = a_1 + (n-1)d) checked
# against Holt-A1 §3-6 pp. 206–207; "recursive" wording against Holt-A1 Ch. 9 Extension p. 644

okall = True
for name, val in checks:
    print(val, name)
    okall = okall and bool(val)
print("ALL OK" if okall else "SOME FAILED")
