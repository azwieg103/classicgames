"""Launch Zwiegnet Classic Games.

    classicgames                 open the launcher
    classicgames oz              open the reading game directly
    classicgames pinball         open one game
    oz                           same as classicgames oz
"""

from __future__ import annotations

import sys

from .version import __version__

GAME_IDS = ("pinball", "minesweeper", "solitaire", "rodent", "oz", "westward")

HELP = f"""Zwiegnet Classic Games {__version__}

Usage:
  classicgames                 Launcher for all six games
  classicgames <game>          Open one game
  oz                           Open the Wizard of Oz reading game

Games:
  pinball       Cadet Pinball, a space-cadet style table
  minesweeper   Beginner, intermediate, and expert fields
  solitaire     Klondike, draw 1 or draw 3
  rodent        Push blocks, trap cats, collect cheese
  oz            Reading and word games from Baum's 1900 book
  westward      Westward Trail, an 1840s wagon journey

Keys:
  Esc           Leave a game, or quit when a game was launched directly
"""


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] in ("-h", "--help", "help"):
        print(HELP)
        return 0
    if args and args[0] in ("-V", "--version"):
        print(__version__)
        return 0
    start = None
    if args:
        name = args[0].lower()
        aliases = {"cadet": "pinball", "mines": "minesweeper", "klondike": "solitaire",
                   "trail": "westward", "westwardtrail": "westward"}
        name = aliases.get(name, name)
        if name not in GAME_IDS:
            print(HELP, file=sys.stderr)
            print(f"Unknown game: {args[0]}", file=sys.stderr)
            return 2
        start = name
    from .app import run

    return run(start)


if __name__ == "__main__":
    raise SystemExit(main())
