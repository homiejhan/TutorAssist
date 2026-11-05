from fractions import Fraction as F
res = []
res.append([n*n for n in range(1,16)] == [1,4,9,16,25,36,49,64,81,100,121,144,169,196,225])
res.append([n**3 for n in range(1,11)] == [1,8,27,64,125,216,343,512,729,1000])
res.append(12**2 == 144 and (-12)**2 == 144)                                  # A
res.append(F(7,9)**2 == F(49,81) and F('0.5')**2 == F('0.25') and 6**3 == 216 and (-3)**3 == -27)  # B
res.append(11**2 == 121 and F(3,4)**2 == F(9,16) and all(x*x >= 0 for x in range(-20,21)))         # C
res.append(8**3 == 512 and (-5)**3 == -125)                                   # D
res.append(9**2 == 81 and 0**2 == 0)                                          # (a)
res.append(13**2 == 169 and 6**2 == 36 and F(2,7)**2 == F(4,49))              # (b)
res.append(F('1.2')**2 == F('1.44') and 10**3 == 1000 and (-1)**3 == -1)      # (c)
res.append((-2)**3 == -8)                                                     # mistakes: cbrt(-8) = -2
res.append(14**2 == 196)                                                      # (d)
res.append(F(5,8)**2 == F(25,64))                                             # (e)
res.append(7**3 == 343 and [n for n in range(-20, 21) if n**3 == 343] == [7] and (-10)**3 == -1000)  # (f)
res.append(all(x*x != -49 for x in range(-100,101)))                          # (g) (conceptual: x^2 >= 0)
res.append(F('2.5')**2 == F('6.25') and 9**3 == 729)                          # (h)
res.append(F('0.3')**2 == F('0.09') and 4**2 == 16 and 3**3 == 27 and F(4,5)**2 == F(16,25) and F('0.6')**2 == F('0.36'))  # mistakes/key idea
for r in res: print(r)
