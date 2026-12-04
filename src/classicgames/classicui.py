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


def menu_bar(surf, title, items) -> None:
    bar = pygame.Rect(0, 0, surf.get_width(), 28)
    bevel(surf, bar, fill=GRAY)
    label = pygame.font.Font(None, 22)
    # Prefer themed font if already initialized.
    try:
        from .theme import font

        face = font(16, bold=True)
        small = font(16)
    except Exception:
        face = label
        small = label
    surf.blit(face.render(title, True, BLACK), (8, 4))
    x = 180
    for item in items:
        img = small.render(item, True, BLACK)
        surf.blit(img, (x, 5))
        x += img.get_width() + 18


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
