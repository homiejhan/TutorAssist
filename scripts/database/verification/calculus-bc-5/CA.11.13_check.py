from sympy import *
x = symbols('x')
def isanti(F, f):  # derivative of claimed antiderivative equals integrand
    return simplify(trigsimp(diff(F, x) - f)) == 0 or abs(N((diff(F, x) - f).subs(x, 0.37))) < 1e-12 and abs(N((diff(F, x) - f).subs(x, 1.1))) < 1e-12
print('A', isanti(sin(x)**5/5 - sin(x)**7/7, sin(x)**4*cos(x)**3))
print('B', simplify(integrate(sin(x)**2*cos(x)**2, (x, 0, pi)) - pi/8) == 0,
      simplify(sin(x)**2*cos(x)**2 - (1 - cos(4*x))/8) == 0 or abs(N((sin(x)**2*cos(x)**2 - (1 - cos(4*x))/8).subs(x, 0.7))) < 1e-14)
print('C', isanti(tan(x)**3/3 + tan(x)**5/5, tan(x)**2*sec(x)**4))
print('D', simplify(integrate(tan(x)**3*sec(x), (x, 0, pi/3)) - Rational(4, 3)) == 0,
      isanti(sec(x)**3/3 - sec(x), tan(x)**3*sec(x)))
# formulas in key idea
print('sec3', isanti((sec(x)*tan(x) + log(sec(x) + tan(x)))/2, sec(x)**3), isanti(log(sec(x)), tan(x)), isanti(log(sec(x) + tan(x)), sec(x)))
print('prod id', abs(N((sin(3*x)*cos(5*x) - (sin(-2*x) + sin(8*x))/2).subs(x, 0.41))) < 1e-14)
print('a', isanti(-cos(x) + Rational(2, 3)*cos(x)**3 - cos(x)**5/5, sin(x)**5))
print('b', integrate(sin(x)**2*cos(x)**3, (x, 0, pi/2)) == Rational(2, 15))
print('c', isanti(x/2 + sin(6*x)/12, cos(3*x)**2))
print('d', simplify(integrate(cos(x)**4, (x, 0, pi)) - 3*pi/8) == 0,
      abs(N((cos(x)**4 - (Rational(3, 8) + cos(2*x)/2 + cos(4*x)/8)).subs(x, 0.9))) < 1e-14)
print('e', isanti(tan(x)**5/5 + tan(x)**7/7, tan(x)**4*sec(x)**4))
print('f', isanti(sec(x)**7/7 - 2*sec(x)**5/5 + sec(x)**3/3, tan(x)**5*sec(x)**3))
print('g', isanti(cos(2*x)/4 - cos(8*x)/16, sin(3*x)*cos(5*x)))
V = pi*integrate(sin(x)**4, (x, 0, pi))
print('h', simplify(V - 3*pi**2/8) == 0, round(float(V), 2) == 3.70,
      abs(N((sin(x)**4 - (Rational(3, 8) - cos(2*x)/2 + cos(4*x)/8)).subs(x, 0.9))) < 1e-14)
