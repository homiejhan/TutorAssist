import math
from fractions import Fraction as F
res = []
def tenth(n): return round(math.sqrt(n), 1)
def consec(n): f = math.isqrt(n); return (f, f+1) if f*f != n else (f, f)
def is_perfect_sq(n): r = math.isqrt(n); return r*r == n
# Key idea: sqrt50
res.append(consec(50) == (7, 8) and 7.0**2 == 49 and abs(7.1**2 - 50.41) < 1e-9 and tenth(50) == 7.1)
# Key idea midpoint: 7.05^2 = 49.7025 < 50
res.append(abs(7.05**2 - 49.7025) < 1e-9 and 7.05**2 < 50)
# Example A
res.append(is_perfect_sq(36) and not is_perfect_sq(45) and F(3,5)**2 == F(9,25))
# Example B
res.append(consec(115) == (10, 11) and (121-115) < (115-100))
# Example C
res.append(abs(6.7**2-44.89)<1e-9 and abs(6.8**2-46.24)<1e-9 and tenth(45) == 6.7)
# Example D
res.append(tenth(2) == 1.4 and tenth(5) == 2.2 and tenth(8) == 2.8 and round(math.pi,1) == 3.1 and sorted([-math.sqrt(5), math.sqrt(2), math.sqrt(8), math.pi]) == [-math.sqrt(5), math.sqrt(2), math.sqrt(8), math.pi])
# (a)
res.append(is_perfect_sq(64) and not is_perfect_sq(70) and F(1,2)**2 == F(1,4) and F('0.3')**2 == F('0.09'))
# (b),(c)
res.append(consec(20) == (4, 5) and (20-16) < (25-20) and consec(150) == (12, 13))
# (d),(e),(f)
res.append(tenth(20) == 4.5 and abs(4.4**2-19.36)<1e-9 and abs(4.5**2-20.25)<1e-9)
res.append(tenth(90) == 9.5 and abs(9.4**2-88.36)<1e-9 and abs(9.5**2-90.25)<1e-9)
res.append(tenth(30) == 5.5 and abs(5.4**2-29.16)<1e-9 and abs(5.5**2-30.25)<1e-9)
# (g)
vals = {'sqrt8': math.sqrt(8), '2.9': 2.9, '3': 3, 'pi': math.pi, 'sqrt10': math.sqrt(10)}
res.append(sorted(vals, key=vals.get) == ['sqrt8','2.9','3','pi','sqrt10'] and tenth(8)==2.8 and tenth(10)==3.2)
# (h)
res.append(tenth(60) == 7.7 and abs(7.7**2-59.29)<1e-9 and abs(7.8**2-60.84)<1e-9 and not is_perfect_sq(60))
# vocab decimals: 37/16, 16/37 (checked against Jacobs Ch. 14 L. 1 Examples 1-2)
res.append(F(37,16) == F('2.3125') and str(16/37)[:8] == '0.432432')
# figure positions (scaled units for (g))
res.append(round((math.sqrt(8)-2.5)*10,2) == 3.28 and round((math.pi-2.5)*10,2) == 6.42 and round((math.sqrt(10)-2.5)*10,2) == 6.62)
for r in res: print(r)
