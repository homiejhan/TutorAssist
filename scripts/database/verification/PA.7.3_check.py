# PA.7.3 Subtracting Integers — recompute every example and key answer from the problem statement.
# Principle checked against Jacobs-EA Ch. 3 L. 4 p. 126: a - b = a + (-b); distance |a - b| per L. 1 p. 112.
def sub_by_opposite(a, b): return a + (-b)
def dist(a, b): return abs(a - b)
def chk(a, b, ans): return sub_by_opposite(a, b) == ans == a - b and ans + b == a

# Example A
print(chk(-4, 3, -7))
# Example B
print(chk(3, 9, -6), chk(-6, 8, -14), chk(5, -7, 12), chk(-2, -10, 8))
# Example C
print(dist(-7, 4) == 11 == dist(4, -7), dist(-9, -2) == 7)
# Example D
print(7 - (-18) == 25, 190 - (-430) == 620)

# Practice
print(chk(6, 11, -5))
print(chk(-4, 9, -13))
print(chk(8, -5, 13))
print(chk(-13, -6, -7))
print(-3 - 15 - (-8) == -10)
print(dist(-12, 5) == 17, dist(-9, -1) == 8)
print(9 - (-14) == 23, 9 - 23 == -14)
print(48 - (-35) == 83, -35 - (-120) == 85)
