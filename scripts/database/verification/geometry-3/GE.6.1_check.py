from fractions import Fraction as F
import sympy as sp
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from geo import interior_angles
S = lambda n: (n - 2) * 180
x = sp.symbols('x')
# table
print(all([S(n) == s and F(S(n), n) == e for n, s, e in [(3,180,60),(4,360,90),(5,540,108),(6,720,120),(8,1080,135)]]))
# Example A
print(S(8) == 1080 and F(1080, 8) == 135 and 8 * (180 - 135) == 360)
# Example B
sol = sp.solve(sp.Eq(100 + 115 + 95 + x + (x + 20), S(5)), x)[0]
print(sol == 105 and sol + 20 == 125)
# Example B figure is to scale
ang = interior_angles([(0,0),(4,0),(5.69,3.625),(2.226,5.625),(-0.509,2.889)])
print(all(abs(a - b) < 0.1 for a, b in zip(ang, [100,115,95,105,125])))
# Example C
print(F(360, 180 - 156) == 15 and F(S(15), 15) == 156)
# Example D
print(F(360, 50) == F(36, 5) and F(S(7), 7) < 130 < F(S(8), 8))
# exterior figure: exterior angles sum 360
ext = [77.01, 65.22, 79.24, 69.23, 69.3]
print(abs(sum(ext) - 360) < 0.01)
# (a)
print(S(11) == 1620)
# (b)
print(F(S(10), 10) == 144)
# (c)
sc = sp.solve(sp.Eq(2*x + 3*x + 4*x - 20 + 110, 360), x)[0]
print(sc == 30 and [2*sc, 3*sc, 4*sc - 20] == [60, 90, 100])
ang = interior_angles([(0,0),(6,0),(6,3.6),(2.441,4.228)])
print(all(abs(a - b) < 0.1 for a, b in zip(ang, [60,90,100,110])))
# (d)
print(S(6) - (112 + 128 + 135 + 104 + 119) == 122)
# (e)
print(F(360, 20) == 18 and 180 - 18 == 162 and F(S(20), 20) == 162)
# (f)
print(sp.solve(sp.Eq((x - 2) * 180, 2340), x)[0] == 15)
# (g)
sg = sp.solve(sp.Eq(x + 2*x + 70 + 80 + x + 30, 360), x)[0]
exts = [sg, 2*sg, 70, 80, sg + 30]
ints = [180 - e for e in exts]
print(sg == 45 and max(ints) == 135 and sum(ints) == S(5))
# (h)
res = {a: F(360, 180 - a) for a in (150, 155, 160)}
print(res[150] == 12 and res[155].denominator != 1 and res[160] == 18)
