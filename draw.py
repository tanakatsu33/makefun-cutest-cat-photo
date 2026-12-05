"""Draw entry.png: a cream kitten with an orange butterfly on its nose.

Flat vector-style storybook illustration made with Pillow. Shapes are drawn
at 3x size (3072 px) and downsampled to 1024x1024 for smooth edges.
All coordinates below are given in final 1024 px space and scaled by K.
"""

import math
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

SIZE = 1024
K = 3
W = SIZE * K

# Palette
CREAM = (252, 245, 233)
CREAM_SHADE = (240, 229, 211)
OUTLINE = (214, 196, 172)
GINGER = (236, 188, 132)
EAR_PINK = (246, 182, 186)
NOSE_PINK = (238, 140, 156)
LINE = (122, 86, 80)
MOUTH = (168, 68, 84)
TONGUE = (242, 132, 146)
WHISKER = (168, 150, 140)
IRIS = (56, 168, 150)
IRIS_LIGHT = (120, 206, 182)
IRIS_RIM = (28, 98, 92)
PUPIL = (28, 38, 44)
WING_EDGE = (150, 62, 22)
WING = (246, 140, 38)
WING_LIGHT = (255, 186, 92)
BODY_DARK = (70, 46, 36)


def s(v):
    return int(round(v * K))


def box(cx, cy, rx, ry):
    return [s(cx - rx), s(cy - ry), s(cx + rx), s(cy + ry)]


def pts(seq):
    return [(s(x), s(y)) for x, y in seq]


def ellipse_poly(cx, cy, rx, ry, angle_deg, n=96):
    a = math.radians(angle_deg)
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + x * math.cos(a) - y * math.sin(a),
                    cy + x * math.sin(a) + y * math.cos(a)))
    return pts(out)


def layer(rgb=(0, 0, 0)):
    # Transparent base tinted like the paint, so blurred edges don't go dark.
    return Image.new("RGBA", (W, W), rgb + (0,))


# --------------------------------------------------------------- background
def background():
    bg = Image.new("RGB", (SIZE, SIZE))
    d = ImageDraw.Draw(bg)
    top, bottom = (216, 233, 166), (98, 150, 86)
    for y in range(SIZE):
        t = (y / (SIZE - 1)) ** 0.9
        d.line([(0, y), (SIZE, y)],
               fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    bg = bg.convert("RGBA")

    glow = Image.new("RGBA", (SIZE, SIZE), (255, 240, 190, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([880 - 270, 130 - 270, 880 + 270, 130 + 270], fill=(255, 238, 176, 150))
    gd.ellipse([880 - 120, 130 - 120, 880 + 120, 130 + 120], fill=(255, 249, 218, 210))
    glow = glow.filter(ImageFilter.GaussianBlur(100))
    bg = Image.alpha_composite(bg, glow)

    bok = Image.new("RGBA", (SIZE, SIZE), (255, 255, 236, 0))
    bd = ImageDraw.Draw(bok)
    for x, y, r, a in [(130, 160, 95, 60), (330, 80, 55, 50), (90, 520, 70, 42),
                       (950, 470, 80, 45), (690, 60, 45, 55), (925, 300, 40, 50),
                       (60, 800, 55, 35), (980, 760, 50, 35), (220, 330, 35, 40)]:
        bd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 236, a))
    bok = bok.filter(ImageFilter.GaussianBlur(6))
    bg = Image.alpha_composite(bg, bok)
    return bg.resize((W, W), Image.BICUBIC)


# ------------------------------------------------------------------- kitten
FACE = (512, 560, 370, 320)  # cx, cy, rx, ry


def draw_kitten(img):
    d = ImageDraw.Draw(img)

    # Chest / body peeking below the face.
    d.ellipse(box(512, 1090, 390, 280), fill=CREAM_SHADE, outline=OUTLINE, width=s(4))

    # Soft shadow under the chin.
    sh = layer((190, 170, 145))
    ImageDraw.Draw(sh).ellipse(box(512, 885, 260, 34), fill=(190, 170, 145, 110))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s(10))))

    # Ears (bases get covered by the face).
    for m in (1, -1):
        def X(x):
            return x if m == 1 else 1024 - x
        d.polygon(pts([(X(195), 420), (X(232), 118), (X(430), 262)]),
                  fill=CREAM, outline=OUTLINE, width=s(5))
        d.polygon(pts([(X(238), 372), (X(254), 182), (X(372), 276)]), fill=EAR_PINK)

    # Face.
    d.ellipse(box(*FACE), fill=CREAM, outline=OUTLINE, width=s(5))

    # Forehead stripes, clipped to the face.
    st = layer(GINGER)
    sd = ImageDraw.Draw(st)
    sd.polygon(pts([(497, 238), (527, 238), (518, 322), (512, 336), (506, 322)]),
               fill=GINGER + (220,))
    sd.polygon(pts([(446, 246), (472, 242), (482, 306), (476, 318), (466, 306)]),
               fill=GINGER + (200,))
    sd.polygon(pts([(578, 246), (552, 242), (542, 306), (548, 318), (558, 306)]),
               fill=GINGER + (200,))
    sd.polygon(pts([(392, 268), (414, 260), (432, 304), (426, 314), (414, 306)]),
               fill=GINGER + (170,))
    sd.polygon(pts([(632, 268), (610, 260), (592, 304), (598, 314), (610, 306)]),
               fill=GINGER + (170,))
    mask = Image.new("L", (W, W), 0)
    cx, cy, rx, ry = FACE
    ImageDraw.Draw(mask).ellipse(box(cx, cy, rx - 6, ry - 6), fill=255)
    st.putalpha(ImageChops.darker(st.getchannel("A"), mask))
    img.alpha_composite(st)

    # Cheek blush.
    bl = layer((255, 160, 165))
    bd = ImageDraw.Draw(bl)
    for x in (318, 706):
        bd.ellipse(box(x, 648, 56, 32), fill=(255, 160, 165, 95))
    img.alpha_composite(bl.filter(ImageFilter.GaussianBlur(s(10))))

    d = ImageDraw.Draw(img)

    # Muzzle puffs.
    for x in (486, 538):
        d.ellipse(box(x, 686, 36, 27), fill=(255, 252, 246))

    # Eyes: looking down and inward at the butterfly.
    # Highlights are anchored to each pupil, lit from the same upper-left
    # direction in both eyes, with a faint soft halo behind the main one.
    halo = layer((255, 255, 255))
    hd = ImageDraw.Draw(halo)
    pupils = []
    for ex, pdx in ((370, 26), (654, -26)):
        ey = 500
        px, py = ex + pdx, ey + 30
        pupils.append((px, py))
        d.ellipse(box(ex, ey, 104, 104), fill=IRIS_RIM)
        d.ellipse(box(ex, ey, 96, 96), fill=IRIS)
        d.chord(box(ex, ey + 6, 86, 86), 20, 160, fill=IRIS_LIGHT)
        d.ellipse(box(px, py, 50, 56), fill=PUPIL)
        hd.ellipse(box(px - 28, py - 32, 32, 32), fill=(255, 255, 255, 80))
    img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(s(6))))
    d = ImageDraw.Draw(img)
    for px, py in pupils:
        d.ellipse(box(px - 28, py - 32, 21, 21), fill=(255, 255, 255))
        d.ellipse(box(px + 22, py + 26, 8, 8), fill=(255, 255, 255))

    # Nose.
    d.ellipse(box(512, 650, 25, 12), fill=NOSE_PINK)
    d.polygon(pts([(489, 652), (535, 652), (512, 674)]), fill=NOSE_PINK)

    # Small open smile.
    d.chord([s(494), s(680), s(530), s(716)], 0, 180, fill=MOUTH)
    d.ellipse(box(512, 708, 10, 6), fill=TONGUE)
    d.line(pts([(512, 672), (512, 690)]), fill=LINE, width=s(3.5))
    d.arc([s(476), s(672), s(512), s(708)], 0, 180, fill=LINE, width=s(3.5))
    d.arc([s(512), s(672), s(548), s(708)], 0, 180, fill=LINE, width=s(3.5))

    # Whiskers: start at the muzzle edge, droop slightly, taper and fade.
    wl = layer(WHISKER)
    wd = ImageDraw.Draw(wl)
    for p0, c, p1 in [((452, 676), (330, 642), (196, 640)),
                      ((452, 688), (320, 682), (188, 696)),
                      ((454, 700), (330, 714), (206, 750))]:
        for m in (1, -1):
            def X(x):
                return x if m == 1 else 1024 - x
            n = 24
            prev = None
            for i in range(n + 1):
                t = i / n
                x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0]
                y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1]
                cur = (X(x), y)
                if prev:
                    wd.line(pts([prev, cur]), fill=WHISKER + (int(235 - 115 * t),),
                            width=max(1, s(2.8 - 1.6 * t)))
                prev = cur
    img.alpha_composite(wl)
    d = ImageDraw.Draw(img)

    # Raised front paw beside the right cheek.
    d.rounded_rectangle([s(742), s(790), s(842), s(1060)], radius=s(40),
                        fill=CREAM, outline=OUTLINE, width=s(4))
    d.ellipse(box(792, 790, 72, 82), fill=CREAM, outline=OUTLINE, width=s(4))
    d.line(pts([(770, 714), (774, 748)]), fill=OUTLINE, width=s(4))
    d.line(pts([(814, 714), (810, 748)]), fill=OUTLINE, width=s(4))


# ---------------------------------------------------------------- butterfly
def draw_butterfly(img):
    d = ImageDraw.Draw(img)
    bx, by = 512, 622
    for m in (1, -1):
        # Forewing (up and out), hindwing (down and out).
        fx, fy, fang = bx + m * 34, by - 30, -40 * m
        hx, hy, hang = bx + m * 24, by + 4, 25 * m
        d.polygon(ellipse_poly(hx, hy, 21, 16, hang), fill=WING_EDGE)
        d.polygon(ellipse_poly(hx, hy, 16, 11, hang), fill=WING)
        d.polygon(ellipse_poly(fx, fy, 37, 25, fang), fill=WING_EDGE)
        d.polygon(ellipse_poly(fx, fy, 31, 19, fang), fill=WING)
        d.polygon(ellipse_poly(bx + m * 22, by - 18, 14, 9, fang), fill=WING_LIGHT)
        d.ellipse(box(bx + m * 46, by - 38, 5.5, 5.5), fill=WING_EDGE)
    # Body, head, antennae.
    d.ellipse(box(bx, by, 5.5, 22), fill=BODY_DARK)
    d.ellipse(box(bx, by - 24, 6.5, 6.5), fill=BODY_DARK)
    for m in (1, -1):
        d.line(pts([(bx + m * 2, by - 28), (bx + m * 16, by - 54)]),
               fill=BODY_DARK, width=s(2))
        d.ellipse(box(bx + m * 16, by - 54, 3.2, 3.2), fill=BODY_DARK)


# ----------------------------------------------------- grass and flowers
def draw_foreground(img):
    d = ImageDraw.Draw(img)
    rng = random.Random(7)
    greens = [(78, 138, 70), (104, 166, 84), (126, 182, 96)]
    x = -10
    while x < 1034:
        w = rng.uniform(10, 18)
        h = rng.uniform(18, 40)
        lean = rng.uniform(-8, 8)
        d.polygon(pts([(x, 1026), (x + w, 1026), (x + w / 2 + lean, 1026 - h)]),
                  fill=rng.choice(greens))
        x += w * 0.6

    def flower(cx, cy, r, petal, center):
        for i in range(5):
            a = math.radians(i * 72 - 90)
            d.ellipse(box(cx + math.cos(a) * r, cy + math.sin(a) * r, r * 0.8, r * 0.8),
                      fill=petal)
        d.ellipse(box(cx, cy, r * 0.7, r * 0.7), fill=center)

    white, yellow, gold = (255, 255, 250), (255, 222, 80), (240, 170, 40)
    flower(52, 990, 8, white, yellow)
    flower(112, 1006, 6, white, yellow)
    flower(22, 1010, 5.5, yellow, gold)
    flower(962, 992, 8, white, yellow)
    flower(908, 1008, 6, yellow, gold)
    flower(1002, 1012, 5.5, white, yellow)


def main():
    img = background()
    draw_kitten(img)
    draw_butterfly(img)
    draw_foreground(img)
    out = img.resize((SIZE, SIZE), Image.LANCZOS).convert("RGB")
    path = Path(__file__).resolve().parent / "entry.png"
    out.save(path, "PNG", optimize=True)
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
