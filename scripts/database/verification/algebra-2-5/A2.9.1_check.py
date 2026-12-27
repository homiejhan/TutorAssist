"""A2.9.1 Sequences — regenerate every term list from the formulas and check pattern-matching answers."""
from fractions import Fraction as Fr
import sympy as sp
res = []

def explicit(f, n): return [f(k) for k in range(1, n + 1)]

def recursive(start, step, n):
    a = list(start)
    while len(a) < n:
        a.append(step(a))
    return a

# Example A
res.append(("ExA a", explicit(lambda n: 3*n - 2, 5) == [1, 4, 7, 10, 13] and 3*50 - 2 == 148))
res.append(("ExA b", explicit(lambda n: Fr(n, 2*n + 1), 5) == [Fr(1, 3), Fr(2, 5), Fr(3, 7), Fr(4, 9), Fr(5, 11)] and Fr(100, 201) == Fr(100, 201)))
res.append(("ExA c", explicit(lambda n: (-1)**(n + 1) * 2**n, 5) == [2, -4, 8, -16, 32] and (-1)**11 * 2**10 == -1024))
# Example B
B = recursive([3], lambda a: 2*a[-1] - 1, 10)
res.append(("ExB", B[:5] == [3, 5, 9, 17, 33] and B == explicit(lambda n: 2**n + 1, 10) and B[9] == 1025))
# Example C
res.append(("ExC", explicit(lambda n: n**2 + 1, 5) == [2, 5, 10, 17, 26] and explicit(lambda n: (-1)**(n + 1) * 3**n, 4) == [3, -9, 27, -81] and explicit(lambda n: Fr(2*n - 1, 2**n), 4) == [Fr(1, 2), Fr(3, 4), Fr(5, 8), Fr(7, 16)]))
# Example D
n = sp.symbols('n')
res.append(("ExD", explicit(lambda n: 20 - 3*n, 6) == [17, 14, 11, 8, 5, 2] and sp.solve(sp.Eq(20 - 3*n, -25), n) == [15]))
# (a)
res.append(("(a)", explicit(lambda n: n**2 - 2*n, 5) == [-1, 0, 3, 8, 15] and 20**2 - 40 == 360))
# (b)
res.append(("(b)", explicit(lambda n: (-1)**n * Fr(3, n + 1), 5) == [Fr(-3, 2), 1, Fr(-3, 4), Fr(3, 5), Fr(-1, 2)]))
# (c)
res.append(("(c)", recursive([1], lambda a: 3*a[-1] + 2, 5) == [1, 5, 17, 53, 161]))
# (d)
res.append(("(d)", recursive([2, 1], lambda a: a[-1] + a[-2], 6) == [2, 1, 3, 4, 7, 11]))
# (e)
res.append(("(e)", explicit(lambda n: 3*n + 2, 4) == [5, 8, 11, 14] and explicit(lambda n: (n + 1)**2, 4) == [4, 9, 16, 25] and explicit(lambda n: Fr(n + 1, 2*n + 1), 4) == [Fr(2, 3), Fr(3, 5), Fr(4, 7), Fr(5, 9)]))
# (f)
res.append(("(f)", explicit(lambda n: (-1)**(n + 1) * n**3, 4) == [1, -8, 27, -64] and explicit(lambda n: 10**n, 4) == [10, 100, 1000, 10000]))
# (g)
res.append(("(g)", recursive([7], lambda a: a[-1] + 3, 4) == [7, 10, 13, 16] and recursive([1], lambda a: 2*a[-1] + 1, 5) == [1, 3, 7, 15, 31] and explicit(lambda n: 2**n - 1, 5) == [1, 3, 7, 15, 31]))
# (h)
T = explicit(lambda n: n*(n + 1)//2, 13)
res.append(("(h)", T[:5] == [1, 3, 6, 10, 15] and all(T[k] == T[k - 1] + (k + 1) for k in range(1, 13)) and T[11] == 78 and sp.solve(sp.Eq(n*(n + 1)/2, 78), n) == [-13, 12]))

for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
