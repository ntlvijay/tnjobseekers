"""Write compact PNG brand assets without third-party image libraries."""

from __future__ import annotations

import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "static"
INDIGO = (0x4F, 0x46, 0xE5)
WHITE = (0xFF, 0xFF, 0xFF)
SLATE = (0x0F, 0x17, 0x2A)


def _chunk(tag: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def write_png(path: Path, width: int, height: int, pixel_at) -> None:
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        for x in range(width):
            raw.extend(pixel_at(x, y))
    png = (
        b"\x89PNG\r\n\x1a\n"
        + _chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + _chunk(b"IEND", b"")
    )
    path.write_bytes(png)


def rounded_rect(x, y, width, height, cx, cy, rw, rh, radius) -> bool:
    if cx < x or cy < y or cx >= x + rw or cy >= y + rh:
        return False
    lx = cx - x
    ly = cy - y
    if lx >= radius and lx < rw - radius:
        return True
    if ly >= radius and ly < rh - radius:
        return True
    corners = (
        (radius, radius),
        (rw - radius - 1, radius),
        (radius, rh - radius - 1),
        (rw - radius - 1, rh - radius - 1),
    )
    for ox, oy in corners:
        if (lx - ox) ** 2 + (ly - oy) ** 2 <= radius ** 2 and (
            (ox < radius and lx < radius) or (ox > radius and lx >= rw - radius)
        ) and ((oy < radius and ly < radius) or (oy > radius and ly >= rh - radius)):
            return True
    return False


def cover_pixel(x, y):
    width, height = 1200, 630
    if rounded_rect(x, y, 64, 72, x, y, width - 128, height - 144, 36):
        return WHITE
    inner = rounded_rect(x, y, 80, 88, x, y, width - 160, height - 176, 28)
    if inner:
        return INDIGO if y < 280 else SLATE
    return INDIGO


def icon_pixel(x, y, size):
    pad = size // 8
    if rounded_rect(x, y, pad, pad, x, y, size - 2 * pad, size - 2 * pad, size // 8):
        return WHITE
    return INDIGO


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    write_png(ROOT / "og-cover.png", 1200, 630, cover_pixel)
    write_png(ROOT / "apple-touch-icon.png", 180, 180, lambda x, y: icon_pixel(x, y, 180))
    write_png(ROOT / "logo.png", 512, 512, lambda x, y: icon_pixel(x, y, 512))
    print("wrote", ROOT / "og-cover.png", (ROOT / "og-cover.png").stat().st_size)


if __name__ == "__main__":
    main()
