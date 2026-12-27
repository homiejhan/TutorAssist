from fractions import Fraction as F
res = []
# Example A: n/(-6) = 7
n = 7*(-6); res.append(n == -42 and F(n,-6) == 7)
# Example B: -8w = 52
w = F(52,-8); res.append(w == F('-6.5') and -8*w == 52)
# Example C: (3/4)y = 18 ; 2y/5 = 6
y = F(18)/F(3,4); res.append(y == 24 and F(3,4)*y == 18)
y2 = F(6)/F(2,5); res.append(y2 == 15 and 2*y2/5 == 6)
# Example D: 12c = 138
c = F(138,12); res.append(c == F('11.5') and 12*c == 138)
# Practice
res.append(-3*7 == -21)                                     # (a)
res.append(F(63,-9) == -7)                                  # (b)
res.append(F(3)/F('0.4') == F('7.5'))                       # (c)
res.append(6*F('-2.5') == -15)                              # (d)
res.append(F(10)/F(2,3) == 15)                              # (e)
res.append(F(-5)/F(5,8) == -8)                              # (f)
res.append(F(-9)/F(3,4) == -12)                             # (g)
res.append(F('14.70')/6 == F('2.45'))                       # (h)
# Common mistakes numbers
res.append(7*7 == 49 and 56*7 == 392 and F(3,4)*F(3,4) == F(9,16) and F(3,4)*18 == F('13.5'))
res.append(-8*F('6.5') == -52 and 10*5 == 50 and F(10,5) == 2)
for r in res: print(r)
