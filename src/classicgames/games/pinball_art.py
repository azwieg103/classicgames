"""Original cabinet art for Cadet Pinball.

Painted once and blitted. Collision geometry stays in pinball.py.
"""

from __future__ import annotations

import math

import pygame

_CACHE: dict[tuple, pygame.Surface] = {}


def playfield(width: int, height: int) -> pygame.Surface:
    key = ("field", width, height)
    hit = _CACHE.get(key)
    if hit is not None:
        return hit
    surf = pygame.Surface((width, height))
    for y in range(height):
        t = y / max(1, height - 1)
        color = (
            int(8 + 10 * (1 - t)),
            int(14 + 18 * (1 - t)),
            int(48 + 28 * (1 - t)),
        )
        pygame.draw.line(surf, color, (0, y), (width, y))
    # Nebula washes.
    haze = pygame.Surface((width, height), pygame.SRCALPHA)
    pygame.draw.ellipse(haze, (40, 20, 80, 70), (-40, 40, 280, 160))
    pygame.draw.ellipse(haze, (16, 40, 70, 60), (160, 200, 300, 180))
    pygame.draw.ellipse(haze, (20, 30, 80, 40), (40, 420, 220, 120))
    surf.blit(haze, (0, 0))
    # Ringed planet behind the target bank.
    pygame.draw.ellipse(surf, (70, 78, 120), (150, 48, 120, 28))
    pygame.draw.circle(surf, (46, 58, 110), (210, 78), 28)
    pygame.draw.circle(surf, (90, 110, 160), (200, 70), 10)
    pygame.draw.circle(surf, (24, 32, 64), (218, 84), 6)
    rng_stars = [(20 + (i * 47) % (width - 30), 16 + (i * 89) % (height - 40), 1 + (i % 3)) for i in range(70)]
    for x, y, r in rng_stars:
        shade = 180 + (x * 3) % 70
        pygame.draw.circle(surf, (shade, shade, 255), (x, y), 1 if r == 1 else r - 1)
    # Launch channel, darker than the cloth so the lane reads as a chute.
    pygame.draw.rect(surf, (6, 10, 28), (348, 20, 64, height - 30))
    for y in range(40, height - 40, 28):
        pygame.draw.line(surf, (30, 40, 70), (356, y), (404, y), 1)
    _CACHE[key] = surf
    return surf


def bumper(surf, center, radius, color) -> None:
    x, y = center
    pygame.draw.circle(surf, (12, 12, 16), (x, y), radius + 6)
    pygame.draw.circle(surf, (40, 40, 48), (x, y), radius + 4)
    skirt = tuple(max(0, c - 40) for c in color)
    pygame.draw.circle(surf, skirt, (x, y), radius)
    pygame.draw.circle(surf, color, (x, y), radius - 6)
    pygame.draw.circle(surf, (255, 255, 255), (x, y), radius - 10)
    pygame.draw.circle(surf, color, (x, y), radius - 14)
    pygame.draw.circle(surf, (255, 255, 255), (x - radius // 3, y - radius // 3), max(3, radius // 6))
    for ang in (20, 140, 250):
        rad = math.radians(ang)
        bx = x + int(math.cos(rad) * (radius - 2))
        by = y + int(math.sin(rad) * (radius - 2))
        pygame.draw.circle(surf, (230, 230, 210), (bx, by), 2)


def flipper(surf, pivot, tip) -> None:
    pygame.draw.line(surf, (16, 16, 18), pivot, tip, 14)
    pygame.draw.line(surf, (250, 214, 48), pivot, tip, 8)
    pygame.draw.line(surf, (255, 240, 160), pivot, tip, 2)
    pygame.draw.circle(surf, (180, 180, 190), pivot, 8)
    pygame.draw.circle(surf, (60, 60, 70), pivot, 3)


def plunger(surf, x, y, power) -> None:
    travel = int(power * 36)
    house = pygame.Rect(x - 10, y - 8, 22, 78 + travel)
    pygame.draw.rect(surf, (70, 74, 82), house, border_radius=3)
    pygame.draw.rect(surf, (20, 22, 28), house, 1, border_radius=3)
    for i in range(6):
        coil = pygame.Rect(x - 6, y + 8 + i * 8 + travel // 6, 14, 5)
        pygame.draw.ellipse(surf, (190, 194, 200), coil, 1)
    rod = pygame.Rect(x - 3, y - 20, 6, 36 + travel)
    pygame.draw.rect(surf, (210, 214, 220), rod)
    pygame.draw.circle(surf, (230, 80, 60), (x, y - 24), 7)
    pygame.draw.circle(surf, (255, 180, 160), (x - 2, y - 26), 2)
