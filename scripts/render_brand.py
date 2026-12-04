"""Render the vector Zwiegnet mark to PNG and ICO files."""

from __future__ import annotations

import os
import struct
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

import pygame

from classicgames.logo import draw_lockup, draw_mark
from classicgames.theme import BG, init_pygame


def _png_bytes(surface: pygame.Surface) -> bytes:
    path = os.path.join(ROOT, "work", "_brand.png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pygame.image.save(surface, path)
    with open(path, "rb") as handle:
        return handle.read()


def _dib32(surface: pygame.Surface) -> bytes:
    """Uncompressed 32-bit DIB, the icon form Windows and PyInstaller accept."""
    width, height = surface.get_size()
    rows = []
    for y in range(height - 1, -1, -1):
        row = bytearray()
        for x in range(width):
            red, green, blue, alpha = surface.get_at((x, y))
            row += bytes((blue, green, red, alpha))
        rows.append(bytes(row))
    xor = b"".join(rows)
    mask_stride = ((width + 31) // 32) * 4
    and_mask = b"\x00" * (mask_stride * height)
    header = struct.pack(
        "<IiiHHIIiiII",
        40,
        width,
        height * 2,
        1,
        32,
        0,
        len(xor) + len(and_mask),
        0,
        0,
        0,
        0,
    )
    return header + xor + and_mask


def write_ico(path: str, images: list[tuple[int, bytes]]) -> None:
    count = len(images)
    header = struct.pack("<HHH", 0, 1, count)
    entries = b""
    payload = b""
    offset = 6 + 16 * count
    for size, blob in images:
        dim = 0 if size >= 256 else size
        entries += struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32, len(blob), offset)
        payload += blob
        offset += len(blob)
    with open(path, "wb") as handle:
        handle.write(header + entries + payload)


def main() -> None:
    init_pygame()
    out = os.path.join(ROOT, "assets", "zwiegnet")
    os.makedirs(out, exist_ok=True)
    mark = pygame.Surface((480, 280), pygame.SRCALPHA)
    draw_mark(mark, mark.get_rect().inflate(-20, -20))
    pygame.image.save(mark, os.path.join(out, "zwiegnet-mark.png"))

    lockup = pygame.Surface((980, 280))
    lockup.fill(BG)
    draw_lockup(lockup, 10, 20, scale=1.15, subtitle="Linux & UNIX Consulting")
    pygame.image.save(lockup, os.path.join(out, "zwiegnet-lockup.png"))

    icon = pygame.Surface((256, 256), pygame.SRCALPHA)
    icon.fill((*BG, 255))
    draw_mark(icon, pygame.Rect(16, 36, 224, 160))
    pygame.image.save(icon, os.path.join(out, "icon-256.png"))

    images = []
    for size in (16, 32, 48, 64, 128, 256):
        frame = pygame.Surface((size, size), pygame.SRCALPHA)
        frame.fill((*BG, 255))
        pad = max(1, size // 16)
        draw_mark(frame, pygame.Rect(pad, size // 6, size - 2 * pad, size // 2 + size // 8))
        images.append((size, _dib32(frame)))
    write_ico(os.path.join(out, "classicgames.ico"), images)
    print(out)


if __name__ == "__main__":
    main()
