#!/usr/bin/env python3
"""Caught Red-Handed: The Guilty Cat.

Draws a flat-illustration PNG of a very guilty cat sitting in a mugshot
spotlight next to the coffee mug it definitely did not knock over.
Pure Pillow shapes: no network, no stock images, fully deterministic.
"""

import os

from PIL import Image, ImageDraw, ImageFont

SS = 2  # supersampling factor, downscaled at the end for smooth edges
W = H = 1024

# Palette
WALL = (35, 72, 79)        # deep teal mugshot wall
WALL_LINE = (52, 92, 99)   # height-chart lines
SPOT = (246, 231, 200)     # spotlight glow
FLOOR = (107, 66, 38)      # wooden table / floor
FLOOR_DARK = (88, 52, 29)
ORANGE = (238, 145, 54)    # tabby coat
ORANGE_DARK = (205, 108, 32)
CREAM = (255, 243, 222)    # muzzle / chest / caption
PINK = (240, 130, 140)
COFFEE = (74, 42, 22)
COFFEE_LIGHT = (110, 68, 36)
INK = (38, 28, 22)
WHITE = (255, 255, 255)
MUG = (198, 52, 52)        # red mug: the "red-handed" evidence
MUG_DARK = (158, 36, 36)


def s(*vals):
    """Scale design coordinates (1024 space) to the supersampled canvas."""
    return tuple(v * SS for v in vals)


def font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, size * SS)
    return ImageFont.load_default()


def paw_print(draw, cx, cy, size, color, angle=0):
    """Draw one paw print (main pad + four toes) on its own layer, rotated."""
    layer = Image.new("RGBA", s(size * 2, size * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    u = size  # unit
    # main pad
    d.ellipse(s(u * 0.55, u * 0.95, u * 1.45, u * 1.75), fill=color)
    # four toes fanned above the pad
    for tx, ty, r in ((0.38, 0.62, 0.20), (0.78, 0.38, 0.22),
                      (1.22, 0.38, 0.22), (1.62, 0.62, 0.20)):
        d.ellipse(s(u * (tx - r), u * (ty - r), u * (tx + r), u * (ty + r)),
                  fill=color)
    if angle:
        layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    return layer, (int((cx - layer.width / SS / 2) * SS),
                   int((cy - layer.height / SS / 2) * SS))


def paste_paw(img, cx, cy, size, color, angle=0):
    layer, pos = paw_print(None, cx, cy, size, color, angle)
    img.alpha_composite(layer, pos)


def draw_background(d):
    d.rectangle(s(0, 0, W, H), fill=WALL)
    # mugshot height chart: horizontal lines + a vertical ruler
    for y in range(210, 790, 96):
        d.line(s(60, y, 964, y), fill=WALL_LINE, width=4 * SS)
    d.line(s(120, 180, 120, 780), fill=WALL_LINE, width=5 * SS)
    for y in range(210, 790, 48):
        d.line(s(120, y, 152, y), fill=WALL_LINE, width=4 * SS)
    # spotlight glow behind the suspect
    glow = Image.new("RGBA", s(W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(s(90, 120, 790, 880), fill=SPOT + (70,))
    gd.ellipse(s(170, 190, 710, 830), fill=SPOT + (70,))
    return glow


def draw_floor(d):
    d.rectangle(s(0, 786, W, H), fill=FLOOR)
    for x in range(0, W + 160, 170):  # plank seams
        d.line(s(x, 786, x - 60, H), fill=FLOOR_DARK, width=4 * SS)
    d.line(s(0, 786, W, 786), fill=FLOOR_DARK, width=6 * SS)


def draw_tail(d):
    # tail curling around the left side, tip dipped in coffee
    d.arc(s(120, 700, 470, 960), start=95, end=330,
          fill=ORANGE, width=52 * SS)
    d.arc(s(120, 700, 470, 960), start=95, end=150,
          fill=ORANGE_DARK, width=52 * SS)
    d.ellipse(s(168, 872, 238, 930), fill=COFFEE)  # coffee-soaked tip


def draw_body(d):
    # haunches + torso
    d.ellipse(s(190, 560, 670, 960), fill=ORANGE)
    d.ellipse(s(255, 520, 605, 930), fill=ORANGE)
    # tabby stripes on the flanks
    for x, y in ((245, 640), (232, 720), (615, 640), (628, 720)):
        d.arc(s(x - 45, y - 28, x + 45, y + 42), start=300, end=60,
              fill=ORANGE_DARK, width=13 * SS)
    # white chest
    d.ellipse(s(330, 590, 530, 880), fill=CREAM)
    # planted front leg (viewer left), paw in the coffee
    d.rounded_rectangle(s(292, 720, 368, 930), radius=36 * SS, fill=ORANGE)
    d.ellipse(s(272, 884, 392, 952), fill=ORANGE)
    for tx in (300, 332, 364):  # toe beans, stained brown
        d.ellipse(s(tx - 13, 906, tx + 13, 938), fill=COFFEE)


def draw_raised_paw(img, d):
    """The incriminating paw, held up beside the face, dripping coffee."""
    # arm from shoulder up to the paw
    d.line(s(585, 680, 668, 545), fill=ORANGE, width=72 * SS)
    d.ellipse(s(549, 644, 621, 716), fill=ORANGE)
    # paw itself, tilted, pads facing the viewer
    layer = Image.new("RGBA", s(220, 260), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse(s(25, 30, 195, 240), fill=ORANGE + (255,))
    # coffee-soaked pads
    ld.ellipse(s(62, 118, 158, 198), fill=COFFEE + (255,))
    for tx, ty in ((48, 78), (88, 52), (132, 52), (172, 78)):
        ld.ellipse(s(tx - 21, ty - 25, tx + 21, ty + 25),
                   fill=COFFEE + (255,))
    layer = layer.rotate(-18, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(layer, s(578, 380))
    # a drip falling from the paw
    d.polygon(s(688, 612, 668, 652, 708, 652), fill=COFFEE)
    d.ellipse(s(666, 644, 710, 692), fill=COFFEE)
    d.ellipse(s(676, 652, 690, 668), fill=COFFEE_LIGHT)


def draw_head(d):
    cx, cy = 430, 405
    # ears flattened sideways in guilt (drooping, not upright)
    d.polygon(s(268, 300, 128, 352, 238, 438), fill=ORANGE)
    d.polygon(s(592, 300, 732, 352, 622, 438), fill=ORANGE)
    d.polygon(s(252, 330, 172, 360, 240, 408), fill=PINK)
    d.polygon(s(608, 330, 688, 360, 620, 408), fill=PINK)
    # head
    d.ellipse(s(cx - 235, cy - 215, cx + 235, cy + 215), fill=ORANGE)
    # forehead tabby stripes
    for dx in (-78, -26, 26, 78):
        d.line(s(cx + dx, cy - 205, cx + dx * 0.8, cy - 138),
               fill=ORANGE_DARK, width=16 * SS)
    # cheek stripes
    for side in (-1, 1):
        for i, dy in enumerate((-6, 42)):
            x0 = cx + side * 228
            d.line(s(x0, cy + dy, x0 - side * 62, cy + dy + 14),
                   fill=ORANGE_DARK, width=12 * SS)
    # cream muzzle
    d.ellipse(s(cx - 128, cy + 52, cx + 2, cy + 168), fill=CREAM)
    d.ellipse(s(cx - 2, cy + 52, cx + 128, cy + 168), fill=CREAM)
    # eyes: wide whites, pupils slid hard AWAY from the mug (to the left)
    for ex in (cx - 102, cx + 102):
        d.ellipse(s(ex - 62, cy - 62, ex + 62, cy + 42), fill=WHITE)
        d.ellipse(s(ex - 62, cy - 62, ex + 62, cy + 42),
                  outline=INK, width=5 * SS)
        px, py = ex - 34, cy - 26  # side-eye, looking up-left
        d.ellipse(s(px - 17, py - 24, px + 17, py + 24), fill=INK)
        d.ellipse(s(px - 12, py - 18, px - 2, py - 8), fill=WHITE)
    # raised, slanted guilty brows (inner ends up)
    d.line(s(cx - 168, cy - 92, cx - 52, cy - 128), fill=INK, width=13 * SS)
    d.line(s(cx + 168, cy - 92, cx + 52, cy - 128), fill=INK, width=13 * SS)
    # nose + flat wavy "act natural" mouth
    d.polygon(s(cx - 26, cy + 74, cx + 26, cy + 74, cx, cy + 104), fill=PINK)
    d.line(s(cx, cy + 104, cx, cy + 122), fill=INK, width=6 * SS)
    pts = []
    for i in range(41):
        x = cx - 62 + i * 3.1
        y = cy + 138 + (7 if (i // 5) % 2 == 0 else -7)
        pts.append((x * SS, y * SS))
    d.line(pts, fill=INK, width=7 * SS, joint="curve")
    # one coffee drip on the chin: more evidence
    d.ellipse(s(cx + 38, cy + 150, cx + 62, cy + 186), fill=COFFEE)
    # whiskers, drooping
    for side in (-1, 1):
        for dy, droop in ((86, 6), (112, 22), (138, 40)):
            d.line(s(cx + side * 108, cy + dy,
                     cx + side * 268, cy + dy + droop),
                   fill=CREAM, width=6 * SS)


def draw_spill_and_mug(img, d):
    # paw-print trail on the bare wood, walking from the mug to the suspect
    # (kept clear of the puddle so the prints stay visible)
    paste_paw(img, 742, 836, 30, COFFEE + (255,), angle=112)
    paste_paw(img, 656, 866, 30, COFFEE + (255,), angle=96)
    paste_paw(img, 566, 840, 30, COFFEE + (255,), angle=114)
    d = ImageDraw.Draw(img)
    # coffee puddle spreading from the mug's mouth toward the cat
    d.ellipse(s(452, 906, 972, 1012), fill=COFFEE)
    d.ellipse(s(528, 884, 892, 980), fill=COFFEE)
    d.ellipse(s(414, 928, 636, 998), fill=COFFEE)
    d.ellipse(s(596, 914, 752, 954), fill=COFFEE_LIGHT)  # sheen
    # splash droplets
    for x, y, r in ((492, 884, 12), (948, 896, 14), (884, 862, 9),
                    (984, 952, 11)):
        d.ellipse(s(x - r, y - r, x + r, y + r), fill=COFFEE)
    # tipped-over red mug, fully in frame, mouth pointing back at the cat:
    # draw it upright, then tip it over toward the left
    mug = Image.new("RGBA", s(300, 270), (0, 0, 0, 0))
    md = ImageDraw.Draw(mug)
    md.arc(s(196, 78, 292, 196), start=270, end=90,
           fill=MUG + (255,), width=28 * SS)                    # handle
    md.rounded_rectangle(s(52, 52, 232, 238), radius=24 * SS,
                         fill=MUG + (255,))                     # body
    md.ellipse(s(52, 28, 232, 92), fill=MUG_DARK + (255,))     # mouth rim
    md.ellipse(s(70, 40, 214, 82), fill=COFFEE + (255,))       # last coffee
    md.rectangle(s(52, 206, 232, 238), fill=MUG_DARK + (255,))  # base band
    mug = mug.rotate(102, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(mug, s(668, 700))


def draw_caption(d):
    text = "IT WASN'T ME."
    f = font(88)
    box = d.textbbox((0, 0), text, font=f)
    x = (W * SS - (box[2] - box[0])) // 2 - box[0]
    d.text((x + 5 * SS, 44 * SS), text, font=f, fill=(20, 44, 49))
    d.text((x, 38 * SS), text, font=f, fill=CREAM)


def render():
    img = Image.new("RGBA", s(W, H), WALL + (255,))
    d = ImageDraw.Draw(img)
    img.alpha_composite(draw_background(d))
    d = ImageDraw.Draw(img)
    draw_floor(d)
    draw_tail(d)
    draw_body(d)
    # the fingerprint: one coffee paw print stamped on the white chest
    paste_paw(img, 432, 742, 62, COFFEE + (235,), angle=-14)
    d = ImageDraw.Draw(img)
    draw_head(d)
    draw_raised_paw(img, d)
    d = ImageDraw.Draw(img)
    draw_spill_and_mug(img, d)
    # paw-print trail walking from the mug back to the suspect
    paste_paw(img, 700, 884, 34, COFFEE + (255,), angle=115)
    paste_paw(img, 612, 922, 34, COFFEE + (255,), angle=100)
    paste_paw(img, 512, 896, 34, COFFEE + (255,), angle=118)
    d = ImageDraw.Draw(img)
    draw_caption(d)
    return img.convert("RGB").resize((W, H), Image.LANCZOS)


def main():
    img = render()
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
        img.save(path, "PNG")
    except OSError:
        path = "entry.png"
        img.save(path, "PNG")
    print(f"wrote {path} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
