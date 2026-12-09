from dataclasses import dataclass
from fractions import Fraction
import sys


@dataclass(frozen=True)
class Vector2:
    x: int
    y: int


@dataclass(frozen=True)
class Term:
    node_name: str
    coefficient: int


@dataclass(frozen=True)
class Equation:
    terms: tuple[Term, ...]
    result: Vector2


@dataclass
class Row:
    coefficients: dict[str, Fraction]
    x: Fraction
    y: Fraction

    @classmethod
    def from_equation(cls, equation: Equation) -> "Row":
        coefficients: dict[str, Fraction] = {}
        for term in equation.terms:
            name = term.node_name
            coefficients[name] = coefficients.get(name, Fraction(0)) + term.coefficient

        return cls(
            coefficients,
            Fraction(equation.result.x),
            Fraction(equation.result.y),
        )

    def eliminate(self, pivot: "Row", name: str) -> None:
        coefficient = self.coefficients.pop(name, Fraction(0))
        if coefficient == 0:
            return

        factor = coefficient / pivot.coefficients[name]

        for other, value in pivot.coefficients.items():
            if other == name:
                continue
            new_value = self.coefficients.get(other, Fraction(0)) - factor * value
            if new_value:
                self.coefficients[other] = new_value
            else:
                self.coefficients.pop(other, None)

        self.x -= factor * pivot.x
        self.y -= factor * pivot.y


def parse_vector(text: str) -> Vector2:
    x, y = text.split(",")
    return Vector2(int(x), int(y))


def parse_equation(line: str) -> Equation:
    parts = line.split()
    node_name = parts[0]

    if parts[2] == "at":
        return Equation((Term(node_name, 1),), parse_vector(parts[-1]))

    if parts[2] == "between":
        return Equation(
            (Term(node_name, 2), Term(parts[-3], -1), Term(parts[-1], -1)),
            Vector2(0, 0),
        )

    if parts[-2] == "from":
        return Equation(
            (Term(node_name, 1), Term(parts[-1], -1)),
            parse_vector(parts[2]),
        )

    raise ValueError(f"Unrecognized instruction: {line}")


def solve(equations: list[Equation], target: str) -> tuple[Fraction, Fraction]:
    rows = [Row.from_equation(equation) for equation in equations]
    names = sorted(
        {name for row in rows for name in row.coefficients if name != target}
    )
    unused = set(range(len(rows)))

    for name in names:
        candidates = [i for i in unused if rows[i].coefficients.get(name)]
        if not candidates:
            continue

        pivot_index = min(candidates, key=lambda i: len(rows[i].coefficients))
        unused.remove(pivot_index)
        pivot = rows[pivot_index]

        for i, row in enumerate(rows):
            if i != pivot_index:
                row.eliminate(pivot, name)

    target_rows = [row for row in rows if set(row.coefficients) == {target}]
    if len(target_rows) != 1:
        raise ValueError(f"{target} does not have one clear location")

    row = target_rows[0]
    coefficient = row.coefficients[target]
    return row.x / coefficient, row.y / coefficient


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as file:
        equations = [parse_equation(line) for line in file if line.strip()]

    x, y = solve(equations, "X")
    print(x, y)
