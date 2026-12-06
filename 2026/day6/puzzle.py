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
        grid = Grid()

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


lines = []
with open(sys.argv[1], "r") as f:
    lines = f.readlines()

grid = Grid.with_input(lines)

middle_node = grid.get_middle_node()

print(middle_node)

assert middle_node.value == 256
