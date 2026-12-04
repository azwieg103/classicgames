"""Original court cards and deck backs for Klondike.

Figures are one-ink line drawings, mirrored by the caller so each court
is double-ended. They are not traced from a commercial deck.
"""

from __future__ import annotations

import pygame

_CACHE: dict[tuple, pygame.Surface] = {}

PAPER = (252, 248, 242)
RED = (176, 28, 36)
BLACK = (28, 28, 32)


def _ink_color(red: bool):
    return RED if red else BLACK


def _base(rank: str, red: bool) -> pygame.Surface:
    s = pygame.Surface((80, 56), pygame.SRCALPHA)
    ink = _ink_color(red)
    if rank == "J":
        _jack(s, ink)
    elif rank == "Q":
        _queen(s, ink)
    else:
        _king(s, ink)
    return s


def _jack(s, ink) -> None:
    # Soft cap and brim.
    pygame.draw.ellipse(s, ink, (22, 2, 36, 10))
    pygame.draw.rect(s, ink, (28, 8, 24, 8))
    pygame.draw.rect(s, PAPER, (32, 6, 16, 4))
    # Hair and head.
    pygame.draw.ellipse(s, ink, (30, 12, 22, 20))
    pygame.draw.ellipse(s, PAPER, (34, 15, 14, 14))
    pygame.draw.circle(s, ink, (42, 20), 1)
    pygame.draw.line(s, ink, (40, 24), (44, 25), 1)
    # Collar and tunic.
    pygame.draw.polygon(s, ink, [(24, 30), (56, 30), (62, 54), (18, 54)])
    pygame.draw.polygon(s, PAPER, [(34, 30), (46, 30), (42, 40), (38, 40)])
    pygame.draw.line(s, PAPER, (40, 32), (40, 52), 1)
    pygame.draw.circle(s, PAPER, (40, 44), 2)
    # Staff in the left hand.
    pygame.draw.line(s, ink, (16, 18), (22, 52), 2)
    pygame.draw.polygon(s, ink, [(12, 14), (22, 14), (18, 22)])


def _queen(s, ink) -> None:
    # Crown.
    pygame.draw.rect(s, ink, (26, 8, 28, 6))
    pygame.draw.polygon(s, ink, [(26, 8), (32, 0), (36, 8)])
    pygame.draw.polygon(s, ink, [(36, 8), (40, 0), (44, 8)])
    pygame.draw.polygon(s, ink, [(44, 8), (50, 0), (54, 8)])
    pygame.draw.circle(s, PAPER, (32, 4), 1)
    pygame.draw.circle(s, PAPER, (40, 3), 1)
    pygame.draw.circle(s, PAPER, (48, 4), 1)
    # Hair framing the face.
    pygame.draw.ellipse(s, ink, (26, 12, 28, 22))
    pygame.draw.ellipse(s, PAPER, (32, 15, 16, 16))
    pygame.draw.circle(s, ink, (36, 21), 1)
    pygame.draw.circle(s, ink, (44, 21), 1)
    pygame.draw.arc(s, ink, (36, 22, 8, 6), 3.5, 6.0, 1)
    # Gown.
    pygame.draw.polygon(s, ink, [(22, 32), (58, 32), (66, 55), (14, 55)])
    pygame.draw.polygon(s, PAPER, [(34, 32), (46, 32), (42, 42)])
    pygame.draw.line(s, PAPER, (28, 40), (52, 48), 1)
    pygame.draw.line(s, PAPER, (52, 40), (28, 48), 1)
    # Flower.
    pygame.draw.circle(s, ink, (64, 24), 4)
    pygame.draw.circle(s, PAPER, (64, 24), 2)
    pygame.draw.line(s, ink, (64, 28), (66, 40), 2)


def _king(s, ink) -> None:
    # Tall crown.
    pygame.draw.rect(s, ink, (24, 10, 32, 6))
    pygame.draw.polygon(s, ink, [(24, 10), (30, 0), (36, 10)])
    pygame.draw.polygon(s, ink, [(34, 10), (40, -2), (46, 10)])
    pygame.draw.polygon(s, ink, [(44, 10), (50, 0), (56, 10)])
    pygame.draw.rect(s, PAPER, (30, 11, 20, 2))
    # Bearded face.
    pygame.draw.ellipse(s, ink, (28, 14, 24, 22))
    pygame.draw.ellipse(s, PAPER, (33, 16, 14, 12))
    pygame.draw.circle(s, ink, (37, 20), 1)
    pygame.draw.circle(s, ink, (43, 20), 1)
    pygame.draw.polygon(s, ink, [(34, 26), (46, 26), (40, 34)])
    # Ermine robe.
    pygame.draw.polygon(s, ink, [(18, 34), (62, 34), (70, 55), (10, 55)])
    for pt in ((28, 42), (40, 40), (52, 42), (34, 48), (48, 48)):
        pygame.draw.circle(s, PAPER, pt, 2)
    pygame.draw.rect(s, PAPER, (36, 34, 8, 10))
    # Sword.
    pygame.draw.line(s, ink, (8, 8), (18, 48), 2)
    pygame.draw.polygon(s, ink, [(4, 6), (14, 4), (10, 14)])
    pygame.draw.line(s, PAPER, (6, 20), (16, 18), 1)


def court_half(rank: str, red: bool, size) -> pygame.Surface:
    key = (rank, red, int(size[0]), int(size[1]))
    hit = _CACHE.get(key)
    if hit is not None:
        return hit
    base_key = ("base", rank, red)
    base = _CACHE.get(base_key)
    if base is None:
        base = _base(rank, red)
        _CACHE[base_key] = base
    image = pygame.transform.smoothscale(base, (max(1, int(size[0])), max(1, int(size[1]))))
    _CACHE[key] = image
    return image


def deck_back(color: str, size) -> pygame.Surface:
    key = ("back", color, int(size[0]), int(size[1]))
    hit = _CACHE.get(key)
    if hit is not None:
        return hit
    w, h = 86, 120
    s = pygame.Surface((w, h))
    fills = {"red": (148, 28, 36), "green": (14, 92, 52)}
    field = fills.get(color, (16, 36, 128))
    light = {"red": (220, 150, 150), "green": (150, 210, 170)}.get(color, (150, 180, 230))
    s.fill(field)
    pygame.draw.rect(s, light, (4, 4, w - 8, h - 8), 2, border_radius=4)
    pygame.draw.rect(s, light, (8, 8, w - 16, h - 16), 1, border_radius=3)
    for y in range(14, h - 10, 10):
        for x in range(14, w - 10, 10):
            pygame.draw.circle(s, light, (x, y), 1)
    pygame.draw.ellipse(s, light, (w // 2 - 16, h // 2 - 22, 32, 44), 2)
    pygame.draw.ellipse(s, field, (w // 2 - 10, h // 2 - 16, 20, 32))
    pygame.draw.line(s, light, (w // 2, h // 2 - 12), (w // 2, h // 2 + 12), 2)
    pygame.draw.line(s, light, (w // 2 - 8, h // 2), (w // 2 + 8, h // 2), 2)
    image = pygame.transform.smoothscale(s, (max(1, int(size[0])), max(1, int(size[1]))))
    _CACHE[key] = image
    return image
