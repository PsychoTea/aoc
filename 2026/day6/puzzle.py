import sys
from collections import deque
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Vector2:
    x: int
    y: int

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
                raise Exception(f"Invalid rotation {rot}!")


class Node:
    value: int
    nodes: set[Node]

    def __init__(self, value: int):
        self.value = value
        self.nodes = set()

    def __str__(self) -> str:
        return f"Node(value={self.value}, ({[x.value for x in self.nodes]}))"

    def __repr__(self) -> str:
        return str(self)

    def add_connection(self, node: Node):
        self.nodes.add(node)

    @staticmethod
    def connect_nodes(n1: Node, n2: Node):
        n1.add_connection(n2)
        n2.add_connection(n1)


class Grid:
    all_nodes: dict[int, Node]

    def __init__(self):
        self.all_nodes = {}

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
        if value not in self.all_nodes:
            return None

        return self.all_nodes[value]

    def find_or_create_node(self, value: int) -> Node:
        node = self.find_node(value)
        if node is not None:
            return node

        n = Node(value)
        self.all_nodes[value] = n
        return n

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

    # Search for length of path between two nodes with BFS
    def find_with_node(self, start: Node, end: Node) -> int | None:
        distances = self.bfs_distances(start)

        return distances.get(end)

    # Search for nodes which are `max_distance` apart with BFS
    def find_with_distance(self, start: Node, max_distance: int) -> list[Node]:
        distances = self.bfs_distances(start)

        return [x for x in distances if distances[x] == max_distance]

    def get_size(self) -> int:
        return math.isqrt(len(self.all_nodes))

    def get_corners(self) -> list[Node]:
        return [x for x in self.all_nodes.values() if len(x.nodes) == 2]

    def get_middle_node(self) -> Node:
        grid_size = self.get_size()

        search_nodes = {}
        for corner in self.get_corners():
            # For any grid with size N, the middle will always be N-1 links away from the corners
            distances = self.find_with_distance(corner, grid_size - 1)

            for node in distances:
                if node not in search_nodes:
                    search_nodes[node] = 1
                else:
                    search_nodes[node] += 1

        # Middle node will be the one which is most commonly found
        return max(search_nodes, key=lambda node: search_nodes[node])


class OrderedGrid(Grid):
    side_length: int
    distancesA: dict[Node, int]
    distancesB: dict[Node, int]

    def __init__(self, grid: Grid):
        super().__init__()
        self.all_nodes = grid.all_nodes

        corners = self.get_corners()

        self.side_length = self.get_size() - 1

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
        anchors = []

        for value, wanted in known_locs.items():
            node = self.find_node(value)

            if node is None:
                raise ValueError(f"Node {value} not found!")

            anchors.append((self.coords_for_node(node), wanted))

        first_local, first_wanted = anchors[0]

        for flip in (False, True):
            for rot in (0, 90, 180, 270):
                offset = first_wanted - first_local.apply_rot(rot, flip)

                if all(
                    local.apply_rot(rot, flip) + offset == wanted
                    for local, wanted in anchors[1:]
                ):
                    return rot, flip, offset

        raise Exception("Failed to find valid orientation!")

    def get_node_location(self, known_locs: dict[int, Vector2], target: int) -> Vector2:
        rot, flip, offset = self.determine_rotation(known_locs)

        target_node = self.find_node(target)

        if target_node is None:
            raise Exception(f"Unable to find node {target}!")

        coords_target = self.coords_for_node(target_node)
        return coords_target.apply_rot(rot, flip) + offset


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

coords_target_r = ordered_grid.get_node_location(LOCS, 2026)

print(f"part 2: {coords_target_r}")

assert coords_target_r == Vector2(36, 57)
