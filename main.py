#!/usr/bin/env python3
"""Retro-futuristic mission patch for an autonomous night-shift AI operator.
Procedural PIL illustration, 1024x1024, bold silhouette + crisp lettering."""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 4
W = 1024
CX = CY = 512
random.seed(1115)

NAVY = (16, 24, 46, 255)
NAVY2 = (24, 36, 66, 255)
CREAM = (244, 233, 208, 255)
ORANGE = (242, 118, 46, 255)
RED = (217, 79, 61, 255)
TEAL = (46, 196, 182, 255)
YELLOW = (246, 196, 83, 255)
INK = (10, 14, 28, 255)

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
]


def font(size):
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            return ImageFont.truetype(path, int(size * S))
    return ImageFont.load_default(size=int(size * S))


def sc(box):
    return [v * S for v in box]


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGBA", (W * S, W * S), NAVY)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def layer(self):
        lay = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        return lay, ImageDraw.Draw(lay, "RGBA")

    def paste(self, lay, blur=0):
        if blur:
            lay = lay.filter(ImageFilter.GaussianBlur(blur * S))
        self.img.alpha_composite(lay)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def ellipse(self, box, fill, outline=None, width=1):
        self.d.ellipse(sc(box), fill=fill, outline=outline,
                       width=int(width * S) if outline else 1)

    def circle(self, cx, cy, r, fill, outline=None, width=1):
        self.ellipse([cx - r, cy - r, cx + r, cy + r], fill, outline, width)

    def rrect(self, box, radius, fill, outline=None, width=1):
        self.d.rounded_rectangle(sc(box), radius=radius * S, fill=fill,
                                 outline=outline,
                                 width=int(width * S) if outline else 1)

    def poly(self, seq, fill, outline=None, width=1):
        self.d.polygon(pts(seq), fill=fill, outline=outline,
                       width=int(width * S) if outline else 1)

    def line(self, seq, fill, width=4):
        self.d.line(pts(seq), fill=fill, width=int(width * S), joint="curve")
        for x, y in (seq[0], seq[-1]):
            r = width / 2
            self.ellipse([x - r, y - r, x + r, y + r], fill)


def star(c, cx, cy, r, fill):
    seq = []
    for i in range(8):
        a = math.pi * i / 4 - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.30
        seq.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    c.poly(seq, fill)


def curved_text(c, text, radius, center_angle, size, fill, flip=False, tracking=1.0):
    """Letters along a circular arc. center_angle in degrees, 0 = top,
    clockwise positive. flip=True for bottom text reading left-to-right."""
    fnt = font(size)
    widths = []
    for ch in text:
        bbox = c.d.textbbox((0, 0), ch, font=fnt)
        widths.append((bbox[2] - bbox[0]) / S)
    total = sum(widths) * tracking
    ang = center_angle - math.degrees(total / 2 / radius) * (1 if not flip else -1)
    for ch, wch in zip(text, widths):
        step = math.degrees(wch * tracking / radius)
        mid = ang + step / 2 * (1 if not flip else -1)
        a = math.radians(mid - 90)
        x, y = CX + radius * math.cos(a), CY + radius * math.sin(a)
        # render the glyph, rotate it tangent to the circle, paste centred
        pad = int(size * 1.6 * S)
        glyph = Image.new("RGBA", (pad, pad), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glyph)
        gd.text((pad / 2, pad / 2), ch, font=fnt, fill=fill, anchor="mm")
        rot = -mid if not flip else 180 - mid
        glyph = glyph.rotate(rot, resample=Image.BICUBIC, center=(pad / 2, pad / 2))
        c.img.alpha_composite(glyph, (int(x * S - pad / 2), int(y * S - pad / 2)))
        c.d = ImageDraw.Draw(c.img, "RGBA")
        ang += step * (1 if not flip else -1)


def background(c):
    # vertical gradient + faint blueprint grid + stars outside the patch
    lay, d = c.layer()
    for y in range(W):
        t = y / W
        col = tuple(int((10, 14, 32)[i] + ((26, 34, 62)[i] - (10, 14, 32)[i]) * t)
                    for i in range(3)) + (255,)
        d.rectangle([0, y * S, W * S, (y + 1) * S], fill=col)
    c.paste(lay)
    lay, d = c.layer()
    for x in range(0, 1025, 64):
        d.line([(x * S, 0), (x * S, W * S)], fill=(120, 160, 220, 26), width=2 * S)
    for y in range(0, 1025, 64):
        d.line([(0, y * S), (W * S, y * S)], fill=(120, 160, 220, 26), width=2 * S)
    c.paste(lay)
    for _ in range(110):
        x, y = random.uniform(8, 1016), random.uniform(8, 1016)
        if math.hypot(x - CX, y - CY) < 470:
            continue
        r = random.uniform(1.5, 4)
        c.ellipse([x - r, y - r, x + r, y + r], (255, 255, 255, random.randint(70, 200)))


def patch(c):
    # drop shadow, outer cream rim, navy lettering band, teal pinstripe
    lay, d = c.layer()
    d.ellipse(sc([CX - 448, CY - 428, CX + 448, CY + 468]), fill=(0, 0, 0, 150))
    c.paste(lay, blur=22)
    c.circle(CX, CY, 448, CREAM, INK, 6)
    c.circle(CX, CY, 424, NAVY2, INK, 4)
    c.circle(CX, CY, 330, NAVY, TEAL, 5)
    # stitching dashes on the rim
    for i in range(72):
        a1 = 2 * math.pi * i / 72
        a2 = a1 + 2 * math.pi * 0.55 / 72
        c.line([(CX + 436 * math.cos(a1), CY + 436 * math.sin(a1)),
                (CX + 436 * math.cos(a2), CY + 436 * math.sin(a2))], RED, 5)
    # small stars flanking the lettering band
    for ang in (-96, 96):
        a = math.radians(ang - 90)
        star(c, CX + 378 * math.cos(a), CY + 378 * math.sin(a), 20, YELLOW)
    curved_text(c, "NIGHT SHIFT", 380, 0, 74, CREAM)
    curved_text(c, "OPERATOR", 380, 180, 62, TEAL, flip=True)


def scene(c):
    # clip everything to the inner disc
    mask = Image.new("L", c.img.size, 0)
    md = ImageDraw.Draw(mask)
    md.ellipse(sc([CX - 326, CY - 326, CX + 326, CY + 326]), fill=255)
    lay = Image.new("RGBA", c.img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay, "RGBA")
    inner = Canvas.__new__(Canvas)
    inner.img, inner.d = lay, d

    # retro striped sun / moon disc behind the operator
    stripes = [YELLOW, (246, 166, 74, 255), ORANGE, (232, 92, 58, 255), RED]
    for i, col in enumerate(stripes):
        y0 = 268 + i * 62
        inner.d.chord(sc([CX - 238, 236, CX + 238, 712]), 0, 360, fill=None)
        inner.d.rectangle(sc([CX - 250, y0, CX + 250, y0 + 46]), fill=col)
    # punch the disc shape: keep only inside the sun circle
    sun = Image.new("L", c.img.size, 0)
    ImageDraw.Draw(sun).ellipse(sc([CX - 238, 236, CX + 238, 712]), fill=255)
    lay.putalpha(Image.composite(lay.getchannel("A"),
                                 Image.new("L", c.img.size, 0), sun))
    inner.d = ImageDraw.Draw(lay, "RGBA")
    # crescent bite out of the sun, top right -> moon
    inner.circle(CX + 128, 330, 96, NAVY)
    # horizon bars
    for i, y in enumerate((636, 672, 708)):
        inner.d.rectangle(sc([CX - 330, y, CX + 330, y + 14]),
                          fill=[TEAL, CREAM, ORANGE][i])
    # stars in the inner sky
    for (x, y, r) in [(300, 300, 16), (724, 268, 20), (262, 452, 12),
                      (756, 470, 13), (352, 232, 11), (668, 560, 10)]:
        star(inner, x, y, r, CREAM)
    # orbit ring around the operator
    ring = []
    for i in range(97):
        a = 2 * math.pi * i / 96
        x = CX + 272 * math.cos(a)
        y = 500 + 108 * math.sin(a) - 54 * math.cos(a)
        ring.append((x, y))
    inner.line(ring, TEAL, 9)
    inner.circle(CX + 252, 392, 17, YELLOW, INK, 4)   # satellite bead
    inner.line([(CX + 252, 392), (CX + 300, 356)], CREAM, 6)
    inner.rrect([CX + 292, 330, CX + 340, 362], 6, TEAL, INK, 4)

    # --- the operator: bold robot head silhouette, headset, glowing eyes
    hx, hy = CX, 506
    inner.line([(hx, hy - 168), (hx, hy - 226)], CREAM, 13)
    inner.circle(hx, hy - 244, 24, RED, INK, 5)
    inner.circle(hx - 8, hy - 252, 7, (255, 255, 255, 220))
    for dx in (-158, 158):                            # ear dials
        inner.circle(hx + dx, hy + 6, 40, ORANGE, INK, 6)
        inner.circle(hx + dx, hy + 6, 17, NAVY, INK, 4)
    inner.rrect([hx - 156, hy - 166, hx + 156, hy + 150], 74, CREAM, INK, 8)
    inner.rrect([hx - 156, hy - 166, hx + 156, hy - 96], 34, TEAL, INK, 6)
    inner.rrect([hx - 122, hy - 78, hx + 122, hy + 96], 56, NAVY, INK, 7)
    # sleepy-but-on-duty eyes: glowing half-lidded arcs
    for dx in (-58, 58):
        inner.d.pieslice(sc([hx + dx - 36, hy - 44, hx + dx + 36, hy + 34]),
                         0, 180, fill=YELLOW)
        inner.d.rectangle(sc([hx + dx - 38, hy - 48, hx + dx + 38, hy - 12]),
                          fill=NAVY)
        inner.line([(hx + dx - 38, hy - 12), (hx + dx + 38, hy - 12)], CREAM, 9)
    # calm mouth: small waveform, like a voice line at 3 a.m.
    wave = [(hx - 52 + i * 13, hy + 58 + (16 if i % 2 else -16) * (1 if 2 < i < 6 else 0.4))
            for i in range(9)]
    inner.line(wave, TEAL, 9)
    # headset mic boom
    inner.line([(hx + 150, hy + 30), (hx + 196, hy + 108), (hx + 96, hy + 132)],
               ORANGE, 15)
    inner.circle(hx + 88, hy + 134, 17, RED, INK, 5)
    # collar / shoulders
    inner.poly([(hx - 150, hy + 238), (hx - 96, hy + 150), (hx + 96, hy + 150),
                (hx + 150, hy + 238)], TEAL, INK, 7)
    inner.poly([(hx - 44, hy + 162), (hx + 44, hy + 162), (hx, hy + 224)],
               CREAM, INK, 5)
    inner.circle(hx, hy + 196, 13, RED, INK, 4)

    # small EST banner inside the disc, under the operator
    inner.rrect([CX - 118, 756, CX + 118, 806], 24, NAVY, YELLOW, 4)
    inner.d.text((CX * S, 782 * S), "EST. 03:00", font=font(34),
                 fill=YELLOW, anchor="mm")
    lay.putalpha(Image.composite(lay.getchannel("A"),
                                 Image.new("L", c.img.size, 0), mask))
    c.paste(lay)
    c.d.ellipse(sc([CX - 330, CY - 330, CX + 330, CY + 330]),
                outline=TEAL, width=5 * S)


def main():
    c = Canvas()
    background(c)
    patch(c)
    scene(c)
    img = c.img.convert("RGB").resize((W, W), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png", optimize=True)
    img.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "preview.png"),
             optimize=True)


if __name__ == "__main__":
    main()
