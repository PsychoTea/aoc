import math
from collections.abc import Callable
import itertools
from enum import Enum
import sys


class FuncType(Enum):
    APPEND = "Append"
    MULTIPLY = "Multiply"
    DIVIDE = "Divide"
    REPLACE = "Replace"
    OCTAL = "Octal"
    BACKSPACE = "Backspace"


class Microwave:
    value: int
    limit: int

    def __init__(self, limit: int = -1, microwave: Microwave | None = None):
        if microwave is not None:
            self.value = microwave.value
            self.limit = microwave.limit
            return

        self.value = 0
        self.limit = limit

    def _set_value(self, value: int) -> bool:
        if self.limit >= 0 and value > self.limit:
            return False

        self.value = value
        return True

    def reset(self) -> None:
        self.value = 0

    def append(self, value: int) -> bool:
        return self._set_value((self.value * 10) + value)

    def multiply(self, value: int) -> bool:
        return self._set_value(self.value * value)

    def divide(self, value: int) -> bool:
        return self._set_value(self.value // value)

    def replace(self, v1: int, v2: int) -> bool:
        new_value = int(str(self.value).replace(str(v1), str(v2)))
        return self._set_value(new_value)

    def octal(self) -> bool:
        o = oct(self.value)
        return self._set_value(int(o[2:]))

    def backspace(self) -> bool:
        return self._set_value(self.value // 10)


class FuncWrapper:
    """Simple wrapper around the operation's `Callable` with a name field."""

    call: Callable | None = None
    name: str

    def __init__(self, type: FuncType, values: list[int] | None = None):
        self.name = f"{type.value}"

        if values is None:
            values = []

        if values:
            self.name += f": {[str(x) for x in values]}"

        match type:
            case FuncType.APPEND:
                self.call = lambda m: m.append(*values)

            case FuncType.MULTIPLY:
                self.call = lambda m: m.multiply(*values)

            case FuncType.DIVIDE:
                self.call = lambda m: m.divide(*values)

            case FuncType.REPLACE:
                self.call = lambda m: m.replace(*values)

            case FuncType.OCTAL:
                self.call = lambda m: m.octal()

            case FuncType.BACKSPACE:
                self.call = lambda m: m.backspace()

        assert self.call is not None

    def __repr__(self) -> str:
        return self.name

    def execute(self, microwave: Microwave) -> bool:
        assert self.call is not None

        return self.call(microwave)


class Driver:
    operations: list[FuncWrapper]

    def __init__(self, operations: str):
        self.operations = []

        # Parse input operations
        for op in operations.split(" "):
            op = op.strip("[]")

            if "*" in op:
                value = int(op[1:])
                self.operations.append(FuncWrapper(FuncType.MULTIPLY, [value]))
                continue

            if "/" in op:
                value = int(op[1:])
                self.operations.append(FuncWrapper(FuncType.DIVIDE, [value]))
                continue

            if "->" in op:
                sides = op.split("->")
                params = [int(x) for x in sides]
                self.operations.append(FuncWrapper(FuncType.REPLACE, params))
                continue

            if op == "oct":
                self.operations.append(FuncWrapper(FuncType.OCTAL))
                continue

            if op == "bksp":
                self.operations.append(FuncWrapper(FuncType.BACKSPACE))
                continue

            value = int(op)
            self.operations.append(FuncWrapper(FuncType.APPEND, [value]))

    def find_with_max_ops(self, max_ops: int) -> int:
        results: dict[int, list[str] | None] = {}

        m = Microwave()

        results[0] = None

        for length in range(1, max_ops + 1):
            for ops in itertools.product(self.operations, repeat=length):
                m.reset()

                for op in ops:
                    op.execute(m)

                if m.value not in results:
                    results[m.value] = [op.name for op in ops]

        return sum(results.keys())

    def _process(self, results: set[int], microwave: Microwave) -> list[Microwave]:
        children: list[Microwave] = []

        for op in self.operations:
            m = Microwave(microwave=microwave)

            success = op.execute(m)

            if success == False:
                continue

            if m.value in results:
                continue

            results.add(m.value)

            children.append(m)

        return children

    def find_with_limit(self, limit: int) -> int:
        # Perform a depth first search, saving each state we reach,
        # and breaking if we find a state we already explored

        results: set[int] = set()

        results.add(0)

        m = Microwave(limit=limit)

        stack = [m]

        while stack:
            item = stack.pop()

            stack.extend(self._process(results, item))

        return sum(results)


operations = ""
with open(sys.argv[1], "r") as f:
    operations = f.read()

print(f"ops: '{operations}'")

driver = Driver(operations)

part1 = driver.find_with_max_ops(3)
print(f"part 1: {part1}")

part2 = driver.find_with_limit(9999)
print(f"part 2: {part2}")

assert part1 == 22560 or part1 == 4268
assert part2 == 35332647 or part2 == 38494475
