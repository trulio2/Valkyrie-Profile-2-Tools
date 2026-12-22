# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""Small antialiased images, drawn for the display's own scale."""

from __future__ import annotations

import math
import struct
import zlib


def rgb(colour):
    return tuple(int(colour[index:index + 2], 16) for index in (1, 3, 5))


def png(width, rows):
    """Encode rows of RGBA bytes."""
    def chunk(kind, body):
        return (struct.pack(">I", len(body)) + kind + body
                + struct.pack(">I", zlib.crc32(kind + body)))

    raw = b"".join(b"\0" + bytes(row) for row in rows)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(
                ">IIBBBBB", width, len(rows), 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def _coverage(distance):
    return min(1.0, max(0.0, 0.5 - distance))


def _over(top, alpha, under):
    return tuple(round(a * alpha + b * (1 - alpha))
                 for a, b in zip(top, under))


def rounded_rows(width, height, radius, fill, border=None, line=1.0,
                 under=None):
    """A rounded rectangle; opaque when ``under`` names what is behind it."""
    fill = rgb(fill)
    border = rgb(border) if border else fill
    under = rgb(under) if under else None
    corner = min(int(math.ceil(max(radius, line))) + 1, (width + 1) // 2)

    def pixel(x, y):
        dx = max(radius - (x + 0.5), 0.0)
        dy = max(radius - (min(y, height - 1 - y) + 0.5), 0.0)
        if dx and dy:
            distance = math.hypot(dx, dy) - radius
        else:
            distance = -min(x + 0.5, min(y, height - 1 - y) + 0.5)
        outer = _coverage(distance)
        colour = _over(fill, _coverage(distance + line), border)
        if under is not None:
            return bytes(_over(colour, outer, under) + (255,))
        return bytes(colour + (round(outer * 255),))

    rows = []
    for y in range(height):
        if corner <= y < height - corner and len(rows) > corner:
            rows.append(rows[-1])
            continue
        left = [pixel(x, y) for x in range(corner)]
        middle = pixel(corner, y) * (width - 2 * corner)
        rows.append(b"".join(left) + middle + b"".join(reversed(left)))
    return rows


def _circle(x, y, radius, stretch=1.0):
    return [(x + radius * stretch * math.cos(step * math.pi / 14),
             y + radius * math.sin(step * math.pi / 14))
            for step in range(29)]


#: Strokes on a 24-unit grid.
ICONS = {
    "home": ([(3, 11.5), (12, 4), (21, 11.5)],
             [(5.5, 9.5), (5.5, 20), (18.5, 20), (18.5, 9.5)],
             [(10, 20), (10, 14.5), (14, 14.5), (14, 20)]),
    "translate": (_circle(12, 12, 9), _circle(12, 12, 9, 0.42),
                  [(3, 12), (21, 12)]),
    "voices": ([(3.5, 10.5), (3.5, 13.5)], [(7.75, 7), (7.75, 17)],
               [(12, 3.5), (12, 20.5)], [(16.25, 7), (16.25, 17)],
               [(20.5, 10.5), (20.5, 13.5)]),
    "cheats": ([(3, 7), (11.3, 7)], _circle(14, 7, 2.7), [(16.7, 7), (21, 7)],
               [(3, 17), (5.3, 17)], _circle(8, 17, 2.7),
               [(10.7, 17), (21, 17)]),
    "glyphs": ([(5, 8), (5, 4.5), (19, 4.5), (19, 8)],
               [(12, 4.5), (12, 19.5)], [(9, 19.5), (15, 19.5)]),
    "guide": ([(12, 7.5), (9, 5.5), (3, 5.5), (3, 18), (9, 18), (12, 20),
               (15, 18), (21, 18), (21, 5.5), (15, 5.5), (12, 7.5), (12, 20)],),
    "report": ([(5, 21), (5, 4), (19, 4), (15.5, 8.5), (19, 13), (5, 13)],),
    "external": ([(14, 4), (20, 4), (20, 10)], [(20, 4), (11.5, 12.5)],
                 [(18, 14), (18, 20), (4, 20), (4, 6), (10, 6)]),
    "folder": ([(3, 19), (3, 5), (9, 5), (11.5, 8), (21, 8), (21, 19),
                (3, 19)],),
    "update": ([(12, 4), (12, 15)], [(7.5, 10.5), (12, 15), (16.5, 10.5)],
               [(4, 20), (20, 20)]),
    "check": ([(5.5, 12.5), (10.2, 17), (18.5, 7.5)],),
    "clear": ([(4, 6.5), (20, 6.5)], [(9.5, 6.5), (9.5, 4), (14.5, 4),
                                      (14.5, 6.5)],
              [(6, 6.5), (7, 20), (17, 20), (18, 6.5)],
              [(10, 10), (10, 16.5)], [(14, 10), (14, 16.5)]),
    "down": ([(6, 9.5), (12, 15.5), (18, 9.5)],),
    "up": ([(6, 14.5), (12, 8.5), (18, 14.5)],),
}


def stroke_mask(name, size, weight=1.7):
    """Coverage of one icon, as floats in reading order."""
    scale = size / 24
    half = max(weight * scale, 1.1) / 2
    mask = [0.0] * (size * size)
    for stroke in ICONS[name]:
        for (ax, ay), (bx, by) in zip(stroke, stroke[1:]):
            ax, ay, bx, by = ax * scale, ay * scale, bx * scale, by * scale
            dx, dy = bx - ax, by - ay
            length = dx * dx + dy * dy or 1e-9
            reach = half + 1
            for y in range(max(0, int(min(ay, by) - reach)),
                           min(size, int(max(ay, by) + reach) + 1)):
                for x in range(max(0, int(min(ax, bx) - reach)),
                               min(size, int(max(ax, bx) + reach) + 1)):
                    px, py = x + 0.5 - ax, y + 0.5 - ay
                    t = min(1.0, max(0.0, (px * dx + py * dy) / length))
                    cover = _coverage(
                        math.hypot(px - t * dx, py - t * dy) - half)
                    if cover > mask[y * size + x]:
                        mask[y * size + x] = cover
    return mask


def icon_png(name, size, colour):
    red, green, blue = rgb(colour)
    mask = stroke_mask(name, size)
    return png(size, [
        b"".join(bytes((red, green, blue, round(cover * 255)))
                 for cover in mask[row * size:(row + 1) * size])
        for row in range(size)])


def rounded_png(width, *args, **kwargs):
    return png(width, rounded_rows(width, *args, **kwargs))


def checkbox_png(size, radius, fill, border, line, mark=None, gap=0):
    """The box, its tick, and the space between it and the label."""
    rows = [bytearray(row) for row in
            rounded_rows(size, size, radius, fill, border, line)]
    if mark:
        tick = rgb(mark)
        cover = stroke_mask("check", size, 2.6)
        for y, row in enumerate(rows):
            for x in range(size):
                amount = cover[y * size + x]
                if amount:
                    row[x * 4:x * 4 + 3] = bytes(
                        _over(tick, amount, row[x * 4:x * 4 + 3]))
    return png(size + gap, [bytes(row) + bytes(4 * gap) for row in rows])
