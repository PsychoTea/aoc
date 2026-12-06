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

    def reset(self) -> None:
        self.value = 0

    def append(self, value: int) -> bool:
        new_value = (self.value * 10) + value

        if self.limit >= 0 and new_value > self.limit:
            return False

        self.value = new_value
        return True

    def multiply(self, value: int) -> bool:
        new_value = self.value * value

        if self.limit >= 0 and new_value > self.limit:
            return False

        self.value = new_value
        return True

    def divide(self, value: int) -> bool:
        new_value = math.floor(self.value / value)

        if self.limit >= 0 and new_value > self.limit:
            return False

        self.value = new_value
        return True

    def replace(self, v1: int, v2: int) -> bool:
        new_value = int(str(self.value).replace(str(v1), str(v2)))

        if self.limit >= 0 and new_value > self.limit:
            return False

        self.value = new_value
        return True

    def octal(self) -> bool:
        o = oct(self.value)
        new_value = int(o[2:])

        if self.limit >= 0 and new_value > self.limit:
            return False

        self.value = new_value
        return True

    def backspace(self) -> bool:
        new_value = math.floor(self.value / 10)

        if self.limit >= 0 and new_value > self.limit:
            return False

        self.value = new_value
        return True


class FuncWrapper:
    call: Callable | None = None
    name: str

    def __init__(self, type: FuncType, values: list[int]):
        self.name = f"{type.value}"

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

        for op in operations.split(" "):
            op = op.replace("[", "").replace("]", "")

            if "*" in op:
                value = int(op[1:])
                w = FuncWrapper(FuncType.MULTIPLY, [value])
                self.operations.append(w)
                continue

            if "/" in op:
                value = int(op[1:])
                w = FuncWrapper(FuncType.DIVIDE, [value])
                self.operations.append(w)
                continue

            if "->" in op:
                sides = op.split("->")
                w = FuncWrapper(FuncType.REPLACE, [int(x) for x in sides])
                self.operations.append(w)
                continue

            if op == "oct":
                self.operations.append(FuncWrapper(FuncType.OCTAL, []))
                continue

            if op == "bksp":
                self.operations.append(FuncWrapper(FuncType.BACKSPACE, []))
                continue

            value = int(op)
            w = FuncWrapper(FuncType.APPEND, [value])
            self.operations.append(w)

    def find_max_3(self) -> int:
        results: dict[int, list[str] | None] = {}

        m = Microwave()

        results[0] = None

        for op1 in self.operations:
            m.reset()

            op1.execute(m)

            if m.value not in results:
                results[m.value] = [op1.name]

        for op1, op2 in itertools.product(self.operations, repeat=2):
            m.reset()

            op1.execute(m)
            op2.execute(m)

            if m.value not in results:
                results[m.value] = [op1.name, op2.name]

        for op1, op2, op3 in itertools.product(self.operations, repeat=3):
            m.reset()

            op1.execute(m)
            op2.execute(m)
            op3.execute(m)

            if m.value not in results:
                results[m.value] = [op1.name, op2.name, op3.name]

        return sum(results.keys())

    def process(self, results: set[int], microwave: Microwave) -> list[Microwave]:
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

    def find_unlimited(self, limit: int) -> int:
        # Perform a depth first search, saving each state we reach,
        # and breaking if we find a state we already explored

        results: set[int] = set()

        results.add(0)

        m = Microwave(limit=limit)

        stack = [m]

        while stack:
            item = stack.pop()

            stack.extend(self.process(results, item))

        return sum(results)


operations = ""
with open(sys.argv[1], "r") as f:
    operations = f.read()

print(f"ops: '{operations}'")

driver = Driver(operations)

part1 = driver.find_max_3()

print(f"part 1: {part1}")
assert part1 == 22560 or part1 == 4268

part2 = driver.find_unlimited(9999)
print(f"part 2: {part2}")

assert part2 == 35332647 or part2 == 38494475
