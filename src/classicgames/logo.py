"""Vector redraw of the Zwiegnet arch mark.

Four concentric open arches (ink, green, ink, green) drawn with geometry.
This is an original vectorization of the Zwiegnet mark, not a copy of the
bitmap published at https://zwiegnet.com/img.
"""

from __future__ import annotations

import math

import pygame

from .theme import INK, MARK_GREEN, MUTED, PRIMARY, font


def draw_mark(surf: pygame.Surface, rect, ink=INK, green=MARK_GREEN) -> None:
    """Draw the arch mark fitted inside rect."""
    rect = pygame.Rect(rect)
    if rect.w < 4 or rect.h < 4:
        return
    cx = rect.centerx
    base = rect.bottom - max(1, rect.h * 0.04)
    radius = min(rect.w * 0.48, rect.h * 0.90)
    bands = (
        (1.00, 0.145, ink),
        (0.74, 0.145, green),
        (0.50, 0.145, ink),
        (0.28, 0.150, green),
    )
    for scale, thick, color in bands:
        rad = radius * scale
        box = pygame.Rect(0, 0, int(rad * 2), int(rad * 2))
        box.centerx = int(cx)
        box.bottom = int(base)
        width = max(1, int(radius * thick))
        pygame.draw.arc(surf, color, box, math.pi, math.tau, width)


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
