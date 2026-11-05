"""PA.1.2 Adding, Subtracting, Multiplying — recompute every example and answer-key value from the problem."""


def round_top(n):
    """round n to its highest place (half up)"""
    p = 10 ** (len(str(n)) - 1)
    return (n + p // 2) // p * p


def column_add(*nums):
    """standard algorithm: returns (digits written, carries) per column from the ones"""
    width = max(len(str(n)) for n in nums)
    cols = [[int(str(n).zfill(width)[i]) for n in nums] for i in range(width - 1, -1, -1)]
    carry, written, carries = 0, [], []
    for c in cols:
        s = sum(c) + carry
        written.append(s % 10)
        carry = s // 10
        carries.append(carry)
    return written, carries, carry


def partials(a, b):
    """partial products of a × b, one per digit of b, already shifted"""
    return [a * int(d) * 10 ** i for i, d in enumerate(reversed(str(b)))]


# ---- Key idea
print(346 * 27 == 346 * 7 + 346 * 20)
print(30 - 11 == 19 and 19 + 11 == 30)
print(3 * 5 == 5 + 5 + 5)

# ---- Example A
w, c, _ = column_add(4768, 2935, 587)
print(4768 + 2935 + 587 == 8290)
print(round_top(4768) + round_top(2935) + round_top(587) == 8600)
print(w == [0, 9, 2, 8] and c[:3] == [2, 1, 2])            # digits written, carries 2,1,2
print((4768 + 587) + 2935 == 8290 and 4768 + 587 == 5355)

# ---- Example B
print(50302 - 18457 == 31845)
print(round_top(50302) - round_top(18457) == 30000)
print(31845 + 18457 == 50302)
# regrouped top number 4 9 12 9 12 has the same value as 50302
print(4 * 10000 + 9 * 1000 + 12 * 100 + 9 * 10 + 12 == 50302)
print([12 - 7, 9 - 5, 12 - 4, 9 - 8, 4 - 1] == [5, 4, 8, 1, 3])

# ---- Example C
print(346 * 27 == 9342)
print(round_top(346) * round_top(27) == 9000)
print(partials(346, 27) == [2422, 6920] and 346 * 7 == 2422 and 346 * 2 == 692)
print(27 * 300 + 27 * 46 == 9342 and 27 * 300 == 8100 and 27 * 46 == 1242)
# carries in 346 × 7: 7·6=42 (c4), 7·4+4=32 (c3), 7·3+3=24
print(7 * 6 == 42 and 7 * 4 + 4 == 32 and 7 * 3 + 3 == 24)

# ---- Example D
print(185 * 24 == 4440 and 185 * 4 == 740 and 185 * 20 == 3700)
print(round_top(24) * round_top(185) == 4000)
print(4440 - 2765 == 1675 and 1675 + 2765 == 4440)

# ---- Common mistakes: unshifted partial product gives 3114
print(2422 + 692 == 3114)

# ---- Practice
# (a)
w, c, _ = column_add(7846, 9375)
print(7846 + 9375 == 17221 and round_top(7846) + round_top(9375) == 17000)
print(w == [1, 2, 2, 7] and c[:3] == [1, 1, 1])
# (b)
w, c, _ = column_add(23508, 4697, 815)
print(23508 + 4697 + 815 == 29020)
print(round_top(23508) + round_top(4697) + round_top(815) == 25800)
print(w == [0, 2, 0, 9, 2] and c[:3] == [2, 1, 2] and 23508 - 20000 == 3508)
# (c)
print(8325 - 2749 == 5576 and 5576 + 2749 == 8325 and round_top(8325) - round_top(2749) == 5000)
# regrouped top number 7 12 11 15 has the same value as 8325; columns 15-9, 11-4, 12-7, 7-2
print(7 * 1000 + 12 * 100 + 11 * 10 + 15 == 8325)
print([15 - 9, 11 - 4, 12 - 7, 7 - 2] == [6, 7, 5, 5])
# (d)
print(40005 - 27319 == 12686 and 12686 + 27319 == 40005)
print(round_top(40005) - round_top(27319) == 10000)
print(3 * 10000 + 9 * 1000 + 9 * 100 + 9 * 10 + 15 == 40005)
print([15 - 9, 9 - 1, 9 - 3, 9 - 7, 3 - 2] == [6, 8, 6, 2, 1])
# (e)
print(608 * 9 == 5472 and round_top(608) * 9 == 5400)
print(9 * 8 == 72 and 9 * 0 + 7 == 7 and 9 * 6 == 54)
# (f)
print(274 * 36 == 9864 and partials(274, 36) == [1644, 8220])
print(round_top(274) * round_top(36) == 12000)
# (g)
print(1205 * 48 == 57840 and partials(1205, 48) == [9640, 48200])
print(round_top(1205) * round_top(48) == 50000)
# (h)
print(1248 * 23 == 28704 and partials(1248, 23) == [3744, 24960])
print(round_top(1248) * round_top(23) == 20000)
print(28704 - 2375 == 26329 and 26329 + 2375 == 28704)
