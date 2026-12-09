import sys
from enum import Enum, nonmember
from dataclasses import dataclass


@dataclass(frozen=True)
class Vector2:
    x: int
    y: int

    def __add__(self, other) -> Vector2:
        return Vector2(self.x + other.x, self.y + other.y)


class Direction(Enum):
    Up = Vector2(0, -1)
    Right = Vector2(1, 0)
    Down = Vector2(0, 1)
    Left = Vector2(-1, 0)

    _OPPOSITE = nonmember(
        {
            Up: Down,
            Right: Left,
            Down: Up,
            Left: Right,
        }
    )

    def get_opposite(self) -> Direction:
        return Direction(self._OPPOSITE[self.value])


class Trace(Enum):
    Damaged = "."
    Blocked = "#"
    Vertical = "|"
    Horizontal = "-"
    DownRight = "F"
    DownLeft = "7"
    UpRight = "L"
    UpLeft = "J"

    _COSTS = nonmember(
        {
            Damaged: 0,
            Blocked: 0,
            Vertical: 2,
            Horizontal: 3,
            DownRight: 5,
            DownLeft: 7,
            UpRight: 11,
            UpLeft: 13,
        }
    )

    _DIRECTIONS = nonmember(
        {
            Vertical: (Direction.Up, Direction.Down),
            Horizontal: (Direction.Left, Direction.Right),
            DownRight: (Direction.Down, Direction.Right),
            DownLeft: (Direction.Down, Direction.Left),
            UpRight: (Direction.Up, Direction.Right),
            UpLeft: (Direction.Up, Direction.Left),
        }
    )

    def __str__(self) -> str:
        return f"'{self.value}'"

    def __repr__(self) -> str:
        return str(self)

    def get_base_cost(self) -> int:
        return self._COSTS[self.value]

    def get_moves(self) -> tuple[Direction, Direction]:
        return self._DIRECTIONS[self.value]


@dataclass
class Item:
    x: int
    y: int
    trace: Trace
    possible: set[Trace]

    def _get_position_factor(self) -> int:
        return 1 + self.y + (self.x * 1000)

    def copy(self) -> Item:
        return Item(self.x, self.y, self.trace, self.possible.copy())

    def get_cost(self) -> int:
        return self.trace.get_base_cost() * self._get_position_factor()


class Grid:
    positions: list[list[Item]]
    height: int
    width: int
    parent: list[int]
    size: list[int]
    total_traces: int

    def __init__(self):
        self.positions = []

    @classmethod
    def with_input(cls, lines: list[str]) -> Grid:
        grid = cls()

        grid.height = len(lines)
        grid.width = len(lines[0].strip())

        grid.positions = [[] for _ in range(grid.width)]

        shapes = set(Trace) - {Trace.Damaged, Trace.Blocked}

        for y, line in enumerate(lines):
            line = line.strip()

            for x, c in enumerate(line):
                trace = Trace(c)
                possible = shapes.copy() if trace == Trace.Damaged else set()

                grid.positions[x].append(Item(x, y, trace, possible))

        return grid

    def copy(self) -> Grid:
        grid = Grid()

        grid.height = self.height
        grid.width = self.width
        grid.parent = self.parent.copy()
        grid.size = self.size.copy()
        grid.total_traces = self.total_traces

        # Clone damaged traces only, fixed ones can remain
        grid.positions = [
            [item.copy() if item.trace == Trace.Damaged else item for item in column]
            for column in self.positions
        ]

        return grid

    def init_components(self) -> None:
        self.total_traces = sum(
            item.trace != Trace.Blocked for column in self.positions for item in column
        )

        count = self.width * self.height
        self.parent = [-1] * count
        self.size = [0] * count

        for column in self.positions:
            for item in column:
                if item.trace not in (Trace.Damaged, Trace.Blocked):
                    if not self.add_fixed(item.x, item.y):
                        raise ValueError("Invalid starting grid")

    def find(self, index: int) -> int:
        while self.parent[index] != index:
            self.parent[index] = self.parent[self.parent[index]]
            index = self.parent[index]

        return index

    def add_fixed(self, x: int, y: int) -> bool:
        item = self.positions[x][y]
        index = y * self.width + x
        self.parent[index] = index
        self.size[index] = 1
        moves = item.trace.get_moves()

        for direction in Direction:
            dx, dy = direction.value.x, direction.value.y
            neighbor = self.item_at(x + dx, y + dy)
            outgoing = direction in moves

            if neighbor is None or neighbor.trace == Trace.Blocked:
                if outgoing:
                    return False
                continue

            if neighbor.trace == Trace.Damaged:
                continue

            neighbor_index = (y + dy) * self.width + x + dx
            if self.parent[neighbor_index] == -1:
                continue

            incoming = direction.get_opposite() in neighbor.trace.get_moves()
            if outgoing != incoming:
                return False
            if not outgoing:
                continue

            root = self.find(index)
            neighbor_root = self.find(neighbor_index)

            if root == neighbor_root:
                if self.size[root] < self.total_traces:
                    return False
            else:
                if self.size[root] < self.size[neighbor_root]:
                    root, neighbor_root = neighbor_root, root
                self.parent[neighbor_root] = root
                self.size[root] += self.size[neighbor_root]

        return True

    def item_at(self, x: int, y: int) -> Item | None:
        if x < 0 or y < 0:
            return None

        if x >= self.width or y >= self.height:
            return None

        return self.positions[x][y]

    def print(self) -> None:
        for y in range(self.height):
            for x in range(self.width):
                item = self.item_at(x, y)
                if item is None:
                    continue

                print(item.trace.value, end="")

            print()

    def can_connect(self, p1: tuple[int, int], p2: tuple[int, int]) -> list[Trace]:
        i1 = self.item_at(p1[0], p1[1])
        i2 = self.item_at(p2[0], p2[1])

        if i1 is None:
            raise Exception(f"Provided none item ({p1[0], p1[1]})!")

        # OOB of the grid
        if i2 is None:
            return []

        # Check they are adjacent
        if abs(i1.x - i2.x) + abs(i1.y - i2.y) != 1:
            raise Exception(f"Items {i1} and {i2} are not adjacent!")

        # We expect i1 to be damaged
        if i1.trace != Trace.Damaged:
            raise Exception(f"Item {i1} must be damaged!")

        # i2 must be non-blocked
        if i2.trace == Trace.Blocked:
            return []

        choices = i2.possible if i2.trace == Trace.Damaged else {i2.trace}

        # Up - i2 must be Down{Left/Right} or Vertical
        if (i2.y == i1.y - 1) and (
            choices & {Trace.Vertical, Trace.DownLeft, Trace.DownRight}
        ):
            return [Trace.UpLeft, Trace.UpRight, Trace.Vertical]

        # Right - i2 must be {Up/Down}Left or Horizontal
        if (i2.x == i1.x + 1) and (
            choices & {Trace.Horizontal, Trace.UpLeft, Trace.DownLeft}
        ):
            return [Trace.UpRight, Trace.DownRight, Trace.Horizontal]

        # Down - i2 must be Up{Left/Right} or Vertical
        if (i2.y == i1.y + 1) and (
            choices & {Trace.Vertical, Trace.UpLeft, Trace.UpRight}
        ):
            return [Trace.DownLeft, Trace.DownRight, Trace.Vertical]

        # Left - i2 must be {Up/Down}Right or Horizontal
        if (i2.x == i1.x - 1) and (
            choices & {Trace.Horizontal, Trace.UpRight, Trace.DownRight}
        ):
            return [Trace.UpLeft, Trace.DownLeft, Trace.Horizontal]

        return []

    def try_fill_slot(self, x: int, y: int) -> bool:
        item = self.item_at(x, y)
        if item is None:
            return False

        # Skip any non-empty slots
        if item.trace != Trace.Damaged:
            return False

        # Can we connect in any of the 4 directions?
        connects = [
            self.can_connect((x, y), (x, y - 1)),  # Up
            self.can_connect((x, y), (x + 1, y)),  # Right
            self.can_connect((x, y), (x, y + 1)),  # Down
            self.can_connect((x, y), (x - 1, y)),  # Left
        ]

        # Use set intersection to eliminate candidates
        up, right, down, left = map(set, connects)

        remaining = (
            (up & right)
            | (right & down)
            | (down & left)
            | (left & up)
            | (up & down)
            | (right & left)
        )

        neighbors = ((x, y - 1), (x + 1, y), (x, y + 1), (x - 1, y))

        # Finally, check which traces are required
        # Neighbor order is up, right, down, left.
        back_directions = (
            Direction.Down,
            Direction.Left,
            Direction.Up,
            Direction.Right,
        )

        for direction, (nx, ny) in enumerate(neighbors):
            neighbor = self.item_at(nx, ny)
            if neighbor is None or neighbor.trace == Trace.Blocked:
                continue

            choices = (
                neighbor.possible
                if neighbor.trace == Trace.Damaged
                else {neighbor.trace}
            )

            if choices and all(
                back_directions[direction] in trace.get_moves() for trace in choices
            ):
                remaining.intersection_update(connects[direction])

        old_possible = item.possible
        new_possible = old_possible & remaining
        item.possible = new_possible

        # If there is only one possibility, that must be the answer
        if len(new_possible) == 1:
            item.trace = next(iter(new_possible))
            item.possible.clear()
            return True

        return new_possible != old_possible

    def fill(self, changed_at: tuple[int, int] | None = None) -> list[tuple[int, int]]:
        directions = (Direction.Up, Direction.Right, Direction.Down, Direction.Left)
        newly_fixed = []

        if changed_at is None:
            queue = [
                (item.x, item.y)
                for column in self.positions
                for item in column
                if item.trace == Trace.Damaged
            ]
        else:
            x, y = changed_at
            queue = [(x + p.value.x, y + p.value.y) for p in directions]

        next_index = 0
        while next_index < len(queue):
            x, y = queue[next_index]
            next_index += 1

            if self.try_fill_slot(x, y):
                if self.positions[x][y].trace != Trace.Damaged:
                    newly_fixed.append((x, y))

                queue.extend((x + p.value.x, y + p.value.y) for p in directions)

        return newly_fixed

    def is_filled(self) -> bool:
        return not any(
            item.trace == Trace.Damaged for column in self.positions for item in column
        )

    def is_solved(self) -> bool:
        if not self.is_filled():
            return False

        visited = [[False] * self.height for _ in range(self.width)]

        num_moves = 0
        curr_pos = Vector2(0, 0)
        last_move = Direction.Up

        while True:
            item = self.item_at(curr_pos.x, curr_pos.y)

            if item is None:
                raise Exception(f"Moved to None tile at {curr_pos}!")

            if visited[item.x][item.y]:
                break

            visited[item.x][item.y] = True

            moves = item.trace.get_moves()

            # Every trace always has 2 moves, select the one which is *not* the
            # direction we just came from.
            opposite = last_move.get_opposite()

            if moves[0] == opposite:
                move = moves[1]
            elif moves[1] == opposite:
                move = moves[0]
            else:
                return False

            # Perform move
            curr_pos += move.value
            last_move = move
            num_moves += 1

        return num_moves == self.total_traces

    def get_cost(self) -> int:
        total_cost = 0

        for row in self.positions:
            for item in row:
                if item.trace in (Trace.Damaged, Trace.Blocked):
                    continue

                total_cost += item.get_cost()

        return total_cost

    # DFS until the solved state
    def solve(self) -> bool:
        # Is grid already solved?
        if self.is_filled():
            return self.is_solved()

        all_items = [
            item
            for row in self.positions
            for item in row
            if item.trace == Trace.Damaged
        ]

        # Select one of the damaged traces with the least number of candidates
        item = min(all_items, key=lambda item: len(item.possible))

        for p in tuple(item.possible):
            grid = self.copy()
            guess = grid.item_at(item.x, item.y)

            if guess is None:
                raise Exception("Invalid item!")

            # Set the item's trace to one of it's possibilities
            guess.trace = p
            guess.possible.clear()

            # Then fill the grid as much possible using hard-coded rules
            newly_fixed = grid.fill((item.x, item.y))

            changed = ((item.x, item.y), *newly_fixed)
            if not all(grid.add_fixed(x, y) for x, y in changed):
                continue

            # Recurse to try and solve it
            if grid.solve():
                self.positions = grid.positions
                self.parent = grid.parent
                self.size = grid.size
                return True

        return False


lines = []
with open(sys.argv[1], "r") as f:
    lines = f.readlines()

grid = Grid.with_input(lines)

grid.fill()
grid.init_components()

part1 = grid.get_cost()
print(f"Part 1: {part1}")

if not grid.solve():
    raise Exception("Failed to find solved state!")

print("Found solved state!")

part2 = grid.get_cost()
print(f"Part 2: {part2}")

assert part1 == 7966856582
assert part2 == 8632973240
