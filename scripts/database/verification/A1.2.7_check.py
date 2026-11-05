"""A1.2.7 Applications of Proportions — recompute every proportion, scale-factor and figure claim."""
from fractions import Fraction as F
from sympy import symbols, Eq, solve, Rational as R, sqrt
import math

x, h, s = symbols('x h s')
def sol(eq, v):
    r = solve(eq, v); return r[0] if len(r) == 1 else r

# Example A: 6/8 = 9/x ; triangle validity and similarity of the drawn triangles
print(sol(Eq(R(6,8), 9/x), x) == 12)
print(6 + 7.5 > 9 and F(8,6) == F(12,9) == F(10, 7.5*2)*2/2 if False else (F(8,6) == F(12,9) == F(20,15)))  # 10/7.5 = 4/3
print(all(F(a, b) == F(4, 3) for a, b in [(8, 6), (12, 9), (20, 15)]))
# Example B: 1.8/1.2 = h/7.2
print(sol(Eq(R('1.8')/R('1.2'), h/R('7.2')), h) == R('10.8') and F('1.8')/F('1.2') == F(3,2) and F(3,2)*F('7.2') == F('10.8'))
print(F('10.8')/F('7.2') == F('1.8')/F('1.2'))   # drawn pole triangle is similar to the person triangle
# Example C
print(2*3 + 2*5 == 16 and 2*6 + 2*10 == 32 and F(32,16) == 2 and 3*5 == 15 and 6*10 == 60 and F(60,15) == 4)
print(2**3 == 8)
# Practice
print(sol(Eq(R(10,15), 14/x), x) == 21 and F(10,15) == F(14,21))
print(all(F(a, b) == F(3, 2) for a, b in [(15, 10), (21, 14), (18, 12)]))    # drawn practice triangles similar; valid: 10+12>14
print(sol(Eq(R(4,10), 6/x), x) == 15 and F(4,10) == F(6,15))
print(sol(Eq(R('1.5')/2, h/9), h) == R('6.75') and F('0.75')*9 == F('6.75'))
print(2*15 + 2*24 == 78 and 2*5 + 2*8 == 26 and F(78,26) == 3 and 15*24 == 360 and 5*8 == 40 and F(360,40) == 9)
print(2*F('2.5') == 5 and F(125, 8) == F('15.625') and F('2.5')**3 == F('15.625'))
print(F(50,18) == F(25,9) and sqrt(R(25,9)) == R(5,3) and 6*F(5,3) == 10 and F(100,36) == F(25,9))
print(20*24 == 480 and F(480,100) == F('4.8') and 24**2 == 576 and 12*576 == 6912 and round(6912/10000, 2) == 0.69)
