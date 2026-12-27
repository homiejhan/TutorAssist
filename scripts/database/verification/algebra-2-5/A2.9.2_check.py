"""A2.9.2 Series and sigma notation — recompute every sum by brute force from its sigma form."""
from fractions import Fraction as Fr
res = []
S = lambda f, lo, hi: sum(f(k) for k in range(lo, hi + 1))

# Example A
res.append(("ExA", S(lambda k: 2*k**2 - 1, 1, 5) == 105 and S(lambda j: Fr(1, j), 2, 4) == Fr(13, 12) and S(lambda i: 5, 1, 6) == 30))
res.append(("ExA props", 2*S(lambda k: k**2, 1, 5) - 5 == 105 and S(lambda k: k**2, 1, 5) == 55))
# Example B
res.append(("ExB", S(lambda k: (-1)**k * 3**k, 0, 4) == 61 and S(lambda k: 2*k + 1, 3, 7) == 55))
# Example C: sigma forms reproduce the listed series
res.append(("ExC1", [3*k + 1 for k in range(1, 11)] == [4, 7, 10, 13, 16, 19, 22, 25, 28, 31] and [3*k + 4 for k in range(0, 10)] == [3*k + 1 for k in range(1, 11)]))
res.append(("ExC2", [Fr(1, 2**k) for k in range(1, 8)][-1] == Fr(1, 128) and [Fr(1, 2**k) for k in range(1, 4)] == [Fr(1, 2), Fr(1, 4), Fr(1, 8)]))
res.append(("ExC3", [(-1)**(k + 1) * 2*k for k in range(1, 11)] == [2, -4, 6, -8, 10, -12, 14, -16, 18, -20]))
# Example D
parts = [S(lambda k: 2*k - 1, 1, n) for n in range(1, 7)]
res.append(("ExD", parts == [1, 4, 9, 16, 25, 36] and all(parts[n - 1] == n**2 for n in range(1, 7)) and 2*15 - 5 == 25))
# (a)-(d)
res.append(("(a)", S(lambda k: 3*k - 1, 1, 6) == 57))
res.append(("(b)", S(lambda i: i**2, 2, 5) == 54))
res.append(("(c)", S(lambda k: (-2)**k, 0, 3) == -5))
res.append(("(d)", S(lambda j: Fr(j, j + 1), 1, 4) == Fr(163, 60)))
# (e)
res.append(("(e)", [5*k for k in range(1, 13)] == list(range(5, 61, 5)) and [k**3 for k in range(1, 11)][-1] == 1000))
# (f)
res.append(("(f)", [(-1)**(k + 1) * 3 * 2**(k - 1) for k in range(1, 6)] == [3, -6, 12, -24, 48] and S(lambda k: Fr(1, k), 3, 20) == S(lambda k: Fr(1, k + 2), 1, 18)))
# (g)
parts = [S(lambda k: 2*k, 1, n) for n in range(1, 7)]
res.append(("(g)", parts == [2, 6, 12, 20, 30, 42] and all(parts[n - 1] == n*(n + 1) for n in range(1, 7))))
# (h)
rows = [12 + 2*(k - 1) for k in range(1, 9)]
res.append(("(h)", rows == [2*k + 10 for k in range(1, 9)] and sum(rows) == 152 and 2*36 + 80 == 152))

for name, ok in res:
    print(f"{ok}  {name}")
print("ALL TRUE" if all(ok for _, ok in res) else "SOME FALSE")
