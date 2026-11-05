# GE.2.4 check: argument forms tested by truth table; numeric items recomputed.
# Syllogism wording checked against Jacobs-Geo Ch. 2 L. 3 p. 51; Detachment is not named in Jacobs (standard form).
from itertools import product
imp = lambda p, q: (not p) or q
def valid(premises, concl, n):
    return all(concl(*v) for v in product([False, True], repeat=n) if all(p(*v) for p in premises))
detach = valid([lambda a, b: imp(a, b), lambda a, b: a], lambda a, b: b, 2)
syll = valid([lambda a, b, c: imp(a, b), lambda a, b, c: imp(b, c)], lambda a, b, c: imp(a, c), 3)
affirm = valid([lambda a, b: imp(a, b), lambda a, b: b], lambda a, b: a, 2)
deny = valid([lambda a, b: imp(a, b), lambda a, b: not a], lambda a, b: not b, 2)
print(detach and syll and not affirm and not deny)          # key idea patterns
print(detach)                                               # Ex A first case valid
print(not affirm)                                           # Ex A second case invalid
print(180 - 40 == 140 and 90 < 140 < 180)                   # Ex B check
# Ex C ordering: premises as (hyp, concl)
P = {1: ('bus', 'school'), 2: ('alarm', 'wake'), 3: ('school', 'quiz'), 4: ('wake', 'bus')}
order = [2, 4, 1, 3]
print(all(P[order[i]][1] == P[order[i + 1]][0] for i in range(3)) and P[2][0] == 'alarm' and P[3][1] == 'quiz')
print(14 / 2 == 7 and 7 + 7 == 14)                          # Ex D
# Practice
print(detach)                                               # (a)
print(not affirm and 70 + 110 == 180)                       # (b)
print(not deny and 35 % 5 == 0)                             # (c)
print(all(imp(x > 5, x > 3) and imp(x > 3, x*x > 9) and imp(x > 5, x*x > 9) for x in range(-50, 50)) and 6*6 > 9)  # (d)
E = {1: ('closed', 'detour'), 2: ('snow', 'closed'), 3: ('detour', 'late')}
o = [2, 1, 3]
print(all(E[o[i]][1] == E[o[i + 1]][0] for i in range(2)))  # (e)
print(syll and detach)                                      # (f)
AB = 9; BC = 2 * AB; print(BC == 18 and AB + BC == 27)       # (g)
print(detach)   # (h) valid form; premise false (penguins cannot fly)
