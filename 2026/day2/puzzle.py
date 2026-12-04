import sys


def travel_distance(current_char, next_char):
    ALL = "roygbvroygbv"

    start_idx = ALL.index(current_char)
    end_idx = ALL.index(next_char, start_idx + 1)

    return end_idx - start_idx


def distance_for_program(program):
    return sum(
        travel_distance(program[i - 1] if i > 0 else "r", c)
        for i, c in enumerate(program)
    )


def longest(current_char, available_chars):
    # calculate distances from current_char to each of available_chars
    distances = {c: travel_distance(current_char, c) for c in available_chars}

    # return distance which is highest
    return sorted(distances, key=lambda x: distances[x], reverse=True)[0]


def rearrange(program):
    distances = {c: program.count(c) for c in program}

    curr_char = "r"
    new_program = ""

    for _ in range(sum(distances.values())):
        longest_char = longest(
            curr_char, [x for x in distances.keys() if distances[x] > 0]
        )

        distances[longest_char] -= 1
        new_program += longest_char

    return new_program


line = ""
with open(sys.argv[1], "r") as f:
    line = f.read()

print(f"part 1: {distance_for_program(line)}")

print(f"part2: {distance_for_program(rearrange(line))}")


assert travel_distance("r", "o") == 1
assert travel_distance("o", "b") == 3
assert travel_distance("b", "b") == 6
assert travel_distance("b", "v") == 1
assert travel_distance("v", "b") == 5

assert distance_for_program("roygbv") == 11
assert distance_for_program("vbgyor") == 30
assert distance_for_program("vvvvvv") == 35

assert rearrange("rybryb") == "rrbbyy"
assert rearrange("vrvbvg") == "rvvvbg"

assert distance_for_program(rearrange("rybryb")) == 32
assert distance_for_program(rearrange("vrvbvg")) == 33
assert distance_for_program(rearrange("groovyyoyo")) == 55
assert distance_for_program(rearrange("roygbvroygbvroygbv")) == 103

assert distance_for_program(line) == 3958
assert distance_for_program(rearrange(line)) == 6511
