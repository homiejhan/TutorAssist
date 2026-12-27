# PA.7.2 Adding Integers — recompute every example and key answer from the problem statement.
# Rules checked against Jacobs-EA Ch. 4 L. 2 p. 157 (same sign: add |a|+|b|, keep sign;
# opposite signs: subtract absolute values, sign of the larger |.|) and Ch. 3 L. 3 p. 121 (x + -x = 0).
def add_by_rule(a, b):
    if a == 0: return b
    if b == 0: return a
    if (a > 0) == (b > 0):
        s = abs(a) + abs(b)
        return s if a > 0 else -s
    big, small = (a, b) if abs(a) > abs(b) else (b, a)
    if abs(a) == abs(b): return 0
    d = abs(big) - abs(small)
    return d if big > 0 else -d

def chk(a, b, ans):
    return add_by_rule(a, b) == ans == a + b

# Example A
print(chk(-3, -5, -8))
# Example B
print(chk(4, -9, -5))
# Example C
print(chk(26, -41, -15), -26 + (-15) == -41)
# Example D
d = [45, -60, 18, -18, -25, 30]
print(sum(d) == -10, add_by_rule(75, -85) == -10, 45 + 30 == 75, add_by_rule(-60, -25) == -85)

# Practice
print(chk(-6, -2, -8))
print(chk(-8, 5, -3))
print(chk(7, -7, 0))
print(chk(-14, 23, 9))
print(chk(32, -57, -25))
print(sum([-9, -16, 9, -4]) == -20)
print(sum([-15, 40, -25, 12, -30]) == -18, 40 + 12 == 52, -15 - 25 - 30 == -70)
print(sum([-21, 17, -9]) == -13, add_by_rule(-21, 17) == -4, add_by_rule(-4, -9) == -13)
