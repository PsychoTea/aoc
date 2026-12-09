import sys
import math


def find_step_containing(idx: int, seed_len: int) -> int:
    # String length for n steps: len(seed) + ((n(n + 1)) / 2)
    # Gives quadratic: n^2 + n - 2(idx - seed_len)

    if idx < seed_len:
        return 0

    needed = idx - seed_len + 1

    # Quadratic solve for n
    n = (math.isqrt(1 + 8 * needed) - 1) // 2

    # isqrt rounds down, move to the next step if needed
    if (n * (n + 1)) // 2 < needed:
        n += 1

    return n


def find_password(seed: str, pw_start: int, pw_length: int) -> str:
    password = ""

    for target in range(pw_start - 1, pw_start - 1 + pw_length):
        i = target

        while i >= len(seed):
            n = find_step_containing(i, len(seed))
            start = len(seed) + (n * (n - 1) // 2)
            i = 2 * n - 2 - (i - start)

        password += seed[i]

    return password


seed = ""
pw_start = 0
pw_length = 0

with open(sys.argv[1], "r") as f:
    lines = f.readlines()

    for line in lines:
        parts = line.strip().split(" ")

        if parts[0] == "Seed:":
            seed = parts[-1]

        if parts[1] == "start:":
            pw_start = int(parts[-1])

        if parts[1] == "length:":
            pw_length = int(parts[-1])

print(f"Seed: {seed}")
print(f"Password start: {pw_start}")
print(f"Password length: {pw_length}")

part1 = find_password(seed, pw_start, pw_length)
part2 = find_password(seed, pw_start + 100000000000000, pw_length)

print(f"Part 1: {part1}")
print(f"Part 2: {part2}")

assert part1 == "dthdmkthbqmktvth"
assert part2 == "qtktvdbqmkhtvdbq"
