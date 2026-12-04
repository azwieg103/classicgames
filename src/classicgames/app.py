"""Launcher for the six Zwiegnet classic games."""

from __future__ import annotations

import pygame

from .games.minesweeper import Minesweeper
from .games.oz import OzGame
from .games.pinball import Pinball
from .games.rodent import Rodent
from .games.solitaire import Solitaire
from .games.westward import Westward
from .logo import draw_lockup
from .theme import BG, BG_CODE, BORDER, HEIGHT, MUTED, PRIMARY, TEXT, WIDTH, draw_panel, font, init_pygame
from .version import __version__

GAMES = (
    ("pinball", "Cadet Pinball", "Space-cadet style table", Pinball),
    ("minesweeper", "Minesweeper", "Beginner, intermediate, expert", Minesweeper),
    ("solitaire", "Solitaire", "Klondike, draw 1 or 3", Solitaire),
    ("rodent", "Rodent's Revenge", "Push blocks, trap the cats", Rodent),
    ("oz", "Reading Adventures: Oz", "Words, scenes, and a wish", OzGame),
    ("westward", "Westward Trail", "1840s wagon journey", Westward),
)


def make_game(name: str):
    for key, _title, _blurb, cls in GAMES:
        if key == name:
            return cls()
    raise KeyError(name)


class Launcher:
    def __init__(self):
        self.hover = None
        self.icons = {}
        for key, _title, _blurb, cls in GAMES:
            game = cls()
            icon = pygame.Surface((306, 110), pygame.SRCALPHA)
            game.draw_icon(icon, icon.get_rect())
            self.icons[key] = icon

    def cards(self):
        rects = []
        for i, item in enumerate(GAMES):
            col, row = i % 3, i // 3
            rects.append((item, pygame.Rect(40 + col * 350, 210 + row * 240, 330, 220)))
        return rects

    def handle(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "quit"
        if event.type == pygame.KEYDOWN and pygame.K_1 <= event.key <= pygame.K_6:
            return GAMES[event.key - pygame.K_1][0]
        if event.type == pygame.MOUSEMOTION:
            self.hover = None
            for item, rect in self.cards():
                if rect.collidepoint(event.pos):
                    self.hover = item[0]
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for item, rect in self.cards():
                if rect.collidepoint(event.pos):
                    return item[0]
        return None

    def update(self, dt):
        return None

    def draw(self, surf) -> None:
        surf.fill(BG)
        draw_lockup(surf, 36, 28, scale=0.72, subtitle="Classic Games")
        version = font(16).render(f"version {__version__}    GPL-3.0", True, MUTED)
        surf.blit(version, (WIDTH - version.get_width() - 28, 48))
        for item, rect in self.cards():
            key, title, blurb, cls = item
            hot = self.hover == key
            draw_panel(surf, rect, border=PRIMARY if hot else BORDER, width=2)
            surf.blit(self.icons[key], (rect.x + 12, rect.y + 12))
            label = font(22, bold=True).render(title, True, PRIMARY if hot else TEXT)
            note = font(16).render(blurb, True, MUTED)
            surf.blit(label, (rect.x + 16, rect.bottom - 62))
            surf.blit(note, (rect.x + 16, rect.bottom - 34))
        foot = font(16).render("Click a game or press 1–6.  Esc quits.", True, MUTED)
        surf.blit(foot, (40, HEIGHT - 36))


def run(start=None) -> int:
    init_pygame()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    captions = {
        "pinball": "Cadet Pinball",
        "minesweeper": "Minesweeper",
        "solitaire": "Solitaire",
        "rodent": "Rodent's Revenge",
        "oz": "Reading Adventures: Oz",
        "westward": "Westward Trail",
    }
    pygame.display.set_caption(captions.get(start, "Zwiegnet Classic Games"))
    from .logo import draw_mark

    icon = pygame.Surface((64, 64), pygame.SRCALPHA)
    draw_mark(icon, icon.get_rect())
    pygame.display.set_icon(icon)
    clock = pygame.time.Clock()
    standalone = start is not None
    current = make_game(start) if start else Launcher()
    while True:
        dt = clock.tick(60) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return 0
            result = current.handle(event)
            if result == "quit":
                return 0
            if result == "back":
                if standalone:
                    return 0
                current = Launcher()
            elif isinstance(result, str) and result in {item[0] for item in GAMES}:
                current = make_game(result)
        current.update(dt)
        current.draw(screen)
        pygame.display.set_caption(captions.get(getattr(current, "name", ""), "Zwiegnet Classic Games"))
        pygame.display.flip()
