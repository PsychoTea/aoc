import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class Vector2:
    x: int
    y: int

    def __add__(self, other) -> Vector2:
        return Vector2(self.x + other.x, self.y + other.y)


class RelativePos:
    target: Node
    offset: Vector2

    def __init__(self, target: Node, offset: Vector2):
        self.target = target
        self.offset = offset

    def __str__(self) -> str:
        return f"Relative({self.target.name}, offset={self.offset})"

    def __repr__(self) -> str:
        return str(self)

    def __eq__(self, value: object) -> bool:
        if isinstance(value, RelativePos):
            return self.target == value.target and self.offset == value.offset

        return False


class BetweenPos:
    targets: tuple[Node, Node]

    def __init__(self, targets: tuple[Node, Node]):
        self.targets = targets

    def __str__(self) -> str:
        return f"Between({self.targets[0].name} - {self.targets[1].name})"

    def __repr__(self) -> str:
        return str(self)

    def __eq__(self, value: object) -> bool:
        if isinstance(value, BetweenPos):
            return self.targets[0] in value.targets and self.targets[1] in value.targets

        return False


class Node:
    all_nodes: list[Node] = []

    name: str
    location: Vector2 | None

    relative: list[RelativePos]
    between: list[BetweenPos]

    def __init__(
        self,
        name: str,
        location: Vector2 | None = None,
        relative_pos: RelativePos | None = None,
        between_pos: BetweenPos | None = None,
    ):
        self.name = name
        self.location = location
        self.relative = []
        self.between = []

        if relative_pos is not None:
            self.relative.append(relative_pos)

        if between_pos is not None:
            self.between.append(between_pos)

    def __str__(self) -> str:
        return f"Node({self.name}, location={self.location}, relative={self.relative}, between={self.between})"

    @classmethod
    def find_node(cls, name: str) -> Node | None:
        return next((x for x in cls.all_nodes if x.name == name), None)

    @classmethod
    def find_or_create_node(
        cls,
        name: str,
        pos: Vector2 | None = None,
        relative_pos: RelativePos | None = None,
        between_pos: BetweenPos | None = None,
    ):
        node = cls.find_node(name)

        if node is not None:
            if pos is not None:
                if node.location is not None:
                    raise Exception(
                        f"Tried to update {node.name} with pos {pos} but it already has {node.location}!"
                    )

                node.location = pos

            if relative_pos is not None:
                node.relative.append(relative_pos)

            if between_pos is not None:
                node.between.append(between_pos)

            return node

        node = cls(name, pos, relative_pos, between_pos)
        cls.all_nodes.append(node)
        return node

    def resolve(self) -> Vector2 | None:
        if self.location is not None:
            return self.location

        for relative in self.relative:
            n_loc = relative.target.resolve()
            if n_loc is None:
                continue

            self.location = n_loc + relative.offset

            return self.location

        for between in self.between:
            n1_loc = between.targets[0].resolve()
            n2_loc = between.targets[1].resolve()

            if n1_loc is None or n2_loc is None:
                continue

            x_mid = (n1_loc.x + n2_loc.x) // 2
            y_mid = (n1_loc.y + n2_loc.y) // 2

            self.location = Vector2(x_mid, y_mid)

            return self.location

        return None


with open(sys.argv[1], "r") as f:
    for line in f.readlines():
        line = line.strip("\n")

        parts = line.split(" ")
        node_name = parts[0]

        if "is at" in line:
            loc_s = parts[-1].split(",")
            loc_x, loc_y = int(loc_s[0]), int(loc_s[1])

            Node.find_or_create_node(node_name, Vector2(loc_x, loc_y))

        if "is" in line and "from" in line:
            from_node_name = parts[-1]
            from_node = Node.find_or_create_node(from_node_name)

            loc_s = parts[2].split(",")
            loc_x, loc_y = int(loc_s[0]), int(loc_s[1])

            relative_pos = RelativePos(from_node, Vector2(loc_x, loc_y))

            Node.find_or_create_node(node_name, relative_pos=relative_pos)

        if "is between" in line:
            node1_name = parts[-3]
            node2_name = parts[-1]

            node1 = Node.find_or_create_node(node1_name)
            node2 = Node.find_or_create_node(node2_name)

            Node.find_or_create_node(node_name, between_pos=BetweenPos((node1, node2)))

print(f"Created {len(Node.all_nodes)} nodes")

shovel = Node.find_node("SHOVEL")

if shovel is None:
    raise Exception("Failed to find shovel!")

print(f"Shovel location: {shovel.resolve()}")
