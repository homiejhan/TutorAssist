# PA.7.1 Integers, Opposites, and Absolute Value — recompute every example and key answer
# from the problem statement. Definitions checked against Jacobs-EA Ch. 3 L. 1 (p. 111: left on the
# number line = smaller), Ch. 3 L. 3 (p. 121: opposite of x is -x), Ch. 4 L. 2 (p. 156: |x| = x if
# x >= 0, |x| = -x if x < 0).
def opp(x): return -x
def absv(x): return x if x >= 0 else -x

# Example A
print(-150 == -150, 40 == +40, -15 < 0, (-6 < -2))
# Example B: order
print(sorted([-3, 5, 0, -6, 2]) == [-6, -3, 0, 2, 5])
# Example C
print(opp(9) == -9, opp(-4) == 4, opp(0) == 0, opp(-11) == 11)
# Example D
print(absv(-8) == 8, absv(8) == 8, absv(0) == 0, -absv(-3) == -3, absv(-8) > -8)

# Practice
# (a)
print([-15, 240, -9, -60] == [-15, 240, -9, -60])
# (b)
print(3 > -7, -5 < -1, 0 > -2, -12 > -20)
# (c)
print(sorted([-4, 1, -1, 3, -5]) == [-5, -4, -1, 1, 3])
# (d)
print(opp(14) == -14, opp(-6) == 6, opp(0) == 0, opp(opp(-3)) == -3)
# (e)
print(absv(-9) == 9, absv(12) == 12, -absv(-7) == -7, -absv(4) == -4)
# (f)
vals = {"|-6|": absv(-6), "-6": -6, "2": 2, "-|2|": -absv(2), "0": 0}
print([k for k, v in sorted(vals.items(), key=lambda kv: kv[1])] == ["-6", "-|2|", "0", "2", "|-6|"])
# (g)
x = -5; print(opp(x) == 5, absv(x) == 5)
x = 5;  print(opp(x) == -5, absv(x) == 5, opp(5) < 0)
# (h)
temps = [-3, -11, 4, -8, 0]
print(min(temps) == -11, max(temps, key=absv) == -11, min([t for t in temps if t != 0], key=absv) == -3)
