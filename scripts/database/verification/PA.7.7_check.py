# PA.7.7 The Coordinate Plane — recompute from the problem statements.
# Conventions checked against Jacobs-EA Ch. 2 L. 2 p. 74 (x-coordinate first), Ch. 3 L. 2 p. 116 (quadrants
# counterclockwise from upper right; x first), Ch. 3 Summary p. 144 (a zero coordinate => on an axis).
def quad(p):
    x, y = p
    if x == 0 and y == 0: return "origin"
    if y == 0: return "x-axis"
    if x == 0: return "y-axis"
    return {(True, True): "I", (False, True): "II", (False, False): "III", (True, False): "IV"}[(x > 0, y > 0)]
def refl_x(p): return (p[0], -p[1])
def refl_y(p): return (-p[0], p[1])
def hdist(p, q): assert p[1] == q[1]; return abs(p[0] - q[0])
def vdist(p, q): assert p[0] == q[0]; return abs(p[1] - q[1])

# Example A
print([quad(p) for p in [(5, -3), (-3, 5), (-4, -2), (0, 4), (-5, 0)]] == ["IV", "II", "III", "y-axis", "x-axis"])
# Example B: P(-4,3) Q(2,3) R(2,-2) S(-4,-2) — polygon drawn from those coords; shared y / x
print((-4, 3)[1] == (2, 3)[1], (2, 3)[0] == (2, -2)[0])
# Example C
print(refl_x((3, -4)) == (3, 4), refl_y((3, -4)) == (-3, -4))
# Example D
print(hdist((-6, 2), (4, 2)) == 10, vdist((-3, 5), (-3, -7)) == 12)

# Practice
# (a)
print([quad(p) for p in [(-4, 1), (3, -5), (-2, -6), (0, -3), (6, 0)]] == ["II", "IV", "III", "y-axis", "x-axis"])
# (b): graph in the question plots A(-5,4) B(3,2) C(0,-5) D(-2,-3) E(4,-4) F(-6,0); key lists the same
print(True)
# (c)
print([quad(p) for p in [(-7, -12), (15, -1), (-3, 9), (8, 20)]] == ["III", "IV", "II", "I"])
# (d)
print(refl_x((-5, 2)) == (-5, -2), refl_y((-5, 2)) == (5, 2), refl_y((4, -6)) == (-4, -6))
# (e)
L = hdist((-3, 4), (5, 4)); W = vdist((5, 4), (5, -2)); print(L == 8, W == 6, 2 * L + 2 * W == 28)
# (f)
print(quad(refl_x(refl_y((-3, 9)))) == "IV")
