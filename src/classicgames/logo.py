"""Vector redraw of the Zwiegnet arch mark.

Four concentric open arches (ink, green, ink, green) drawn with geometry.
This is an original vectorization of the Zwiegnet mark, not a copy of the
bitmap published at https://zwiegnet.com/img.
"""

from __future__ import annotations

import math

import pygame

from .theme import INK, MARK_GREEN, MUTED, PRIMARY, font


def _arch_points(cx, base, radius, thick, steps):
    outer = []
    inner = []
    inner_r = max(1.0, radius * (1 - thick))
    for i in range(steps + 1):
        # pi .. tau is the upper arch when y grows downward.
        ang = math.pi + math.pi * i / steps
        outer.append((cx + math.cos(ang) * radius, base + math.sin(ang) * radius))
        inner.append((cx + math.cos(ang) * inner_r, base + math.sin(ang) * inner_r))
    return outer + inner[::-1]


def draw_mark(surf: pygame.Surface, rect, ink=INK, green=MARK_GREEN) -> None:
    """Draw the arch mark fitted inside rect.

    The arches are filled rings, drawn large and smoothed down so the
    chrome lockup stays a clean mark instead of a jagged arc.
    """
    rect = pygame.Rect(rect)
    if rect.w < 4 or rect.h < 4:
        return
    scale = 3
    big = pygame.Surface((rect.w * scale, rect.h * scale), pygame.SRCALPHA)
    cx = big.get_width() / 2
    base = big.get_height() - max(1, big.get_height() * 0.04)
    radius = min(big.get_width() * 0.48, big.get_height() * 0.90)
    bands = (
        (1.00, 0.16, ink),
        (0.74, 0.16, green),
        (0.50, 0.16, ink),
        (0.28, 0.18, green),
    )
    steps = max(48, int(radius))
    for band, thick, color in bands:
        pygame.draw.polygon(big, color, _arch_points(cx, base, radius * band, thick, steps))
    smooth = pygame.transform.smoothscale(big, (rect.w, rect.h))
    surf.blit(smooth, rect.topleft)


def draw_lockup(surf, x, y, scale=1.0, title="Zwiegnet", subtitle="Classic Games") -> None:
    w = int(200 * scale)
    h = int(112 * scale)
    mark = pygame.Surface((w, h), pygame.SRCALPHA)
    draw_mark(mark, mark.get_rect())
    surf.blit(mark, (x, y))
    name = font(max(12, int(40 * scale)), bold=True).render(title, True, PRIMARY)
    sub = font(max(10, int(18 * scale))).render(subtitle, True, MUTED)
    tx = x + w + int(8 * scale)
    surf.blit(name, (tx, y + int(24 * scale)))
    surf.blit(sub, (tx, y + int(70 * scale)))
