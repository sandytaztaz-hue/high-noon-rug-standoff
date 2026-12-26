#!/usr/bin/env python3
"""Wordless standoff: one robot vacuum, one stubborn sock, high noon on the rug.

Draws a single 1024x1024 PNG with Pillow. Deterministic, offline, no text.
Output: $ENTRY_PNG if set, else /output/entry.png when /output exists,
else ./entry.png next to the working directory.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

SS = 2            # supersample factor
W = 1024 * SS     # working canvas is 2048x2048, downscaled at the end
RNG = random.Random(20261226)


def P(x, y):
    return (x * SS, y * SS)


def box(x0, y0, x1, y1):
    return [x0 * SS, y0 * SS, x1 * SS, y1 * SS]


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(img, x0, y0, x1, y1, top, bottom):
    d = ImageDraw.Draw(img)
    steps = max(1, int(y1 - y0))
    for i in range(steps):
        y = y0 + i
        d.line([P(x0, y), P(x1, y)], fill=mix(top, bottom, i / steps), width=SS)


def soft_ellipse(base, cx, cy, rx, ry, color, alpha, blur=14):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=color + (alpha,))
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur * SS)))


def soft_poly(base, pts, color, alpha, blur=10):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.polygon([P(x, y) for x, y in pts], fill=color + (alpha,))
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur * SS)))


def line(d, pts, fill, width):
    d.line([P(x, y) for x, y in pts], fill=fill, width=int(width * SS), joint="curve")
    for x, y in (pts[0], pts[-1]):
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def dust_puff(img, cx, cy, scale, alpha=110):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for dx, dy, r in [(-38, 6, 26), (-12, -8, 34), (18, 2, 30), (42, 10, 20), (0, 14, 36)]:
        d.ellipse(box(cx + dx * scale - r * scale, cy + dy * scale - r * 0.62 * scale,
                      cx + dx * scale + r * scale, cy + dy * scale + r * 0.62 * scale),
                  fill=(238, 220, 188, alpha))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(7 * SS)))


# ---------------------------------------------------------------- room
def draw_room(img):
    d = ImageDraw.Draw(img)
    vgrad(img, 0, 0, 1024, 585, (246, 224, 178), (232, 190, 138))       # warm wall
    vgrad(img, 0, 585, 1024, 1024, (168, 108, 62), (120, 72, 40))      # floor
    d = ImageDraw.Draw(img)
    # floorboards: seams + grain
    for i, y in enumerate(range(600, 1030, 46)):
        d.line([P(0, y), P(1024, y)], fill=(96, 56, 30), width=3 * SS)
        for _ in range(7):
            gx = RNG.uniform(0, 980)
            gy = y + RNG.uniform(8, 38)
            ln = RNG.uniform(30, 110)
            d.arc(box(gx, gy, gx + ln, gy + 9), 0, 180, fill=(140, 88, 48), width=2 * SS)
    for x in range(60, 1024, 170):                                      # board end joints
        d.line([P(x, 585), P(x - 26, 1024)], fill=(104, 62, 34), width=2 * SS)
    d.rectangle(box(0, 566, 1024, 592), fill=(214, 170, 116))           # skirting
    d.line([P(0, 566), P(1024, 566)], fill=(176, 132, 84), width=3 * SS)
    # wallpaper diamonds, faint
    for gy in range(46, 540, 74):
        for gx in range(40, 1000, 74):
            if 360 < gx < 680 and gy < 470:
                continue
            d.polygon([P(gx, gy - 9), P(gx + 9, gy), P(gx, gy + 9), P(gx - 9, gy)],
                      outline=(236, 202, 152), width=2 * SS)


def draw_window(img):
    d = ImageDraw.Draw(img)
    # noon glare halo
    soft_ellipse(img, 520, 240, 300, 250, (255, 244, 200), 90, blur=40)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box(392, 52, 652, 452), radius=14 * SS, fill=(120, 78, 44))
    vgrad(img, 410, 70, 634, 434, (255, 246, 205), (255, 214, 140))
    d = ImageDraw.Draw(img)
    d.ellipse(box(468, 96, 576, 204), fill=(255, 252, 230))             # sun disc
    soft_ellipse(img, 522, 150, 90, 90, (255, 250, 215), 120, blur=22)
    d = ImageDraw.Draw(img)
    for y in range(86, 440, 34):                                        # venetian blinds
        d.rounded_rectangle(box(410, y, 634, y + 17), radius=7 * SS, fill=(250, 236, 205),
                            outline=(196, 156, 104), width=2 * SS)
    d.line([P(452, 70), P(452, 434)], fill=(180, 140, 92), width=3 * SS)
    d.line([P(592, 70), P(592, 434)], fill=(180, 140, 92), width=3 * SS)
    d.rectangle(box(378, 440, 666, 462), fill=(132, 88, 50))            # sill
    # curtains
    for x0, flip in ((352, 1), (652, -1)):
        pts = [(x0, 40), (x0 + 52 * flip, 40)]
        for i in range(9):
            y = 40 + i * 52
            pts.append((x0 + (34 + 14 * math.sin(i * 1.7)) * flip, y))
        pts.append((x0, 470))
        d.polygon([P(x, y) for x, y in pts], fill=(166, 62, 52))
        for i in range(4):
            fx = x0 + (12 + i * 12) * flip
            line(d, [(fx, 52), (fx + 4 * flip, 250), (fx, 458)], (138, 46, 40), 5)
    d.line([P(340, 42), P(704, 42)], fill=(96, 60, 34), width=7 * SS)   # curtain rod
    for x in (336, 708):
        d.ellipse(box(x - 11, 31, x + 11, 53), fill=(150, 104, 58))
    # hard noon shaft slanting down onto the rug
    soft_poly(img, [(430, 452), (620, 452), (860, 940), (430, 940)], (255, 238, 180), 52, blur=16)
    soft_poly(img, [(470, 452), (540, 452), (700, 940), (520, 940)], (255, 246, 205), 46, blur=10)


def draw_pictures(img):
    d = ImageDraw.Draw(img)
    # framed cactus print, left of window
    d.rounded_rectangle(box(96, 96, 252, 292), radius=8 * SS, fill=(110, 70, 40))
    d.rectangle(box(112, 112, 236, 276), fill=(250, 232, 196))
    d.ellipse(box(186, 128, 222, 164), fill=(240, 170, 70))
    d.line([P(112, 248), P(236, 248)], fill=(196, 130, 76), width=4 * SS)
    line(d, [(160, 248), (160, 168)], (74, 128, 84), 17)
    line(d, [(160, 206), (132, 206), (132, 182)], (74, 128, 84), 12)
    line(d, [(160, 192), (190, 192), (190, 166)], (74, 128, 84), 12)
    # framed boot print, right of window
    d.rounded_rectangle(box(772, 96, 928, 292), radius=8 * SS, fill=(110, 70, 40))
    d.rectangle(box(788, 112, 912, 276), fill=(250, 232, 196))
    d.ellipse(box(806, 128, 842, 164), fill=(240, 170, 70))
    d.line([P(788, 248), P(912, 248)], fill=(196, 130, 76), width=4 * SS)
    boot = [(838, 150), (876, 150), (876, 214), (902, 232), (902, 248), (838, 248)]
    d.polygon([P(x, y) for x, y in boot], fill=(146, 84, 48))
    d.rectangle(box(838, 150, 876, 168), fill=(110, 60, 34))
    d.polygon([P(838, 248), P(856, 248), P(850, 262), P(838, 262)], fill=(110, 60, 34))


def draw_sofa(img):
    d = ImageDraw.Draw(img)
    soft_ellipse(img, 340, 618, 270, 34, (60, 34, 18), 90)
    d = ImageDraw.Draw(img)
    body, dark, lite = (62, 110, 112), (44, 84, 88), (84, 134, 134)
    d.rounded_rectangle(box(120, 372, 560, 560), radius=42 * SS, fill=body)          # back
    for x in (150, 300, 450):                                                        # back cushions
        d.rounded_rectangle(box(x, 396, x + 128, 520), radius=26 * SS, fill=lite,
                            outline=dark, width=3 * SS)
    d.rounded_rectangle(box(104, 470, 196, 622), radius=34 * SS, fill=dark)          # arms
    d.rounded_rectangle(box(484, 470, 576, 622), radius=34 * SS, fill=dark)
    d.rounded_rectangle(box(150, 512, 530, 606), radius=24 * SS, fill=body)          # seat
    for x in (176, 330):
        d.rounded_rectangle(box(x, 522, x + 140, 592), radius=18 * SS, fill=lite,
                            outline=dark, width=3 * SS)
    d.rounded_rectangle(box(392, 452, 478, 540), radius=16 * SS, fill=(214, 148, 64))  # cushion
    d.rounded_rectangle(box(206, 452, 288, 540), radius=16 * SS, fill=(186, 78, 62))
    d.rectangle(box(140, 600, 540, 632), fill=(36, 66, 70))                          # shadow gap
    for x in (150, 512):
        d.rectangle(box(x, 622, x + 18, 648), fill=(70, 44, 26))


def draw_armchair(img):
    d = ImageDraw.Draw(img)
    soft_ellipse(img, 908, 622, 150, 30, (60, 34, 18), 90)
    d = ImageDraw.Draw(img)
    body, dark, lite = (150, 84, 58), (118, 62, 42), (176, 108, 76)
    d.rounded_rectangle(box(796, 392, 1030, 566), radius=44 * SS, fill=body)
    d.rounded_rectangle(box(828, 420, 998, 536), radius=30 * SS, fill=lite, outline=dark, width=3 * SS)
    d.rounded_rectangle(box(778, 486, 862, 626), radius=32 * SS, fill=dark)
    d.rounded_rectangle(box(962, 486, 1046, 626), radius=32 * SS, fill=dark)
    d.rounded_rectangle(box(824, 524, 1002, 610), radius=22 * SS, fill=body)
    d.rounded_rectangle(box(852, 470, 940, 556), radius=16 * SS, fill=(84, 118, 110))
    d.rectangle(box(820, 600, 1006, 630), fill=(96, 50, 34))
    for x in (836, 966):
        d.rectangle(box(x, 622, x + 18, 648), fill=(70, 44, 26))


def draw_dock(img):
    """Charging dock behind the vacuum, sheriff-office silhouette."""
    d = ImageDraw.Draw(img)
    soft_ellipse(img, 96, 706, 96, 22, (60, 34, 18), 90)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box(28, 452, 168, 706), radius=26 * SS, fill=(52, 56, 66))
    d.rounded_rectangle(box(28, 452, 168, 520), radius=26 * SS, fill=(70, 76, 90))
    d.rounded_rectangle(box(52, 540, 144, 700), radius=20 * SS, fill=(34, 38, 48))
    d.ellipse(box(82, 486, 114, 518), fill=(120, 220, 190))             # charge light
    d.ellipse(box(90, 494, 106, 510), fill=(210, 255, 235))
    for i in range(3):                                                  # vent slats
        y = 566 + i * 26
        d.line([P(66, y), P(130, y)], fill=(86, 94, 110), width=6 * SS)
    d.polygon([P(28, 452), P(168, 452), P(148, 420), P(48, 420)], fill=(40, 44, 54))


def draw_rug(img):
    d = ImageDraw.Draw(img)
    outer = [(96, 648), (928, 648), (1006, 972), (18, 972)]
    d.polygon([P(x, y) for x, y in outer], fill=(146, 52, 44))
    mid = [(126, 672), (898, 672), (966, 948), (58, 948)]
    d.polygon([P(x, y) for x, y in mid], fill=(222, 190, 140))
    inner = [(158, 694), (866, 694), (924, 926), (100, 926)]
    d.polygon([P(x, y) for x, y in inner], fill=(196, 96, 66))
    # woven border diamonds
    for i in range(15):
        t = i / 14
        for (x0, y0), (x1, y1) in [((126, 660), (898, 660)), ((58, 960), (966, 960))]:
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            r = 11 if y < 700 else 15
            d.polygon([P(x, y - r), P(x + r, y), P(x, y + r), P(x - r, y)], fill=(146, 52, 44))
    for i in range(6):
        t = i / 5
        for (x0, y0), (x1, y1) in [((112, 684), (44, 936)), ((912, 684), (980, 936))]:
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            d.polygon([P(x, y - 12), P(x + 12, y), P(x, y + 12), P(x - 12, y)], fill=(146, 52, 44))
    # inner field: dusty street, weave speckle + centre dashes of worn pile
    for _ in range(2600):
        x = RNG.uniform(120, 905)
        y = RNG.uniform(700, 920)
        c = RNG.choice([(214, 122, 84), (182, 84, 58), (228, 150, 102), (170, 76, 52)])
        d.line([P(x, y), P(x + RNG.uniform(4, 10), y)], fill=c, width=2 * SS)
    for i in range(7):                                                  # worn centre line
        x = 210 + i * 92
        d.rounded_rectangle(box(x, 800, x + 46, 812), radius=6 * SS, fill=(232, 196, 146))
    # fringe at the near edge
    for x in range(40, 990, 22):
        d.line([P(x, 972), P(x - 4, 998)], fill=(232, 204, 158), width=4 * SS)
    # blind-light stripes across the rug
    for i in range(5):
        x = 470 + i * 78
        soft_poly(img, [(x, 700), (x + 34, 700), (x + 92, 930), (x + 40, 930)],
                  (255, 242, 196), 40, blur=6)


def draw_dust_bunnies(img):
    """Three onlookers peeking from under the sofa."""
    d = ImageDraw.Draw(img)
    for cx, cy, r, shade in [(322, 628, 30, (176, 168, 160)), (422, 636, 26, (156, 148, 140)),
                             (516, 626, 30, (190, 180, 168))]:
        for k in range(9):                                              # fuzzy rim
            a = k / 9 * math.tau
            fx, fy = cx + math.cos(a) * r * 0.82, cy + math.sin(a) * r * 0.62
            d.ellipse(box(fx - r * 0.42, fy - r * 0.34, fx + r * 0.42, fy + r * 0.34), fill=shade)
        d.ellipse(box(cx - r, cy - r * 0.78, cx + r, cy + r * 0.78), fill=shade)
        for ex in (-0.34, 0.34):                                        # wide eyes, fixed on duel
            d.ellipse(box(cx + ex * r - 8, cy - 12, cx + ex * r + 8, cy + 6), fill=(252, 250, 244))
            d.ellipse(box(cx + ex * r - 3.5, cy - 8, cx + ex * r + 3.5, cy + 2), fill=(40, 34, 30))
        d.arc(box(cx - 7, cy + 6, cx + 7, cy + 18), 15, 165, fill=(90, 80, 74), width=3 * SS)


def draw_tumbleweed(img, cx, cy):
    d = ImageDraw.Draw(img)
    soft_ellipse(img, cx + 26, cy + 52, 74, 15, (70, 40, 22), 80)
    d = ImageDraw.Draw(img)
    for _ in range(46):
        a = RNG.uniform(0, math.tau)
        r0 = RNG.uniform(6, 30)
        r1 = RNG.uniform(38, 62)
        x0, y0 = cx + math.cos(a) * r0, cy + math.sin(a) * r0 * 0.86
        x1, y1 = cx + math.cos(a + RNG.uniform(-0.7, 0.7)) * r1, cy + math.sin(a) * r1 * 0.86
        mx, my = (x0 + x1) / 2 + RNG.uniform(-16, 16), (y0 + y1) / 2 + RNG.uniform(-16, 16)
        c = RNG.choice([(196, 156, 96), (172, 128, 74), (218, 182, 120), (150, 110, 64)])
        line(d, [(x0, y0), (mx, my), (x1, y1)], c, 3.2)
    for _ in range(10):                                                 # stray hairs trailing
        x = cx - RNG.uniform(60, 130)
        y = cy + RNG.uniform(18, 52)
        d.arc(box(x, y, x + RNG.uniform(26, 54), y + 12), 180, 360, fill=(172, 128, 74), width=2 * SS)


# ---------------------------------------------------------------- duelists
def draw_vacuum(img):
    cx, cy = 300, 806
    # long noon shadow stretching toward the sock
    soft_poly(img, [(cx - 190, cy + 66), (cx + 210, cy + 60), (cx + 430, cy + 118),
                    (cx - 120, cy + 124)], (74, 36, 26), 105, blur=12)
    dust_puff(img, cx - 238, cy + 58, 1.15, alpha=120)
    d = ImageDraw.Draw(img)
    # side brush cocked back like a gunslinger's hand over the holster
    hub = (cx + 202, cy + 58)
    for ang, ln in [(-64, 92), (-38, 108), (-12, 112), (14, 100), (40, 84)]:
        a = math.radians(ang)
        tip = (hub[0] + math.cos(a) * ln, hub[1] + math.sin(a) * ln + 30)
        mid = (hub[0] + math.cos(a) * ln * 0.55, hub[1] + math.sin(a) * ln * 0.4 + 2)
        line(d, [hub, mid, tip], (246, 204, 92), 12)
        d.ellipse(box(tip[0] - 6, tip[1] - 6, tip[0] + 6, tip[1] + 6), fill=(252, 220, 130))
    # body: stacked discs for a fat round shell, leaning into the duel
    d.ellipse(box(cx - 232, cy - 58, cx + 232, cy + 104), fill=(38, 42, 52))       # underside
    d.ellipse(box(cx - 232, cy - 96, cx + 232, cy + 76), fill=(64, 72, 88))        # bumper band
    d.ellipse(box(cx - 224, cy - 122, cx + 224, cy + 44), fill=(96, 108, 128))     # shell
    d.ellipse(box(cx - 206, cy - 138, cx + 206, cy + 18), fill=(128, 142, 162))    # top plate
    d.ellipse(box(cx - 206, cy - 138, cx + 206, cy + 18), outline=(52, 60, 74), width=5 * SS)
    d.arc(box(cx - 190, cy - 126, cx + 150, cy - 6), 150, 300, fill=(196, 208, 224), width=10 * SS)
    # front bumper + sensor strip facing the sock
    d.arc(box(cx + 96, cy - 104, cx + 238, cy + 66), -72, 72, fill=(44, 50, 62), width=20 * SS)
    d.arc(box(cx + 128, cy - 78, cx + 232, cy + 44), -58, 58, fill=(30, 34, 44), width=13 * SS)
    for i in range(4):                                                  # cliff sensors
        a = math.radians(-42 + i * 28)
        sx, sy = cx + 196 + math.cos(a) * 26, cy - 18 + math.sin(a) * 52
        d.ellipse(box(sx - 7, sy - 7, sx + 7, sy + 7), fill=(120, 220, 190))
    # lidar turret, tilted like a hat brim pulled low
    tx, ty = cx - 58, cy - 138
    d.ellipse(box(tx - 74, ty - 16, tx + 80, ty + 30), fill=(52, 60, 74))
    d.rounded_rectangle(box(tx - 58, ty - 58, tx + 58, ty + 12), radius=20 * SS, fill=(78, 90, 108))
    d.ellipse(box(tx - 58, ty - 72, tx + 58, ty - 34), fill=(110, 124, 144))
    d.rectangle(box(tx + 18, ty - 50, tx + 52, ty - 22), fill=(26, 30, 40))         # lidar eye slit
    d.ellipse(box(tx + 34, ty - 44, tx + 46, ty - 30), fill=(255, 96, 80))
    # dustbin seam + buttons on the top plate
    d.arc(box(cx - 150, cy - 112, cx + 96, cy + 2), 96, 268, fill=(84, 96, 114), width=4 * SS)
    for bx, by, c in [(cx + 96, cy - 84, (120, 220, 190)), (cx + 138, cy - 66, (240, 196, 84))]:
        d.ellipse(box(bx - 13, by - 10, bx + 13, by + 10), fill=c, outline=(52, 60, 74), width=3 * SS)
    # the glare: one narrowed sensor eye on the front slope
    ex, ey = cx + 150, cy - 96
    d.polygon([P(ex - 44, ey), P(ex - 8, ey - 24), P(ex + 46, ey - 8), P(ex + 30, ey + 16),
               P(ex - 22, ey + 18)], fill=(250, 248, 240), outline=(40, 46, 58), width=4 * SS)
    d.ellipse(box(ex + 8, ey - 13, ex + 34, ey + 13), fill=(34, 30, 28))
    d.ellipse(box(ex + 22, ey - 9, ex + 30, ey - 1), fill=(255, 255, 255))
    line(d, [(ex - 50, ey - 26), (ex + 46, ey - 12)], (36, 40, 50), 11)  # angry brow
    # gritted vent grille low on the bumper
    for i in range(4):
        gx = cx + 150 + i * 17
        d.line([P(gx, cy + 26), P(gx - 6, cy + 52)], fill=(28, 32, 42), width=6 * SS)
    d.ellipse(box(hub[0] - 17, hub[1] - 17, hub[0] + 17, hub[1] + 17), fill=(70, 78, 94),
              outline=(40, 46, 58), width=4 * SS)
    d.ellipse(box(hub[0] - 6, hub[1] - 6, hub[0] + 6, hub[1] + 6), fill=(240, 196, 84))


def sock_mask():
    """Silhouette of the standing sock: cuff up, toe pointed left at the vacuum."""
    m = Image.new("L", (W, W), 0)
    d = ImageDraw.Draw(m)
    path = [(756, 556), (748, 656), (738, 742), (706, 800), (652, 828), (616, 824)]
    line(d, path, 255, 118)
    d.ellipse(box(552, 768, 672, 884), fill=255)                        # toe bulb
    d.ellipse(box(676, 730, 806, 858), fill=255)                        # heel bulb
    return m


def draw_sock(img):
    # long shadow reaching back toward the vacuum
    soft_poly(img, [(648, 868), (806, 862), (560, 928), (430, 920)], (74, 36, 26), 100, blur=12)
    dust_puff(img, 790, 872, 0.9, alpha=105)
    mask = sock_mask()
    sock = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(sock)
    d.rectangle(box(520, 470, 880, 920), fill=(252, 243, 224, 255))
    for y in (688, 782):                                                # bold stripes
        d.rectangle(box(520, y, 880, y + 34), fill=(200, 54, 50, 255))
    d.ellipse(box(540, 758, 640, 894), fill=(200, 54, 50, 255))         # red toe cap
    d.ellipse(box(716, 776, 816, 876), fill=(200, 54, 50, 255))         # red heel patch
    img.paste(sock, (0, 0), mask)
    soft_poly(img, [(792, 560), (824, 560), (812, 860), (786, 860)], (120, 84, 60), 46, blur=8)
    d = ImageDraw.Draw(img)
    # outline traced from the same path
    path = [(756, 556), (748, 656), (738, 742), (706, 800), (652, 828), (616, 824)]
    for dx, dy in [(-59, 0), (59, 0)]:
        line(d, [(x + dx, y) for x, y in path[:4]], (96, 52, 44), 6)
    d.arc(box(552, 768, 672, 884), 55, 305, fill=(96, 52, 44), width=6 * SS)
    d.arc(box(676, 730, 806, 858), -70, 95, fill=(96, 52, 44), width=6 * SS)
    # cuff flopped like a hat brim, pulled low over the glare
    d.ellipse(box(656, 516, 862, 584), fill=(200, 54, 50), outline=(96, 52, 44), width=6 * SS)
    d.ellipse(box(686, 500, 836, 558), fill=(220, 76, 66), outline=(96, 52, 44), width=5 * SS)
    for x in range(704, 828, 22):                                       # cuff ribbing
        d.line([P(x, 510), P(x - 4, 550)], fill=(162, 42, 40), width=5 * SS)
    d.ellipse(box(656, 516, 862, 584), outline=(96, 52, 44), width=6 * SS)
    # defiant narrowed eye under the brim
    ex, ey = 726, 622
    d.polygon([P(ex - 40, ey), P(ex - 6, ey - 20), P(ex + 40, ey - 4), P(ex + 24, ey + 15),
               P(ex - 20, ey + 16)], fill=(252, 250, 244), outline=(80, 44, 38), width=4 * SS)
    d.ellipse(box(ex - 32, ey - 11, ex - 8, ey + 11), fill=(36, 30, 28))
    d.ellipse(box(ex - 28, ey - 8, ex - 20, ey), fill=(255, 255, 255))
    line(d, [(ex - 46, ey - 28), (ex + 42, ey - 40)], (80, 44, 38), 10)  # brow, angled down-left
    # gritted mouth seam
    d.arc(box(690, 646, 740, 680), 200, 340, fill=(96, 52, 44), width=5 * SS)
    for i in range(3):
        gx = 702 + i * 13
        d.line([P(gx, 654), P(gx, 666)], fill=(96, 52, 44), width=4 * SS)
    # one sweat drop flying off — nerves of steel, almost
    sx, sy = 838, 610
    d.polygon([P(sx, sy - 26), P(sx + 15, sy + 8), P(sx - 15, sy + 8)], fill=(140, 205, 235))
    d.ellipse(box(sx - 15, sy - 4, sx + 15, sy + 22), fill=(140, 205, 235))
    d.ellipse(box(sx - 8, sy + 2, sx - 1, sy + 12), fill=(225, 245, 255))
    # heel planted, toe dug in: scuff marks
    for i in range(3):
        y = 884 + i * 13
        d.arc(box(596 - i * 16, y, 700 - i * 10, y + 22), 10, 170, fill=(120, 62, 44), width=4 * SS)


def draw_fallen_sock(img):
    """The second sock, fainted flat at the rug's edge."""
    d = ImageDraw.Draw(img)
    soft_ellipse(img, 902, 916, 104, 22, (74, 36, 26), 80)
    d = ImageDraw.Draw(img)
    path = [(830, 912), (892, 900), (940, 904), (962, 872)]
    line(d, path, (176, 204, 230), 50)
    line(d, [(862, 904), (864, 910)], (244, 248, 252), 52)
    line(d, [(918, 900), (920, 906)], (244, 248, 252), 52)
    d.arc(box(802, 886, 858, 938), 70, 300, fill=(92, 116, 142), width=4 * SS)
    d.arc(box(818, 888, 866, 936), 80, 290, fill=(120, 164, 204), width=9 * SS)
    d.rounded_rectangle(box(938, 832, 992, 892), radius=12 * SS, fill=(150, 182, 212),
                        outline=(92, 116, 142), width=4 * SS)
    for x in range(950, 988, 12):
        d.line([P(x, 838), P(x - 2, 886)], fill=(116, 148, 180), width=4 * SS)
    # dizzy swirl above it
    pts = []
    for i in range(40):
        t = i / 39
        a = t * math.tau * 2.2
        r = 4 + t * 22
        pts.append((884 + math.cos(a) * r, 838 + math.sin(a) * r * 0.62))
    line(d, pts, (250, 240, 210), 4)


def draw_foreground(img):
    d = ImageDraw.Draw(img)
    # scattered crumbs / lint along the street
    for _ in range(46):
        x = RNG.uniform(120, 920)
        y = RNG.uniform(716, 928)
        r = RNG.uniform(2.5, 6)
        c = RNG.choice([(232, 204, 158), (160, 96, 62), (240, 220, 180)])
        d.ellipse(box(x - r, y - r * 0.6, x + r, y + r * 0.6), fill=c)
    # vignette to stage the duel: dark only outside a soft central ellipse
    mask = Image.new("L", (W, W), 255)
    md = ImageDraw.Draw(mask)
    md.ellipse(box(-240, -220, 1264, 1200), fill=0)
    mask = mask.filter(ImageFilter.GaussianBlur(110 * SS))
    edge = Image.new("RGBA", (W, W), (46, 24, 14, 105))
    edge.putalpha(mask.point(lambda v: v * 105 // 255))
    img.alpha_composite(edge)


def render():
    img = Image.new("RGBA", (W, W), (246, 224, 178, 255))
    draw_room(img)
    draw_window(img)
    draw_pictures(img)
    draw_sofa(img)
    draw_armchair(img)
    draw_dock(img)
    draw_rug(img)
    draw_dust_bunnies(img)
    draw_tumbleweed(img, 566, 706)
    draw_foreground(img)
    draw_vacuum(img)
    draw_sock(img)
    draw_fallen_sock(img)
    out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    return out


def main():
    target = os.environ.get("ENTRY_PNG")
    if not target:
        target = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    folder = os.path.dirname(os.path.abspath(target))
    os.makedirs(folder, exist_ok=True)
    render().save(target, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
