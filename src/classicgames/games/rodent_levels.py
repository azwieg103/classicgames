"""Fifty 23x23 pantry levels. Level 1 is the fixed teaching trap."""

from __future__ import annotations

import random

SIZE = 23


def _pad_tutorial() -> list[str]:
    base = [
        "#######",
        "#M..B.#",
        "##.B.C#",
        "####.##",
        "#######",
    ]
    rows = [row + "#" * (SIZE - len(row)) for row in base]
    while len(rows) < SIZE:
        rows.append("#" * SIZE)
    return rows


def _open_cells(grid):
    cells = []
    for r in range(1, SIZE - 1):
        for c in range(1, SIZE - 1):
            if grid[r][c] == ".":
                cells.append((r, c))
    return cells


def _reach(grid, start):
    from collections import deque

    seen = set()
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        if (r, c) in seen:
            continue
        seen.add((r, c))
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            rr, cc = r + dr, c + dc
            if 0 <= rr < SIZE and 0 <= cc < SIZE and grid[rr][cc] != "#" and (rr, cc) not in seen:
                queue.append((rr, cc))
    return seen


def _generate(n: int) -> dict:
    rng = random.Random(4100 + n * 17)
    grid = [["#" for _ in range(SIZE)] for _ in range(SIZE)]
    for r in range(1, SIZE - 1):
        for c in range(1, SIZE - 1):
            grid[r][c] = "."
    ribs = 4 + (n % 5)
    for i in range(ribs):
        if i % 2 == 0:
            r = 3 + (i * 3) % 16
            gap = rng.randint(2, SIZE - 4)
            for c in range(2, SIZE - 2):
                if abs(c - gap) > 1:
                    grid[r][c] = "#"
        else:
            c = 3 + (i * 4) % 16
            gap = rng.randint(2, SIZE - 4)
            for r in range(2, SIZE - 2):
                if abs(r - gap) > 1:
                    grid[r][c] = "#"
    cells = _open_cells(grid)
    rng.shuffle(cells)
    mouse = cells.pop()
    grid[mouse[0]][mouse[1]] = "M"
    cats = 1 + min(6, n // 4)
    for _ in range(cats):
        if not cells:
            break
        r, c = cells.pop()
        grid[r][c] = "C"
    blocks = 16 + min(48, n + 8)
    for _ in range(blocks):
        if not cells:
            break
        r, c = cells.pop()
        grid[r][c] = "B"
    for _ in range(1 + n // 8):
        if not cells:
            break
        r, c = cells.pop()
        grid[r][c] = "Y"
    if n >= 4:
        for _ in range(1 + n // 10):
            if not cells:
                break
            r, c = cells.pop()
            grid[r][c] = "T"
    if n >= 8:
        for _ in range(1 + n // 12):
            if not cells:
                break
            r, c = cells.pop()
            grid[r][c] = "S"
    # Keep cats on the mouse's side of the walls.
    seen = _reach(grid, mouse)
    for r in range(SIZE):
        for c in range(SIZE):
            if grid[r][c] == "C" and (r, c) not in seen:
                grid[r][c] = "."
                for rr, cc in cells:
                    if (rr, cc) in seen and grid[rr][cc] == ".":
                        grid[rr][cc] = "C"
                        break
    if not any(cell == "C" for row in grid for cell in row):
        for dr, dc in ((1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (2, 0)):
            rr, cc = mouse[0] + dr, mouse[1] + dc
            if 0 < rr < SIZE - 1 and 0 < cc < SIZE - 1 and grid[rr][cc] in (".", "B", "Y"):
                grid[rr][cc] = "C"
                break
    names = (
        "Yarn in the hall",
        "Spring the trap",
        "Two hunters",
        "Corner pantry",
        "Full larder",
        "The long rib",
        "Sink in the middle",
        "Night mice",
        "Crate yard",
        "Blue cellar",
    )
    every = max(1, 4 - n // 12)
    return {
        "name": names[(n - 1) % len(names)],
        "cat_every": every,
        "seconds": max(55, 95 - n),
        "rows": ["".join(row) for row in grid],
    }


def build_levels() -> list[dict]:
    levels = [
        {
            "name": "First pocket",
            "cat_every": 99,
            "seconds": 95,
            "rows": _pad_tutorial(),
        }
    ]
    for n in range(1, 50):
        levels.append(_generate(n))
    return levels


LEVELS = build_levels()
