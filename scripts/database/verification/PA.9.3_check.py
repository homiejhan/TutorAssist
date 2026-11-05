from sympy import symbols, Eq, solve, Rational as R
x = symbols('x')
def sol(lhs, rhs): 
    s = solve(Eq(lhs, rhs), x); return s[0] if len(s)==1 else None
res = []
res.append(sol(4*x-1, 19) == 5)                       # key idea
res.append(sol(2*x+3, 9) == 3)
res.append(sol(10, 6-2*x) == -2)                      # gold box
res.append(sol(3*x+8, -7) == -5)                      # A
res.append(sol(x/4 - R(5,2), R(3,2)) == 16)           # B
res.append(sol(11, 5-2*x) == -3)                      # C
res.append(sol(R(37,2)*x+25, 136) == 6)               # D
res.append(sol(4*x+9, 33) == 6)                       # (a)
res.append(sol(2*x-11, -27) == -8)                    # (b)
res.append(sol(x/5+7, 3) == -20 and R(-20, 5) + 7 == 3)  # (c)
res.append(sol(x/3+5, 2) == -9)                       # vocabulary example m/3 + 5 = 2
res.append(sol(-6, 7+x/2) == -26)                     # (d)
res.append(sol(14, 2-3*x) == -4)                      # (e)
res.append(sol(R(1,2)*x-R(9,5), R(21,5)) == 12)       # (f)
res.append(sol(R(2,3)*x+4, 10) == 9)                  # (g)
res.append(sol(R(9,4)*x+3, R(75,4)) == 7)             # (h)
# mistakes box numbers
res.append(5-2*3 == -1 and 18.5*6 == 111)
for r in res: print(r)
