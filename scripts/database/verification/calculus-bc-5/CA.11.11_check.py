from sympy import *
x, y, u = symbols('x y u', positive=True)

def Sx(f, a, b):  # about x-axis, integrate in x
    return integrate(2*pi*f*sqrt(1 + diff(f, x)**2), (x, a, b))
def Sy_axis_x(f, a, b):  # about y-axis, integrate in x
    return integrate(2*pi*x*sqrt(1 + diff(f, x)**2), (x, a, b))
def num(f, a, b, var):
    return Integral(f, (var, a, b)).evalf()

# Example A
SA = simplify(Sx(2*sqrt(x), 0, 3))
print('A', simplify(SA - 56*pi/3) == 0, round(float(SA), 1) == 58.6)
print('A chord cone', round(float(pi*2*sqrt(3)*sqrt(21)), 1) == 49.9)
# Example B both ways
SB = simplify(Sy_axis_x(x**2/2, 0, 2))
g = sqrt(2*y)
SBy = simplify(integrate(2*pi*g*sqrt(1 + diff(g, y)**2), (y, 0, 2)))
print('B', simplify(SB - 2*pi/3*(5*sqrt(5) - 1)) == 0, simplify(SBy - SB) == 0, round(float(SB), 1) == 21.3)
# Example C: x = y^2/4 about x-axis, radius y
g = y**2/4
SC = simplify(integrate(2*pi*y*sqrt(1 + diff(g, y)**2), (y, 0, 2*sqrt(2))))
print('C', simplify(SC - 8*pi/3*(3*sqrt(3) - 1)) == 0, round(float(SC), 1) == 35.2,
      float(8*pi) < float(SC) < float(8*pi + 2*pi*2*sqrt(2)*2), round(float(8*pi + 2*pi*2*sqrt(2)*2), 1) == 60.7)
# Example D cone
SD = Sx(Rational(3, 4)*x, 0, 4)
print('D', simplify(SD - 15*pi) == 0, simplify(pi*3*5 - SD) == 0)
# Practice
Sa = Sx(sqrt(x + 2), 0, 4)
print('a', simplify(Sa - 49*pi/3) == 0, round(float(Sa), 1) == 51.3)
Sb = Sx(x**3/3, 0, 1)
print('b', simplify(Sb - pi/9*(2*sqrt(2) - 1)) == 0, round(float(Sb), 3) == 0.638)
Sc = Sy_axis_x(1 - x**2, 0, 1)
print('c', simplify(Sc - pi/6*(5*sqrt(5) - 1)) == 0, round(float(Sc), 2) == 5.33)
g = y**2/2
Sd = integrate(2*pi*y*sqrt(1 + diff(g, y)**2), (y, 0, 2*sqrt(2)))
print('d', simplify(Sd - 52*pi/3) == 0, round(float(Sd), 1) == 54.5)
Se = Sx(1 + Rational(5, 12)*x, 0, 12)
print('e', simplify(Se - 91*pi) == 0, sqrt(1 + Rational(25, 144)) == Rational(13, 12), sqrt(12**2 + 5**2) == 13,
      (1 + Rational(5, 12)*12) == 6, Rational(13, 6)*(12 + Rational(5, 24)*144) == 91, simplify(2*pi*Rational(7, 2)*13 - 91*pi) == 0)
# f: two set-ups equal
fx = num(2*pi*x*sqrt(1 + diff(log(x), x)**2), 1, 2, x)
fx2 = num(2*pi*sqrt(x**2 + 1), 1, 2, x)
fy = num(2*pi*exp(y)*sqrt(1 + exp(2*y)), 0, log(2), y)
print('f', abs(fx - fy) < 1e-9, abs(fx - fx2) < 1e-9, round(float(fx), 1) == 11.4, float(fx))
Sg = Sy_axis_x(x**2/4, 0, 4)
print('g', simplify(Sg - 8*pi/3*(5*sqrt(5) - 1)) == 0, round(float(Sg), 1) == 85.3)
