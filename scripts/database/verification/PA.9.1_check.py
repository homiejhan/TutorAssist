from fractions import Fraction as F
res = []
# Example A: solutions of x+7=3 for 4 and -4
res.append((4+7==3) is False and (-4+7==3))
# Example B: x+9=4
res.append(F(4)-9 == -5 and -5+9 == 4)
# Example C: 2.4 = t-0.9
t = F('2.4')+F('0.9'); res.append(t == F('3.3') and t-F('0.9')==F('2.4'))
# Example D: d+135=-220
d = -220-135; res.append(d == -355 and d+135 == -220)
# Practice
res.append((3+11==8) is False and (-3+11==8))            # (a)
res.append(6-15 == -9)                                    # (b)
res.append(-20+13 == -7)                                  # (c)
res.append(F('4.6')+F('2.9') == F('7.5'))                 # (d)
res.append(-14+5 == -9 and -5+(-9) == -14)                # (e)
res.append(F(2)-F('3.75') == F('-1.75'))                  # (f)
res.append(-7+7 == 0)                                     # (g)
res.append(24+17 == 41)                                   # (h)
# Common mistakes numbers
res.append(F('21.6')-F('12.5') == F('9.1') and F('12.5')+F('12.5')==25 and F('21.6')+F('12.5')==F('34.1'))
res.append(-6+(-5) == -11 and 1+6 == 7)
for r in res: print(r)
