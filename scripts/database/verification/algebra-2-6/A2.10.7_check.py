from fractions import Fraction as F
from math import comb, isclose

def b(n, k, p): return comb(n, k) * p**k * (1-p)**(n-k)
def bf(n, k, p): return comb(n, k) * p**k * (1-p)**(n-k)  # works with Fractions too

# Key idea: Foerster bent coin
print(isclose(b(5,2,0.4), 0.3456))
# Example A
print(isclose(b(6,4,0.7), 0.324135), isclose(0.7**4*0.3**2, 0.021609), isclose(6*0.7, 4.2),
      round(b(6,5,0.7),3) == 0.303, round(b(6,3,0.7),3) == 0.185)
# Example B
vals = [round(b(4,k,0.25),4) for k in range(5)]
print(vals == [0.3164, 0.4219, 0.2109, 0.0469, 0.0039], isclose(sum(b(4,k,0.25) for k in range(5)), 1), 4*0.25 == 1)
# Example C
print(round(sum(b(4,k,0.25) for k in (2,3,4)),4) == 0.2617, round(b(4,0,0.25)+b(4,1,0.25),4) == 0.7383)
# Example D
print(round(0.97**10,4) == 0.7374, round(1-0.97**10,4) == 0.2626, isclose(10*0.03, 0.3),
      round(b(10,1,0.03),4) == 0.2281, round(b(10,2,0.03),4) == 0.0317, round(b(10,3,0.03),4) == 0.0026)

# Practice
print(isclose(b(5,4,0.6), 0.2592), isclose(5*0.1296*0.4, 0.2592))                    # (b)
from fractions import Fraction as F2
print(F2(4,10) != F2(3,9), F2(3,9) != F2(4,9))                                         # (a)(ii) p changes
fr = [bf(4,k,F(1,3)) for k in range(5)]
print(fr == [F(16,81),F(32,81),F(24,81),F(8,81),F(1,81)], sum(fr) == 1)                # (c)
print(sum(fr[2:]) == F(11,27), sum(fr[:2]) == F(16,27))                                 # (d)
print(round(b(8,2,0.2),4) == 0.2936, isclose(28*0.04*0.262144, b(8,2,0.2)))            # (e)
print(round(1-0.8**8,4) == 0.8322, round(0.8**8,4) == 0.1678)                           # (f)
print(bf(6,5,F(1,2)) + bf(6,6,F(1,2)) == F(7,64), round(7/64,4) == 0.1094)             # (g)
A = [round(b(5,k,0.8),4) for k in range(6)]; B = [round(b(5,k,0.5),5) for k in range(6)]
print(A == [0.0003, 0.0064, 0.0512, 0.2048, 0.4096, 0.3277], B == [0.03125,0.15625,0.3125,0.3125,0.15625,0.03125], 5*0.8 == 4)  # (h)
