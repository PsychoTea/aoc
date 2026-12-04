import sys
import math
from collections import Counter

with open(sys.argv[1], "r") as f:
    v = [int(x.strip("\n")) for x in f.readlines()]


def part1():
    return math.prod(dict(Counter(v).most_common(3)))


def part2():
    return math.prod(sorted(dict.fromkeys(v), key=v.count)[:3])


print(f"part1: {part1()}")
print(f"part2: {part2()}")

p1 = part1()
assert p1 == 186276 or p1 == 100387260

p2 = part2()
assert p2 == 193050 or p2 == 259561484
