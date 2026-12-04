"""Save a frame from each running game into docs/screenshots/."""

from __future__ import annotations

import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

import pygame

from classicgames.games.minesweeper import Minesweeper
from classicgames.games.oz import OzGame
from classicgames.games.pinball import Pinball
from classicgames.games.rodent import Rodent
from classicgames.games.solitaire import Solitaire
from classicgames.games.westward import Westward
from classicgames.theme import HEIGHT, WIDTH, init_pygame

GAMES = (
    ("minesweeper", Minesweeper),
    ("solitaire", Solitaire),
    ("pinball", Pinball),
    ("rodent", Rodent),
    ("oz", OzGame),
    ("westward", Westward),
)


def main() -> None:
    init_pygame()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    out = os.path.join(ROOT, "docs", "screenshots")
    os.makedirs(out, exist_ok=True)
    for name, cls in GAMES:
        game = cls()
        game.prepare_demo()
        game.draw(screen)
        pygame.event.pump()
        path = os.path.join(out, f"{name}.png")
        pygame.image.save(screen, path)
        print(path)
    oz = OzGame(seed=4)
    oz.read_aloud = False
    oz.sound = False
    oz.phase = "title"
    oz.anim = 1.2
    oz.draw(screen)
    pygame.image.save(screen, os.path.join(out, "oz-title.png"))
    oz.start_level("early", seed=4, persist=False)
    oz.phase = "friend"
    oz.draw(screen)
    pygame.image.save(screen, os.path.join(out, "oz-friends.png"))
    oz.choose_friend("dorothy")
    for scene_id, filename in (("kansas", "oz-kansas.png"), ("gate", "oz-emerald.png"), ("poppy", "oz-poppy.png")):
        oz._pose(scene_id)
        oz.anim = 1.6
        oz.draw(screen)
        pygame.image.save(screen, os.path.join(out, filename))
        print(os.path.join(out, filename))


if __name__ == "__main__":
    main()
