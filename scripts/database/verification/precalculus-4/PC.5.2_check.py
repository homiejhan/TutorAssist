from sympy import symbols, sin, cos, tan, cot, sec, csc, pi, sqrt, simplify, N, solve, Interval, solveset, S
x = symbols('x')

def same(e1, e2):
    if simplify(e1 - e2) == 0:
        return True
    pts = [0.3, 0.7, 1.1, 2.0, 2.6, 3.5, 4.4, 5.9]
    return all(abs(N((e1 - e2).subs(x, p))) < 1e-10 for p in pts)

def eq(a, b):
    return simplify(a - b) == 0

# graph claim: sin x + cos x = 1 on [0, 2pi] only at 0, pi/2, 2pi; counterexample at pi/4
sols = solveset(sin(x) + cos(x) - 1, x, Interval(0, 2*pi))
print("graph", set(sols) == {0, pi/2, 2*pi}, eq(sin(pi/4) + cos(pi/4), sqrt(2)))
# Examples
eA = (tan(x) + cot(x))/sec(x)
print("A", same(eA, csc(x)), eq(eA.subs(x, pi/3), 2*sqrt(3)/3), eq(csc(pi/3), 2*sqrt(3)/3))
print("B", same(sec(x)**4 - tan(x)**4, sec(x)**2 + tan(x)**2), eq((sec(x)**4 - tan(x)**4).subs(x, pi/4), 3))
eC = sin(x)/(1 - cos(x)) + sin(x)/(1 + cos(x))
print("C", same(eC, 2*csc(x)), eq(eC.subs(x, pi/2), 2))
print("D", same((sec(x) - 1)/tan(x), tan(x)/(sec(x) + 1)), eq(((sec(x) - 1)/tan(x)).subs(x, pi/3), sqrt(3)/3),
      eq((tan(x)/(sec(x) + 1)).subs(x, pi/3), sqrt(3)/3))
# Common mistakes example: (sin x + sin x cos x)/sin x = 1 + cos x
print("mistakes", same((sin(x) + sin(x)*cos(x))/sin(x), 1 + cos(x)), same((sec(x)**2 - 1), tan(x)**2))
# Practice
print("(a)", same(cot(x)*(sec(x) - cos(x)), sin(x)), same(cot(x)*sec(x) - cot(x)*cos(x), (1 - cos(x)**2)/sin(x)))
print("(b)", same(cot(x)**2/csc(x), csc(x) - sin(x)), same(cot(x)**2/csc(x), cos(x)**2/sin(x)))
print("(c)", same(tan(x)**2 - sin(x)**2, tan(x)**2*sin(x)**2))
print("(d)", same(cos(x)**4 - sin(x)**4, 1 - 2*sin(x)**2))
print("(e)", same((1 + sec(x))/(sin(x) + tan(x)), csc(x)))
print("(f)", same(cos(x)/(sec(x) - 1) + cos(x)/(sec(x) + 1), 2*cot(x)**2))
print("(g)", same(cot(x)/(csc(x) - 1), (csc(x) + 1)/cot(x)))
print("(h)", eq((1 + tan(pi/4))**2, 4), eq(sec(pi/4)**2, 2), not same((1 + tan(x))**2, sec(x)**2), same((1 + tan(x))**2, sec(x)**2 + 2*tan(x)))
