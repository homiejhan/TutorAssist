from fractions import Fraction as F
from math import comb, isclose
from itertools import permutations

# Key idea: both black
print(F(26,52)*F(25,51) == F(26*25, 52*51))
# Example A table
job_sport, job_no, nojob_sport, nojob_no = 18, 30, 42, 30
N = 120
print(job_sport+job_no == 48, nojob_sport+nojob_no == 72, job_sport+nojob_sport == 60, job_no+nojob_no == 60)
print(F(18,48) == F(3,8), F(18,60) == F(3,10), F(60,120) == F(1,2), F(3,8) != F(1,2))
print(F(48,120)*F(60,120) == F(1,5), F(18,120) == F(3,20))
# Example B: 5R 3B without replacement — brute force over ordered draws
bag = ['R']*5 + ['B']*3
draws = [(a,b) for i,a in enumerate(bag) for j,b in enumerate(bag) if i!=j]
n = len(draws)
print(n == 56, F(sum(1 for d in draws if d==('R','R')), n) == F(5,14),
      F(sum(1 for d in draws if d[0]!=d[1]), n) == F(15,28),
      F(sum(1 for d in draws if d==('B','B')), n) == F(6,56),
      F(comb(5,2), comb(8,2)) == F(5,14))
# Example C: formula and independence test
print(isclose(0.3/0.6, 0.5), not isclose(0.5, 0.45), isclose(0.6*0.45, 0.27))

# Practice (a),(b) on Example A's table
print(F(30,72) == F(5,12), F(30,60) == F(1,2))                                             # (a)
print(F(48+60-18,120) == F(3,4), F(60,90) == F(2,3))                                       # (b)
print(isclose(0.2/0.8, 0.25))                                                               # (c)
print(F(4,52)*F(3,51) == F(1,221))                                                          # (d)
print(F(1,4)**2 == F(1,16), 2*F(1,4)*F(3,4) == F(3,8))                                      # (e)
bag = ['G']*4 + ['Y']*6
draws = [(a,b) for i,a in enumerate(bag) for j,b in enumerate(bag) if i!=j]
print(len(draws) == 90, F(sum(1 for d in draws if d[0]!=d[1]), 90) == F(8,15),
      F(sum(1 for d in draws if d==('G','G')), 90) == F(12,90), F(sum(1 for d in draws if d==('Y','Y')), 90) == F(30,90),
      F(4,10)*F(3,9) == F(12,90), F(4,10)*F(6,9) == F(24,90), F(6,10)*F(5,9) == F(30,90))      # (f)
print(isclose(0.3+0.6-0.72, 0.18), isclose(0.3*0.6, 0.18))                                  # (g)
print(isclose(0.4*0.7, 0.28), isclose(0.28+0.6*0.2, 0.40), isclose(0.28/0.40, 0.7))         # (h)
