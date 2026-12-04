"""Windows entry point. The executable name selects the game."""

import sys
from pathlib import Path

from classicgames.__main__ import main

BY_NAME = {
    "minesweeper": "minesweeper",
    "solitaire": "solitaire",
    "pinball": "pinball",
    "rodent": "rodent",
    "oz": "oz",
    "westward": "westward",
}


if __name__ == "__main__":
    stem = Path(sys.executable if getattr(sys, "frozen", False) else sys.argv[0]).stem.lower()
    game = BY_NAME.get(stem)
    if game:
        raise SystemExit(main([game, *sys.argv[1:]]))
    raise SystemExit(main())
