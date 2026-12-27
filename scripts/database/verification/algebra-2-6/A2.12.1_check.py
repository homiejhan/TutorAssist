from math import isclose
def cot(t): return t % 360
def quad(t):
    c = cot(t)
    if c % 90 == 0: return "quadrantal"
    return ["I","II","III","IV"][int(c//90)]
# checked against Foerster-AT §13-2 p. 712: coterminal iff differ by 360n; standard position; quadrants.

# Key idea figures
print(cot(133)==cot(493)==cot(-227)==133)
# Example A
print(quad(150)=="II", quad(-60)=="IV", cot(-60)==300, quad(405)=="I", cot(405)==45)
# Example B
print(cot(575)==215, cot(-145)==215, 1130//360==3 and 1130%360==50, cot(-500)==220, -500+720==220)
# Example C
print(cot(-1000)==80, quad(-1000)=="I", cot(540)==180, quad(540)=="quadrantal", cot(-990)==90, quad(-990)=="quadrantal")
# Example D
print(isclose(31+47/60+12/3600, 31.7867, abs_tol=5e-5), isclose(24.65-24,0.65), isclose(0.65*60,39), isclose(0.7867*60,47.2,abs_tol=0.01), isclose(0.2*60,12))

# Practice
print(quad(200)=="III", cot(-120)==240, quad(-120)=="III", quad(390)=="I", cot(390)==30)            # (a)
print(cot(430)==70, cot(-290)==70)                                                                  # (b)
print(cot(870)==150, cot(-225)==135)                                                                # (c)
print(cot(1234)==154, quad(1234)=="II", cot(-800)==280, quad(-800)=="IV")                           # (d)
print(quad(300)=="IV", quad(-90)=="quadrantal", cot(-90)==270, quad(720)=="quadrantal", cot(720)==0, quad(135)=="II")  # (e)
print(isclose(52+15/60+36/3600, 52.26))                                                             # (f)
print(isclose(118+25/60+30/3600, 118.425), isclose(0.425*60,25.5), isclose(0.5*60,30))                      # (g)
print(-2.25*360 == -810, cot(-810)==270, -810+3*360==270, quad(-810)=="quadrantal")              # (h)
