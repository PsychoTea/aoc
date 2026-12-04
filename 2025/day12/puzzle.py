import sys
# from dataclasses import dataclass
from typing import Dict, List, Tuple, Iterable
import functools 

class Shape:
    all: list["Shape"] = []

    def __init__(self, index: int, grid: Dict[int, Dict[int, bool]]) -> None:
        self.index = index
        self.grid = grid

    @classmethod
    def Create(cls, index: int, grid: Dict[int, Dict[int, bool]]) -> None:
        cls.all.append(Shape(index, grid))

class Tree:
    all: list["Tree"] = []

    def __init__(self, width: int, length: int, quantity: Dict[int, int]) -> None:
        self.width = width
        self.length = length
        self.quantity = quantity

    @classmethod
    def Create(cls, width: int, length: int, quantity: Dict[int, int]) -> None:
        cls.all.append(Tree(width, length, quantity))

# -----------------------------
# Geometry helpers (rotation, normalization)
# -----------------------------

Coord = Tuple[int, int]

@functools.cache 
def grid_to_cells(shape: Shape) -> List[Coord]:
    """Convert the 3x3 dict grid into a list of (x,y) coords where grid[y][x] is True."""
    cells: List[Coord] = []
    for y in range(3):
        for x in range(3):
            if shape.grid[y][x]:
                cells.append((x, y))
    return cells

def normalize(cells: Iterable[Coord]) -> Tuple[Coord, ...]:
    """Shift so min x/y becomes 0,0 and sort for stable dedupe."""
    cells = list(cells)
    minx = min(x for x, _ in cells)
    miny = min(y for _, y in cells)
    norm = sorted((x - minx, y - miny) for x, y in cells)
    return tuple(norm)

def rot90(cells: Iterable[Coord]) -> List[Coord]:
    """Rotate 90 degrees around origin: (x,y) -> (y, -x). Normalization fixes negatives."""
    return [(y, -x) for x, y in cells]

def orientations_4(cells: List[Coord]) -> List[Tuple[Coord, ...]]:
    """Return up to 4 unique rotations of the shape."""
    out: List[Tuple[Coord, ...]] = []
    seen = set()
    cur: List[Coord] = list(cells)
    for _ in range(4):
        n = normalize(cur)
        if n not in seen:
            seen.add(n)
            out.append(n)
        cur = rot90(cur)
    return out

# -----------------------------
# Bitmask placement generation
# -----------------------------

@functools.cache
def placement_mask(W: int, x0: int, y0: int, cells: Tuple[Coord, ...]) -> int:
    """Bit i corresponds to cell index i = y*W + x."""
    m = 0
    for x, y in cells:
        bit = (y0 + y) * W + (x0 + x)
        m |= 1 << bit
    return m

def gen_all_placements(W: int, L: int, shape_cells: List[Coord]) -> List[int]:
    """All placement masks for this shape on a W×L board, considering 4 rotations."""
    masks: List[int] = []
    for ori in orientations_4(shape_cells):
        maxx = max(x for x, _ in ori)
        maxy = max(y for _, y in ori)
        # x0 + maxx <= W-1  => x0 <= W-1-maxx  => range(W-maxx)
        # same for y
        for y0 in range(0, L - maxy):
            for x0 in range(0, W - maxx):
                masks.append(placement_mask(W, x0, y0, ori))
    return masks

# -----------------------------
# The actual "fits?" solver (pure backtracking)
# -----------------------------

def can_fit(W: int, L: int, shape_cells_list: List[List[Coord]], counts: List[int]) -> bool:
    """
    Returns True iff we can place all pieces (given by counts per shape type)
    into W×L without overlap. Empty space is allowed.
    Rotation allowed.
    """
    N = W * L

    # Quick prune: total area cannot exceed board area
    areas = [len(cells) for cells in shape_cells_list]
    total_area = sum(counts[i] * areas[i] for i in range(len(counts)))
    if total_area > N:
        return False

    # Precompute placements per shape type
    placements: List[List[int]] = []
    for i in range(len(shape_cells_list)):
        pm = gen_all_placements(W, L, shape_cells_list[i])
        if counts[i] > 0 and not pm:
            return False  # required a shape that cannot be placed at all
        placements.append(pm)

    # Order shapes by "static difficulty" (fewest placements first)
    order = sorted(range(len(counts)), key=lambda i: len(placements[i]))

    # Copy counts to a mutable list
    remaining = counts[:]

    # Simple recursion. board_mask tracks occupied cells.
    def dfs(board_mask: int) -> bool:
        # done?
        if all(r == 0 for r in remaining):
            return True

        # Choose next shape to place using MRV:
        # among shapes with remaining>0, pick the one with fewest NON-overlapping placements *right now*.
        best_shape = -1
        best_valid: List[int] = []
        best_len = 10**18

        for s in order:
            if remaining[s] <= 0:
                continue
            # filter placements that do not overlap
            valid = [pm for pm in placements[s] if (pm & board_mask) == 0]
            if not valid:
                return False
            if len(valid) < best_len:
                best_len = len(valid)
                best_shape = s
                best_valid = valid
                if best_len == 1:
                    break

        s = best_shape
        remaining[s] -= 1
        for pm in best_valid:
            if (pm & board_mask) != 0:
                continue
            if dfs(board_mask | pm):
                return True
        remaining[s] += 1
        return False

    return dfs(0)

# -----------------------------
# Main: parse + solve
# -----------------------------

def main() -> None:
    with open(sys.argv[1], "r") as f:
        lines = f.readlines()

    # Parse shapes (your format)
    for i in range(6):
        shape_lines = lines[i * 5 : i * 5 + 4]
        shape_lines = [x.strip("\n") for x in shape_lines]

        index = int(shape_lines[0][:1])

        grid: Dict[int, Dict[int, bool]] = {}
        for r, line in enumerate(shape_lines[1:]):
            grid[r] = {}
            for c, ch in enumerate(line):
                grid[r][c] = (ch == "#")

        Shape.Create(index, grid)

    # Parse trees (your format)
    tree_data = lines[30:]
    for tree in tree_data:
        tree = tree.strip("\n")
        if not tree:
            continue
        parts = tree.split(":")
        dims = parts[0].split("x")
        width = int(dims[0])
        length = int(dims[1])

        quantity_arr = parts[1].strip().split()
        if len(quantity_arr) != 6:
            raise ValueError(f"Expected 6 quantities, got {len(quantity_arr)} in line: {tree}")

        quantity: Dict[int, int] = {}
        for i, qty in enumerate(quantity_arr):
            quantity[i] = int(qty)  # IMPORTANT: int, not str

        Tree.Create(width, length, quantity)

    # Build shape cell lists in index order 0..5
    shapes_by_index = sorted(Shape.all, key=lambda s: s.index)
    shape_cells_list = [grid_to_cells(s) for s in shapes_by_index]

    # Solve each tree
    total = 0
    for i, t in enumerate(Tree.all):
        counts = [t.quantity[i] for i in range(6)]
        ok = can_fit(t.width, t.length, shape_cells_list, counts)
        print(f"[{i + 1} / {len(Tree.all)}] {t.width}x{t.length}: {'FIT' if ok else 'NO FIT'}")

        if ok:
            total += 1
    
    print(f"Answer: {total}")


if __name__ == "__main__":
    main()
