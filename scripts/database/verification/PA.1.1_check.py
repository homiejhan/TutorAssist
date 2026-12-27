"""PA.1.1 Place Value and Rounding — recompute every example and answer-key value from the problem."""

ONES = ["", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
        "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen",
        "eighteen", "nineteen"]
TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
PERIODS = ["", " thousand", " million", " billion"]


def three(n):
    s = ""
    if n >= 100:
        s += ONES[n // 100] + " hundred"
        n %= 100
        if n:
            s += " "
    if n >= 20:
        s += TENS[n // 10]
        if n % 10:
            s += "-" + ONES[n % 10]
    elif n:
        s += ONES[n]
    return s


def words(n):
    parts = []
    p = 0
    while n:
        n, r = divmod(n, 1000)
        if r:
            parts.append(three(r) + PERIODS[p])
        p += 1
    return ", ".join(reversed(parts))


def expanded(n):
    out, place = [], 1
    while n:
        n, d = divmod(n, 10)
        if d:
            out.append(d * place)
        place *= 10
    return list(reversed(out))


def digit_value(n, d):
    """value of the (unique) digit d in n"""
    s = str(n)
    i = s.index(str(d))
    return d * 10 ** (len(s) - 1 - i)


def round_to(n, place):
    """round n to the nearest `place` (10, 100, ...), half up"""
    return (n + place // 2) // place * place


# ---- Key idea / vocabulary
print(digit_value(4706, 7) == 700)
print(expanded(8306045) == [8000000, 300000, 6000, 40, 5])
print(words(8306045) == "eight million, three hundred six thousand, forty-five")
print(round_to(4975, 100) == 5000)

# ---- Example A
print(words(60218907) == "sixty million, two hundred eighteen thousand, nine hundred seven")
print(expanded(60218907) == [60000000, 200000, 10000, 8000, 900, 7])
print(sum(expanded(60218907)) == 60218907)
print(digit_value(60218907, 2) == 200000)

# ---- Example B
print(sorted([41208, 41280, 9999, 41028]) == [9999, 41028, 41208, 41280])
print(41208 - 41028 == 180 and 41280 - 41208 == 72)

# ---- Example C
print(round_to(3749512, 1000) == 3750000)
print(round_to(3749512, 10000) == 3750000)
print(round_to(3749512, 100000) == 3700000)
print(3749512 - 3749000 == 512 and 3750000 - 3749512 == 488)

# ---- Common mistakes
print(round_to(1449, 100) == 1400 and round_to(round_to(1449, 10), 100) == 1500)

# ---- Practice
# (a)
print(words(70409318) == "seventy million, four hundred nine thousand, three hundred eighteen")
print(digit_value(70409318, 4) == 400000)
# (b)
print(expanded(2050600) == [2000000, 50000, 600])
# (c) six hundred three thousand, twenty-eight
print(603 * 1000 + 28 == 603028 and words(603028) == "six hundred three thousand, twenty-eight")
# (d)
print(5000000 + 40000 + 300 + 9 == 5040309)
# (e)
print(86420 > 86402 and 1000000 > 999999 and 305210 == 305210)
# (f)
print(sorted([7654, 76540, 7564, 76450]) == [7564, 7654, 76450, 76540])
# (g)
print([round_to(648537, p) for p in (10, 100, 1000, 10000, 100000)]
      == [648540, 648500, 649000, 650000, 600000])
# (h)
print(round_to(2683598, 100000) == 2700000 and 2700000 == 2.7e6)
print(round_to(2683598, 10000) == 2680000 and round_to(2683598, 10000) != 2700000)
