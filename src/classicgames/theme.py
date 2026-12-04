"""Zwiegnet colors, fonts, and shared widgets.

Palette taken from the Zwiegnet site identity: near-black canvas, mint
primary, and the arch-mark green. Fonts prefer DejaVu / Liberation / Arial
so the same screens render on AlmaLinux and Windows.
"""

from __future__ import annotations

import os

import pygame

BG = (13, 17, 23)
BG_CODE = (22, 27, 34)
TEXT = (201, 209, 217)
MUTED = (139, 148, 158)
BORDER = (48, 54, 61)
PRIMARY = (0, 255, 157)
PRIMARY_DARK = (0, 204, 122)
ACCENT = (15, 140, 148)
INK = (17, 17, 17)
MARK_GREEN = (0, 196, 78)
DANGER = (255, 107, 107)
GOLD = (240, 201, 80)
WHITE = (245, 245, 245)
CREAM = (250, 246, 236)
RED_SUIT = (196, 42, 58)
BLACK_SUIT = (28, 32, 38)

WIDTH = 1100
HEIGHT = 760
CHROME_H = 68

_FONTS: dict[tuple, pygame.font.Font] = {}

_REGULAR = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/gnu-free/FreeSans.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
    "C:/Windows/Fonts/segoeui.ttf",
    "C:/Windows/Fonts/arial.ttf",
)
_BOLD = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/gnu-free/FreeSansBold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
    "C:/Windows/Fonts/segoeuib.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
)
_MONO = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/dejavu-sans-mono-fonts/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "C:/Windows/Fonts/consola.ttf",
    "C:/Windows/Fonts/cour.ttf",
)


def init_pygame() -> None:
    """Init display and font only. Audio is left off so headless runs stay quiet."""
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    if not pygame.display.get_init():
        pygame.display.init()
    if not pygame.font.get_init():
        pygame.font.init()


def font(size: int, bold: bool = False, mono: bool = False) -> pygame.font.Font:
    key = (size, bold, mono)
    cached = _FONTS.get(key)
    if cached is not None:
        return cached
    paths = _MONO if mono else (_BOLD if bold else _REGULAR)
    for path in paths:
        if os.path.isfile(path):
            face = pygame.font.Font(path, size)
            _FONTS[key] = face
            return face
    family = "dejavusansmono,consolas,courier" if mono else "dejavusans,freesans,arial,segoeui"
    face = pygame.font.SysFont(family, size, bold=bold)
    _FONTS[key] = face
    return face


def draw_panel(surf, rect, fill=BG_CODE, border=BORDER, radius=12, width=1) -> None:
    rect = pygame.Rect(rect)
    pygame.draw.rect(surf, fill, rect, border_radius=radius)
    if width:
        pygame.draw.rect(surf, border, rect, width, border_radius=radius)


class Button:
    def __init__(self, rect, label, key=None):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.key = key
        self.hover = False

    def hit(self, pos) -> bool:
        return self.rect.collidepoint(pos)

    def handle(self, event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.hit(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.hit(event.pos):
            return True
        elif event.type == pygame.KEYDOWN and self.key is not None and event.key == self.key:
            return True
        return False

    def draw(self, surf, fnt=None, accent=False) -> None:
        fnt = fnt or font(18, bold=True)
        hot = self.hover or accent
        bg = PRIMARY if hot else BG_CODE
        fg = INK if hot else TEXT
        edge = PRIMARY if self.hover else BORDER
        pygame.draw.rect(surf, bg, self.rect, border_radius=8)
        pygame.draw.rect(surf, edge, self.rect, 2, border_radius=8)
        text = fnt.render(self.label, True, fg)
        surf.blit(text, text.get_rect(center=self.rect.center))


def draw_chrome(surf, title: str, hint: str = "Esc  back to menu") -> None:
    from .logo import draw_mark

    width = surf.get_width()
    pygame.draw.rect(surf, BG, (0, 0, width, CHROME_H))
    pygame.draw.line(surf, PRIMARY, (0, 1), (width, 1), 3)
    pygame.draw.line(surf, BORDER, (0, CHROME_H - 1), (width, CHROME_H - 1), 1)
    mark = pygame.Surface((84, 48), pygame.SRCALPHA)
    draw_mark(mark, mark.get_rect())
    surf.blit(mark, (14, 10))
    hint_s = font(16).render(hint, True, MUTED)
    hint_x = width - hint_s.get_width() - 18
    max_title = max(80, hint_x - 120)
    size = 26
    label = font(size, bold=True).render(title, True, PRIMARY)
    while label.get_width() > max_title and size > 14:
        size -= 2
        label = font(size, bold=True).render(title, True, PRIMARY)
    surf.blit(label, (108, 18 + (26 - size) // 2))
    surf.blit(hint_s, (hint_x, 24))
