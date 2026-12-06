import sys
import itertools
from collections import deque


class Node:
    value: int
    nodes: list[Node]

    def __init__(self, value: int):
        self.value = value
        self.nodes = []

    def __str__(self) -> str:
        return f"Node(value={self.value}, ({[x.value for x in self.nodes]}))"

    def __repr__(self) -> str:
        return str(self)

    def add_connection(self, node: Node):
        if node in self.nodes:
            raise Exception("Node already found in nodes list!")

        self.nodes.append(node)

    @staticmethod
    def connect_nodes(n1: Node, n2: Node):
        n1.add_connection(n2)
        n2.add_connection(n1)


class Grid:
    all_nodes: list[Node]

    def __init__(self):
        self.all_nodes = []

    @classmethod
    def with_input(cls, lines: list[str]) -> Grid:
        grid = cls()

        # Create new nodes and connect them together
        for line in lines:
            line = line.strip("\n")

            value, conns = line.split("-")

            value_node = grid.find_or_create_node(int(value))

            for item in conns.split(","):
                conn_node = grid.find_or_create_node(int(item))

                Node.connect_nodes(value_node, conn_node)

        return grid

    def find_node(self, value: int) -> Node | None:
        return next(iter([x for x in self.all_nodes if x.value == value]), None)

    def find_or_create_node(self, value: int) -> Node:
        node = self.find_node(value)
        if node is not None:
            return node

        n = Node(value)
        self.all_nodes.append(n)
        return n

    def find_with_value(self, value: int) -> Node:
        return [x for x in self.all_nodes if x.value == value][0]

    # Search for length of path between two nodes with BFS
    def find_with_node(self, start: Node, end: Node) -> int | None:
        queue = deque([(start, 0)])
        seen = {start}

        while queue:
            node, distance = queue.popleft()

            if node == end:
                return distance

            for neighbour in node.nodes:
                if neighbour not in seen:
                    seen.add(neighbour)
                    queue.append((neighbour, distance + 1))

        return None

    # Search for nodes which are `max_distance` apart with BFS
    def find_with_distance(self, start: Node, max_distance: int) -> list[Node]:
        distances = {start: 0}
        queue = deque([start])

        while queue:
            node = queue.popleft()
            distance = distances[node]

            if distance >= max_distance:
                continue

            for neighbour in node.nodes:
                if neighbour not in distances:
                    distances[neighbour] = distance + 1
                    queue.append(neighbour)

        return [x for x in distances if distances[x] == max_distance]

    def bfs_distances(self, start: Node) -> dict[Node, int]:
        distances = {start: 0}
        queue = deque([start])

        while queue:
            node = queue.popleft()
            distance = distances[node]

            for neighbour in node.nodes:
                if neighbour not in distances:
                    distances[neighbour] = distance + 1
                    queue.append(neighbour)

        return distances

    def find_grid_size(self) -> int:
        corners = self.get_corners()
        min_corner_distance = -1

        for n1, n2 in itertools.permutations(corners, 2):
            dist = self.find_with_node(n1, n2)

            if dist is None:
                continue

            if min_corner_distance == -1 or dist < min_corner_distance:
                min_corner_distance = dist

        if min_corner_distance == -1:
            return -1

        # Grid size will be `min_corner_distance + 1`
        return min_corner_distance + 1

    def get_corners(self) -> list[Node]:
        return [x for x in self.all_nodes if len(x.nodes) == 2]

    def get_middle_node(self) -> Node:
        grid_size = self.find_grid_size()

        search_nodes = {}
        for corner in self.get_corners():
            # For any grid with size N, the middle will always be N-1 links apart
            distances = self.find_with_distance(corner, grid_size - 1)

            for node in distances:
                if node not in search_nodes:
                    search_nodes[node] = 1
                else:
                    search_nodes[node] += 1

        # Middle node will be one which is most commonly found
        return sorted(search_nodes, key=lambda x: search_nodes[x], reverse=True)[0]


class Vector2:
    x: int
    y: int

    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y

    def __str__(self) -> str:
        return f"Vector2({self.x}, {self.y})"

    def __repr__(self) -> str:
        return str(self)

    def __eq__(self, value: object) -> bool:
        if isinstance(value, Vector2):
            return self.x == value.x and self.y == value.y

        return False

    def __add__(self, other: Vector2) -> Vector2:
        return Vector2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Vector2) -> Vector2:
        return Vector2(self.x - other.x, self.y - other.y)

    def apply_rot(self, rot: int, flip: bool) -> Vector2:
        x, y = self.x, self.y

        if flip:
            x = -x

        match rot:
            case 0:
                return Vector2(x, y)
            case 90:
                return Vector2(-y, x)
            case 180:
                return Vector2(-x, -y)
            case 270:
                return Vector2(y, -x)
            case _:
                raise Exception("Fuck")


class OrderedGrid:
    grid: Grid
    distancesA: dict[Node, int]
    distasncesB: dict[Node, int]
    side_length: int

    def __init__(self, grid: Grid):
        self.grid = grid

        corners = self.grid.get_corners()

        self.side_length = self.grid.find_grid_size() - 1

        cornerA = corners[0]
        self.distancesA = grid.bfs_distances(cornerA)

        cornerB = [
            x
            for x in self.distancesA
            if x in corners and self.distancesA[x] == self.side_length
        ][0]

        self.distancesB = grid.bfs_distances(cornerB)

    def coords_for_node(self, node: Node) -> Vector2:
        x = (self.distancesA[node] - self.distancesB[node] + self.side_length) // 2
        y = self.distancesA[node] - x

        return Vector2(x, y)

    def determine_rotation(
        self, known_locs: dict[int, Vector2]
    ) -> tuple[int, bool, Vector2]:
        node1 = self.grid.find_node(1)
        node2 = self.grid.find_node(2)
        node3 = self.grid.find_node(3)

        if node1 is None or node2 is None or node3 is None:
            raise Exception("Node is None!")

        coords1 = self.coords_for_node(node1)
        coords2 = self.coords_for_node(node2)
        coords3 = self.coords_for_node(node3)

        win_rot = 0
        win_flip = False
        win_offset = Vector2(0, 0)

        for flip in [False, True]:
            for rot in [0, 90, 180, 270]:
                coords1_r = coords1.apply_rot(rot, flip)
                coords2_r = coords2.apply_rot(rot, flip)
                coords3_r = coords3.apply_rot(rot, flip)

                offset = known_locs[1] - coords1_r

                if (coords2_r + offset) == known_locs[2] and (
                    coords3_r + offset
                ) == known_locs[3]:
                    return (rot, flip, offset)

        raise Exception("Failed to find valid orientation!")


lines = []
with open(sys.argv[1], "r") as f:
    lines = f.readlines()

grid = Grid.with_input(lines)

# part 1
middle_node = grid.get_middle_node()
print(f"part 1: {middle_node}")

assert middle_node.value == 256 or middle_node.value == 6

# part 2
LOCS = {1: Vector2(47, 30), 2: Vector2(29, 59), 3: Vector2(56, 35)}

ordered_grid = OrderedGrid(grid)

rot, flip, offset = ordered_grid.determine_rotation(LOCS)

target_node = grid.find_node(2026)

if target_node is None:
    raise Exception("Unable to find 2026 node!")

coords_target = ordered_grid.coords_for_node(target_node)
coords_target_r = coords_target.apply_rot(rot, flip)
coords_target_r += offset

print(f"part2: {coords_target_r}")

assert coords_target_r == Vector2(36, 57)
