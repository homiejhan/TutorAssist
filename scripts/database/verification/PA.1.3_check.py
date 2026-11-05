"""PA.1.3 Dividing Whole Numbers — recompute every example and answer-key value from the problem."""


def long_div(dividend, divisor):
    """returns (quotient, remainder, [(partial, qdigit, product, left)...]) place by place"""
    steps, cur, q = [], 0, 0
    for d in str(dividend):
        cur = cur * 10 + int(d)
        qd = cur // divisor
        steps.append((cur, qd, qd * divisor, cur - qd * divisor))
        cur -= qd * divisor
        q = q * 10 + qd
    return q, cur, steps


def ok(dividend, divisor, q, r):
    return divmod(dividend, divisor) == (q, r) and divisor * q + r == dividend and 0 <= r < divisor


# ---- Key idea
print(12 // 2 == 6 and 6 * 2 == 12)
print(ok(250, 36, 6, 34) and -(-250 // 36) == 7)       # 7 buses, 6 full, 34 on the last
print(165 // 30 == 5 and 165 - 5 * 26 == 35 and 35 >= 26 and 165 - 6 * 26 == 9)
# gold box
print(7 * 65 == 455 and 455 != 4235)

# ---- Example A
q, r, steps = long_div(4235, 7)
print(ok(4235, 7, 605, 0) and 7 * 605 == 4235)
print([s[1] for s in steps] == [0, 6, 0, 5] and [s[3] for s in steps][1:] == [0, 3, 0])

# ---- Example B
q, r, steps = long_div(9458, 26)
print(ok(9458, 26, 363, 20) and 26 * 363 + 20 == 9458 and 26 * 363 == 9438)
print([s[1] for s in steps] == [0, 3, 6, 3] and [s[3] for s in steps][1:] == [16, 9, 20])
print(3 * 26 == 78 and 6 * 26 == 156 and 94 // 30 == 3)

# ---- Key idea: 221 ÷ 13 by repeated subtraction
print(10 * 13 == 130 and 221 - 130 == 91 and 7 * 13 == 91 and 221 // 13 == 17 and 13 * 17 == 221)

# ---- Example C (rectangle)
print(ok(1062, 18, 59, 0) and 18 * 59 == 1062)
q, r, steps = long_div(1062, 18)
print([s[1] for s in steps] == [0, 0, 5, 9] and 5 * 18 == 90 and 106 - 90 == 16 and 9 * 18 == 162)

# ---- Common mistakes
print(all(n * 0 != 12 for n in range(1000)))

# ---- Practice
# (a)
q, r, steps = long_div(2793, 7)
print(ok(2793, 7, 399, 0) and [s[1] for s in steps] == [0, 3, 9, 9] and [s[3] for s in steps][1:] == [6, 6, 0])
# (b)
q, r, steps = long_div(5628, 8)
print(ok(5628, 8, 703, 4) and [s[1] for s in steps] == [0, 7, 0, 3] and [s[3] for s in steps][1:] == [0, 2, 4])
print(8 * 703 == 5624)
# (c)
q, r, steps = long_div(1512, 24)
print(ok(1512, 24, 63, 0) and [s[1] for s in steps] == [0, 0, 6, 3] and 7 * 24 == 168 and 168 > 151
      and 151 - 144 == 7 and 3 * 24 == 72)
# (d)
q, r, steps = long_div(8347, 35)
print(ok(8347, 35, 238, 17) and [s[1] for s in steps] == [0, 2, 3, 8] and [s[3] for s in steps][1:] == [13, 29, 17])
print(35 * 238 == 8330 and 2 * 35 == 70 and 3 * 35 == 105 and 8 * 35 == 280)
# (e)
q, r, steps = long_div(40125, 53)
print(ok(40125, 53, 757, 4) and [s[1] for s in steps] == [0, 0, 7, 5, 7] and [s[3] for s in steps][2:] == [30, 37, 4])
print(53 * 757 == 40121 and 7 * 53 == 371 and 5 * 53 == 265)
# (f)
print(19 * 46 + 11 == 885 and divmod(885, 19) == (46, 11))
# (g)
print(ok(1000, 12, 83, 4) and 12 * 83 == 996 and 100 - 96 == 4 and 40 - 36 == 4)
# (h)
print(ok(410, 16, 25, 10) and -(-410 // 16) == 26 and 16 * 25 == 400 and 16 * 26 == 416 and 2 * 16 == 32 and 5 * 16 == 80)
