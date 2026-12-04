"""32-pixel sprites for Rodent's Revenge. Original drawings in the Entertainment Pack style."""

from __future__ import annotations

import pygame

_CACHE: dict[tuple, pygame.Surface] = {}

INK = (28, 20, 16)
FUR = (186, 170, 150)
FUR_D = (140, 120, 100)
PINK = (220, 130, 140)
ORANGE = (230, 140, 40)
ORANGE_D = (180, 90, 20)
STRIPE = (140, 70, 16)
WOOD = (168, 112, 52)
WOOD_D = (112, 68, 28)
WOOD_L = (214, 164, 96)
BRICK = (72, 104, 176)
BRICK_D = (40, 64, 120)
BRICK_L = (120, 150, 210)
CHEESE = (244, 196, 48)
CHEESE_D = (200, 140, 30)
YARN = (196, 48, 64)
YARN_L = (230, 120, 130)
FLOOR_A = (214, 176, 112)
FLOOR_B = (196, 156, 96)


def _ink(w, h):
    return pygame.Surface((w, h), pygame.SRCALPHA)


def _mouse(facing: str) -> pygame.Surface:
    s = _ink(32, 32)
    # tail
    pygame.draw.lines(s, FUR_D, False, [(4, 22), (8, 16), (10, 20)], 2)
    # haunch and body
    pygame.draw.ellipse(s, INK, (7, 11, 18, 14))
    pygame.draw.ellipse(s, FUR_D, (8, 12, 16, 12))
    pygame.draw.ellipse(s, FUR, (10, 13, 13, 9))
    pygame.draw.ellipse(s, (230, 214, 196), (12, 16, 8, 5))
    # ear
    pygame.draw.circle(s, INK, (16, 10), 5)
    pygame.draw.circle(s, FUR, (16, 10), 4)
    pygame.draw.circle(s, PINK, (16, 11), 2)
    # head
    pygame.draw.circle(s, INK, (22, 14), 7)
    pygame.draw.circle(s, FUR, (22, 14), 6)
    pygame.draw.circle(s, (20, 16, 16), (25, 13), 1)
    pygame.draw.circle(s, PINK, (28, 15), 2)
    pygame.draw.line(s, INK, (28, 14), (31, 12), 1)
    pygame.draw.line(s, INK, (28, 16), (31, 18), 1)
    # feet
    pygame.draw.ellipse(s, INK, (12, 22, 6, 4))
    pygame.draw.ellipse(s, INK, (18, 22, 6, 4))
    pygame.draw.circle(s, PINK, (14, 24), 1)
    if facing == "left":
        s = pygame.transform.flip(s, True, False)
    elif facing == "up":
        s = pygame.transform.rotate(s, 90)
    elif facing == "down":
        s = pygame.transform.rotate(s, -90)
    return s


def _cat(facing: str) -> pygame.Surface:
    s = _ink(32, 32)
    pygame.draw.lines(s, ORANGE_D, False, [(4, 18), (2, 10), (6, 14)], 2)
    pygame.draw.ellipse(s, INK, (6, 12, 20, 13))
    pygame.draw.ellipse(s, ORANGE_D, (7, 13, 18, 11))
    pygame.draw.ellipse(s, ORANGE, (9, 14, 14, 8))
    for x in (12, 16, 20):
        pygame.draw.line(s, STRIPE, (x, 14), (x - 1, 20), 2)
    pygame.draw.circle(s, INK, (22, 13), 7)
    pygame.draw.circle(s, ORANGE, (22, 13), 6)
    pygame.draw.polygon(s, ORANGE, [(16, 10), (14, 3), (20, 9)])
    pygame.draw.polygon(s, ORANGE, [(24, 8), (28, 2), (28, 10)])
    pygame.draw.polygon(s, PINK, [(17, 9), (16, 5), (19, 9)])
    pygame.draw.circle(s, (20, 80, 30), (24, 12), 1)
    pygame.draw.circle(s, WHITE := (245, 236, 220), (20, 16), 3)
    pygame.draw.polygon(s, PINK, [(22, 16), (20, 18), (24, 18)])
    pygame.draw.line(s, INK, (26, 16), (31, 15), 1)
    pygame.draw.line(s, INK, (26, 18), (31, 20), 1)
    pygame.draw.ellipse(s, INK, (12, 22, 5, 3))
    pygame.draw.ellipse(s, INK, (18, 22, 5, 3))
    if facing == "left":
        s = pygame.transform.flip(s, True, False)
    elif facing == "up":
        s = pygame.transform.rotate(s, 90)
    elif facing == "down":
        s = pygame.transform.rotate(s, -90)
    return s


def _block() -> pygame.Surface:
    s = _ink(32, 32)
    pygame.draw.rect(s, WOOD_D, (2, 4, 28, 24))
    pygame.draw.rect(s, WOOD, (3, 5, 26, 22))
    pygame.draw.line(s, WOOD_L, (4, 6), (28, 6), 2)
    pygame.draw.line(s, WOOD_D, (4, 12), (28, 12), 1)
    pygame.draw.line(s, WOOD_D, (4, 20), (28, 20), 1)
    pygame.draw.line(s, WOOD_D, (4, 25), (28, 25), 2)
    for x, y in ((8, 9), (24, 9), (8, 22), (24, 22)):
        pygame.draw.circle(s, (80, 50, 24), (x, y), 1)
    pygame.draw.line(s, WOOD_D, (6, 8), (26, 24), 1)
    pygame.draw.line(s, WOOD_D, (26, 8), (6, 24), 1)
    return s


def _wall() -> pygame.Surface:
    s = _ink(32, 32)
    pygame.draw.rect(s, BRICK_D, (0, 0, 32, 32))
    for row, shift in ((1, 0), (9, 8), (17, 0), (25, 8)):
        x = -8 + shift
        while x < 32:
            pygame.draw.rect(s, BRICK, (x, row, 14, 6))
            pygame.draw.line(s, BRICK_L, (x + 1, row + 1), (x + 12, row + 1), 1)
            x += 16
    return s


def _cheese() -> pygame.Surface:
    s = _ink(32, 32)
    pygame.draw.polygon(s, CHEESE_D, [(4, 24), (28, 24), (24, 8), (8, 10)])
    pygame.draw.polygon(s, CHEESE, [(6, 22), (26, 22), (22, 10), (10, 12)])
    for pt in ((12, 16), (18, 18), (16, 13)):
        pygame.draw.circle(s, (230, 160, 40), pt, 2)
        pygame.draw.circle(s, (255, 220, 120), (pt[0] - 1, pt[1] - 1), 1)
    return s


def _yarn() -> pygame.Surface:
    s = _ink(32, 32)
    pygame.draw.circle(s, (140, 24, 36), (16, 17), 10)
    pygame.draw.circle(s, YARN, (16, 17), 8)
    pygame.draw.circle(s, YARN_L, (16, 17), 5, 1)
    pygame.draw.arc(s, YARN_L, (8, 10, 16, 14), 0.4, 2.4, 1)
    pygame.draw.line(s, YARN_L, (22, 14), (28, 8), 1)
    pygame.draw.circle(s, (255, 200, 200), (13, 14), 1)
    return s


def _trap() -> pygame.Surface:
    s = _ink(32, 32)
    pygame.draw.rect(s, WOOD_D, (4, 18, 24, 8))
    pygame.draw.rect(s, WOOD, (5, 19, 22, 6))
    pygame.draw.line(s, (180, 186, 190), (8, 20), (16, 8), 2)
    pygame.draw.line(s, (180, 186, 190), (24, 20), (16, 8), 2)
    pygame.draw.line(s, (80, 86, 90), (16, 8), (16, 18), 1)
    pygame.draw.rect(s, CHEESE, (13, 16, 6, 4))
    return s


def _hole() -> pygame.Surface:
    s = _ink(32, 32)
    pygame.draw.ellipse(s, BRICK_D, (2, 8, 28, 18))
    pygame.draw.ellipse(s, (16, 18, 28), (6, 11, 20, 12))
    pygame.draw.ellipse(s, (8, 8, 16), (10, 14, 12, 6))
    return s


def _floor(parity: int) -> pygame.Surface:
    s = _ink(32, 32)
    color = FLOOR_A if parity == 0 else FLOOR_B
    s.fill(color)
    shade = tuple(max(0, c - 18) for c in color)
    pygame.draw.line(s, shade, (0, 31), (31, 31), 1)
    pygame.draw.line(s, shade, (31, 0), (31, 31), 1)
    return s


def sprite(name: str, size: int, facing: str = "right") -> pygame.Surface:
    key = (name, facing, size)
    hit = _CACHE.get(key)
    if hit is not None:
        return hit
    if name == "mouse":
        base = _mouse(facing)
    elif name == "cat":
        base = _cat(facing)
    elif name == "block":
        base = _block()
    elif name == "wall":
        base = _wall()
    elif name == "cheese":
        base = _cheese()
    elif name == "yarn":
        base = _yarn()
    elif name == "trap":
        base = _trap()
    elif name == "hole":
        base = _hole()
    elif name == "floor":
        base = _floor(0 if facing == "right" else 1)
    else:
        base = _floor(0)
    image = pygame.transform.scale(base, (size, size))
    _CACHE[key] = image
    return image
