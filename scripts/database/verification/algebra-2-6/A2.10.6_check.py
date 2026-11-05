from fractions import Fraction as F
from math import isclose
from itertools import product
from collections import Counter

# Key idea: Foerster dice game, cents
E = F(3,6)*(-50) + F(2,6)*10 + F(1,6)*100
print(E == -5)
# Example A: sum of two 1-3 spinners
c = Counter(a+b for a,b in product([1,2,3],repeat=2))
dist = {k: F(v,9) for k,v in c.items()}
print(dist == {2:F(1,9),3:F(2,9),4:F(3,9),5:F(2,9),6:F(1,9)}, sum(dist.values()) == 1,
      sum(k*v for k,v in dist.items()) == 4)
# Example B
print(isclose(0.5+0.3+0.15+0.05, 1), isclose(1*0.5+2*0.3+3*0.15+4*0.05, 1.75), isclose(200*1.75, 350))
# Example C
E = F(1,6)*3 + F(2,6)*0 + F(3,6)*(-2)
print(E == F(-1,2), F(1,6)*5 + F(2,6)*2 == F(3,2))
# Example D
print(isclose(1-0.03-0.10, 0.87), isclose(0.03*1910 + 0.10*310 + 0.87*(-90), 10), isclose(0.03*2000+0.10*400-90, 10))
# Common mistakes: leaving out the 0.87 row
print(isclose(0.03*1910 + 0.10*310, 88.3))

# Practice
print(not isclose(0.2+0.3+0.4+0.2, 1), isclose(0.1+0.25+0.4+0.25, 1))                       # (a)
c = Counter(sum(1 for ch in s if ch=='G') for s in product('GB', repeat=2))
d = {k: F(v,4) for k,v in c.items()}
print(d == {0:F(1,4),1:F(1,2),2:F(1,4)}, sum(k*v for k,v in d.items()) == 1)                  # (b)
c = Counter(sum(1 for v in r if v==6) for r in product(range(1,7),repeat=2))
d = {k: F(v,36) for k,v in c.items()}
print(d == {0:F(25,36),1:F(10,36),2:F(1,36)}, sum(k*v for k,v in d.items()) == F(1,3))       # (c)
print(isclose(10*0.1+5*0.3+2*0.4+0*0.2, 3.3))                                                 # (d)
E = F(1,500)*298 + F(2,500)*48 + F(497,500)*(-2)
print(E == F(-6,5), F(300+100,500) - 2 == F(-6,5))                                            # (e)
print(F(4,52)*10 + F(12,52)*1 == 1)                                                           # (f)
print(isclose(120 - (0.01*5000 + 0.05*1000), 20))                                             # (g)
print(isclose(100*0.3 + 25*0.5, 42.5), isclose(42.5-40, 2.5))                                 # (h)
