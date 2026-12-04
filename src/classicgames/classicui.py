"""Shared drawing for the classic desktop look: beveled panels and LED digits.

These are original drawings in the style of early Windows and DOS games.
"""

from __future__ import annotations

import math

import pygame

GRAY = (192, 192, 192)
GRAY_DARK = (128, 128, 128)
GRAY_DARKER = (64, 64, 64)
GRAY_LIGHT = (223, 223, 223)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LED_RED = (255, 32, 32)
LED_DIM = (72, 8, 8)

# Segments: a top, b upper-right, c lower-right, d bottom, e lower-left, f upper-left, g middle.
_SEGS = {
    "0": "abcedf",
    "1": "bc",
    "2": "abged",
    "3": "abgcd",
    "4": "fgbc",
    "5": "afgcd",
    "6": "afgcde",
    "7": "abc",
    "8": "abcdefg",
    "9": "abfgcd",
    "-": "g",
}


def bevel(surf, rect, raised=True, fill=GRAY, width=2) -> None:
    rect = pygame.Rect(rect)
    pygame.draw.rect(surf, fill, rect)
    light, dark = (WHITE, GRAY_DARK) if raised else (GRAY_DARK, WHITE)
    pygame.draw.line(surf, light, rect.topleft, (rect.right - 1, rect.top), width)
    pygame.draw.line(surf, light, rect.topleft, (rect.left, rect.bottom - 1), width)
    pygame.draw.line(surf, dark, (rect.left, rect.bottom - 1), (rect.right - 1, rect.bottom - 1), width)
    pygame.draw.line(surf, dark, (rect.right - 1, rect.top), (rect.right - 1, rect.bottom - 1), width)


def led_digit(surf, digit, x, y, w=16, h=28) -> None:
    on = _SEGS.get(digit, "")
    t = max(2, w // 6)
    parts = {
        "a": pygame.Rect(x + t, y, w - 2 * t, t),
        "b": pygame.Rect(x + w - t, y + t, t, h // 2 - t),
        "c": pygame.Rect(x + w - t, y + h // 2, t, h // 2 - t),
        "d": pygame.Rect(x + t, y + h - t, w - 2 * t, t),
        "e": pygame.Rect(x, y + h // 2, t, h // 2 - t),
        "f": pygame.Rect(x, y + t, t, h // 2 - t),
        "g": pygame.Rect(x + t, y + h // 2 - t // 2, w - 2 * t, t),
    }
    for name, piece in parts.items():
        pygame.draw.rect(surf, LED_RED if name in on else LED_DIM, piece)


def led_number(surf, text, x, y, digits=3) -> None:
    text = text[-digits:].rjust(digits)
    box = pygame.Rect(x, y, digits * 22 + 8, 40)
    pygame.draw.rect(surf, BLACK, box)
    bevel(surf, box.inflate(4, 4), raised=False, fill=BLACK)
    pygame.draw.rect(surf, BLACK, box)
    for i, ch in enumerate(text):
        led_digit(surf, ch, box.x + 6 + i * 22, box.y + 6)


class MenuBar:
    """Classic menu bar. Items are real buttons, not painted labels.

    ``spec`` is a list of (menu_title, [(item_id, label), ...]).
    A label of None is a separator. ``checked`` is a set of item ids
    drawn with a mark.
    """

    HEIGHT = 28

    def __init__(self, spec):
        self.spec = spec
        self.open = None
        self.title_rects = []
        self.item_rects = []
        self.modal = None
        self.modal_hits = []

    def open_modal(self, title, rows) -> None:
        self.open = None
        self.modal = {"title": title, "rows": rows}
        self.modal_hits = []

    def close_modal(self) -> None:
        self.modal = None
        self.modal_hits = []

    def handle(self, event):
        """Return an item id, 'menu' if the click was consumed, or None."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.modal:
            for rect, ident in self.modal_hits:
                if ident and rect.collidepoint(event.pos):
                    if ident == "close":
                        self.close_modal()
                    return ident
            return "menu"
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if self.modal:
                self.close_modal()
                return "menu"
            if self.open is not None:
                self.open = None
                return "menu"
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return None
        for index, rect in enumerate(self.title_rects):
            if rect.collidepoint(event.pos):
                self.open = None if self.open == index else index
                return "menu"
        if self.open is not None:
            for rect, ident in self.item_rects:
                if ident and rect.collidepoint(event.pos):
                    self.open = None
                    return ident
            self.open = None
            return "menu"
        return None

    def draw(self, surf, checked=()) -> None:
        from .theme import font

        checked = set(checked)
        bar = pygame.Rect(0, 0, surf.get_width(), self.HEIGHT)
        bevel(surf, bar, fill=GRAY)
        face = font(16)
        self.title_rects = []
        x = 6
        for index, (title, _items) in enumerate(self.spec):
            img = face.render(title, True, BLACK)
            rect = pygame.Rect(x, 2, img.get_width() + 16, self.HEIGHT - 4)
            if self.open == index:
                bevel(surf, rect, raised=False, fill=GRAY)
            surf.blit(img, (rect.x + 8, 5))
            self.title_rects.append(rect)
            x = rect.right + 4
        self.item_rects = []
        if self.open is not None and 0 <= self.open < len(self.spec):
            _title, items = self.spec[self.open]
            anchor = self.title_rects[self.open]
            width = 280
            height = 8
            prepared = []
            for ident, label in items:
                prepared.append((ident, label, 8 if label is None else 26))
                height += prepared[-1][2]
            panel = pygame.Rect(anchor.x, self.HEIGHT, width, height)
            if panel.right > surf.get_width() - 4:
                panel.right = surf.get_width() - 4
            bevel(surf, panel, fill=GRAY)
            y = panel.y + 4
            for ident, label, row_h in prepared:
                rect = pygame.Rect(panel.x + 2, y, panel.w - 4, row_h)
                if label is None:
                    pygame.draw.line(surf, GRAY_DARK, (rect.x + 4, rect.centery), (rect.right - 4, rect.centery), 1)
                else:
                    if ident in checked:
                        surf.blit(face.render("✓", True, BLACK), (rect.x + 6, rect.y + 2))
                    surf.blit(face.render(label, True, BLACK), (rect.x + 28, rect.y + 2))
                    self.item_rects.append((rect, ident))
                y += row_h
        if self.modal:
            self._draw_modal(surf, face)

    def _draw_modal(self, surf, face) -> None:
        shade = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 90))
        surf.blit(shade, (0, 0))
        rows = self.modal["rows"]
        width = 460
        height = 70 + len(rows) * 36
        panel = pygame.Rect(0, 0, width, height)
        panel.center = (surf.get_width() // 2, surf.get_height() // 2)
        bevel(surf, panel, fill=GRAY)
        title = font_title(self.modal["title"])
        surf.blit(title, (panel.x + 16, panel.y + 12))
        self.modal_hits = []
        y = panel.y + 48
        for ident, label in rows:
            rect = pygame.Rect(panel.x + 16, y, panel.w - 32, 30)
            bevel(surf, rect, raised=True)
            img = face.render(label, True, BLACK)
            surf.blit(img, img.get_rect(center=rect.center))
            self.modal_hits.append((rect, ident))
            y += 36


def font_title(text):
    from .theme import font

    return font(18, bold=True).render(text, True, BLACK)


def metal_ball(surf, center, radius) -> None:
    x, y = center
    pygame.draw.circle(surf, (150, 156, 164), (x, y), radius)
    pygame.draw.circle(surf, (230, 234, 238), (x - radius // 3, y - radius // 3), max(2, radius // 3))
    pygame.draw.circle(surf, (90, 96, 104), (x, y), radius, 1)


def tone(freq=440, ms=80, volume=0.25) -> None:
    """Play a short synthesized tone. Silent if the mixer cannot start."""
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(22050, -16, 1, 256)
        samples = int(22050 * ms / 1000)
        buf = bytearray()
        for i in range(samples):
            env = 1.0 - (i / samples)
            value = int(volume * 32767 * env * math.sin(2 * math.pi * freq * i / 22050))
            buf += int(value).to_bytes(2, "little", signed=True)
        pygame.mixer.Sound(buffer=buf).play()
    except Exception:
        return
