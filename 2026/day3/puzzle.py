from dataclasses import dataclass
import sys
import itertools


@dataclass(frozen=True)
class Vector2:
    x: int
    y: int

    def __str__(self) -> str:
        return f"(x={self.x}, y={self.y})"

    def __repr__(self) -> str:
        return str(self)


class Map:
    size: int
    trees: list[Vector2]
    trees_set: set[Vector2]

    def __init__(self, input: list[str]):
        # Input is a list of strings where each string represents one line of the map.
        # Check input is a square.
        assert len(input) == len(input[0])

        self.size = len(input)

        self.trees = []

        for y, line in enumerate(input):
            for x, c in enumerate(line):
                if c == "#":
                    self.trees.append(Vector2(x, y))

        self.trees_set = set(self.trees)

    def print(self):
        print(f"Size = {self.size}")

        for y in range(self.size):
            for x in range(self.size):
                print("#" if self.is_tree(Vector2(x, y)) else ".", end="")

            print("\n", end="")

    def is_in_bounds(self, v: Vector2):
        return v.x >= 0 and v.y >= 0 and v.x < self.size and v.y < self.size

    def is_tree(self, v: Vector2):
        return v in self.trees_set

    def opposite_points(self, p1: Vector2, p2: Vector2):
        # Given any two points, calculate their opposite points to form a square

        # Find the delta between the two points
        dx = p2.x - p1.x
        dy = p2.y - p1.y

        # Explore the 90º and 270º rotations for p1 and p2
        # 0º would be an identity of each point, and 180º is invalid
        # since 3 corners of a square cannot be on the same line
        for rx, ry in ((-dy, dx), (dy, -dx)):
            # We only care about the rotations which "increase" the
            # position of the point along x or y
            if rx <= 0 or ry <= 0:
                continue

            p3 = Vector2(p1.x + rx, p1.y + ry)
            p4 = Vector2(p2.x + rx, p2.y + ry)

            # Verify the points are in bounds; out-of-bounds points are not valid.
            if self.is_in_bounds(p3) and self.is_in_bounds(p4):
                return p3, p4

        return None, None

    def count_straight(self):
        square_count = 0

        for y in range(self.size):
            # Grab the trees on each line
            line_trees = [t for t in self.trees if t.y == y]

            # If there's less than 2, no square is possible
            if len(line_trees) < 2:
                continue

            # Enumerate pairs of trees on the line
            for t1, t2 in itertools.combinations(line_trees, 2):
                # Does it have tree at opposing coordinates?
                dist = t2.x - t1.x
                assert dist > 0

                # Must form a square
                t3 = Vector2(t1.x, t1.y + dist)
                t4 = Vector2(t2.x, t1.y + dist)

                if self.is_tree(t3) and self.is_tree(t4):
                    square_count += 1

        return square_count

    def count_rotated(self):
        squares = set()

        # Take every pair of trees, create opposite points,
        # and test if they match real trees
        for t1, t2 in itertools.combinations(self.trees, 2):
            t3, t4 = self.opposite_points(t1, t2)

            if t3 is None or t4 is None:
                continue

            if self.is_tree(t3) and self.is_tree(t4):
                # Set will de-duplicate
                squares.add(frozenset((t1, t2, t3, t4)))

        return len(squares)


def parse_grid(lines: list[str]):
    new_map = Map(lines)

    new_map.print()

    straight_count = new_map.count_straight()
    rotated_count = new_map.count_rotated()

    # Part 1 (straight count): 398
    # Part 2 (straight count + rotated count): 2076

    print(f"Straight count: {straight_count}")
    print(f"Rotated count: {rotated_count}")
    print(f"Total = {straight_count + rotated_count}")

    print()


lines = []
with open(sys.argv[1], "r") as f:
    lines = f.readlines()

curr_grid = []
for line in lines:
    line_stripped = line.strip("\n")
    if len(line_stripped) == 0:
        parse_grid(curr_grid)
        curr_grid = []
        continue

    curr_grid.append(line_stripped)
