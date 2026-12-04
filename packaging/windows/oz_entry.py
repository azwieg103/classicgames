"""Windows entry point for oz.exe. Typing oz starts the reading game."""

import sys

from classicgames.__main__ import main

if __name__ == "__main__":
    sys.exit(main(["oz", *sys.argv[1:]]))
