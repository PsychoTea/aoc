import sys


def find_min_instructions(goal: str) -> str | None:
    for size in range(1, len(goal) + 1):
        pattern: list[str | None] = [None] * size

        for i, col in enumerate(goal):
            if col == "?":
                continue

            j = i % size

            if pattern[j] is not None and pattern[j] != col:
                break

            pattern[j] = col
        else:
            return "".join(c if c is not None else "r" for c in pattern)

    return None


lines = []
with open(sys.argv[1], "r") as f:
    lines = f.readlines()

# part 1
total = 0
for line in lines:
    ins = find_min_instructions(line.strip("\n"))

    if ins is None:
        raise Exception(f"Failed for line '{line}'")

    total += len(ins)

assert total == 8101
print(f"part 1: {total}")

# part 2
oneline = "".join([x.strip("\n") for x in lines])

ins = find_min_instructions(oneline)

if ins is None:
    raise Exception("Fuck")

assert len(ins) == 1628
print(f"part 2: {len(ins)}")
