"""Composite the 3D space pilot over a procedural neon skyline."""

import random
import sys
from math import sin, cos, pi, tau
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageChops
from scene import HERE, OUT, Studio, bloom

W, H = 1600, 680
N = 108
SIZE = 705


def color(x, stops, palette):
    return np.stack(
        [np.interp(x, stops, channel) for channel in zip(*palette)], axis=-1
    )


def image(array):
    return Image.fromarray(np.uint8(np.clip(array, 0, 255)))


def clouds(x):
    rng = np.random.default_rng(132)
    field = np.zeros_like(x, dtype=float)
    for k in range(7):
        size = 2**k
        noise = rng.uniform(-1, 1, (4 * size, 9 * size))
        field += (
            np.array(
                Image.fromarray(noise.astype("float32")).resize(
                    (W, H), Image.Resampling.BICUBIC
                )
            )
            * 0.67**k
        )
    return field


def skyline():
    y, x = np.mgrid[:H, :W]
    f = clouds(x)
    a = np.exp(-(((x - 1307) / 563) ** 2))
    back = color(
        y / H,
        [0, 0.42, 0.63, 0.80, 1],
        [(11, 7, 41), (22, 12, 66), (43, 17, 100), (122, 35, 160), (239, 39, 154)],
    )
    sun = color(
        y / H,
        [0, 0.27, 0.49, 0.64, 0.76, 0.88, 1],
        [
            (21, 14, 85),
            (56, 46, 191),
            (154, 42, 216),
            (251, 67, 184),
            (255, 131, 123),
            (249, 157, 84),
            (202, 67, 144),
        ],
    )
    data = back + (sun - back) * a[:, :, None]
    ridge = 478 - 0.41 * x + 93 * np.sin(x / 356) + 76 * f
    neb = np.exp(-(((y - ridge) / 134) ** 2)) * (np.clip(f + 0.55, 0, 2))
    data += neb[:, :, None] * [38, 7, 69] * (0.26 + 0.69 * a[:, :, None])
    arc = 382 - 0.24 * x + 0.00038 * (x - 1059) ** 2 + 60 * f
    data += np.exp(-(((y - arc) / 59) ** 2))[:, :, None] * a[:, :, None] * [11, 68, 109]
    mist = np.exp(-(((y - 507) / 88) ** 2)) * np.maximum(0, f + 0.37)
    data += mist[:, :, None] * [39, 16, 27]
    data += np.exp(-(((x - 223) / 310) ** 2) - ((y - 69) / 164) ** 2)[:, :, None] * [
        1,
        19,
        48,
    ]
    data += np.exp(-(((x - 725) / 172) ** 2) - ((y - 143) / 128) ** 2)[:, :, None] * [
        25,
        3,
        67,
    ]
    data += np.random.default_rng(361).normal(0, 1.55, (H, W, 1))
    sky = image(data)
    d = ImageDraw.Draw(sky, "RGBA")
    rng = random.Random(166)
    for _ in range(1430):
        xx = rng.randrange(W)
        yy = rng.randrange(570)
        r = rng.choice([0.36, 0.43, 0.55, 0.68, 1.0, 1.37])
        visibility = 0.25 if (55 < xx < 901 and 90 < yy < 429) else 1
        c = rng.choice([(252, 234, 255), (149, 203, 255), (255, 170, 216)])
        d.ellipse(
            (xx - r, yy - r, xx + r, yy + r),
            fill=(*c, round(visibility * rng.uniform(28, 194))),
        )
    for k in range(2):
        mx = np.linspace(0, W, 45)
        my = [rng.uniform(475, 559) + k * 55 + 44 * sin(xx * 0.004) for xx in mx]
        points = [(i, round(np.interp(i, mx, my) + rng.random() * 4)) for i in range(W)]
        d.polygon([(0, H), *points, (W, H)], [(73, 38, 150, 90), (71, 17, 120, 136)][k])
    glows = Image.new("RGB", (W, H))
    g = ImageDraw.Draw(glows)
    # Thousands of windows are sampled once, so the skyline stays still.
    for layer in range(4):
        xx = -8
        while xx < W:
            width = rng.randint(9 + layer * 7, 31 + layer * 14)
            h = int(
                (rng.uniform(84, 179) - layer * 29)
                * (1 + 0.32 * cos(xx / 157 + 0.5) + 0.08 * sin(xx / 24))
            )
            if 64 < xx < 941:
                h = min(h, 196)
            if xx > 1500 or xx < 43:
                h += rng.randint(9, 88)
            top = H - max(16, h)
            base = [(89, 38, 157), (55, 23, 118), (26, 16, 80), (9, 10, 39)][layer]
            tone = tuple(max(0, k + rng.randint(-6, 5)) for k in base)
            neon = rng.choice(
                [
                    (254, 44, 163),
                    (102, 105, 255),
                    (29, 210, 255),
                    (251, 126, 73),
                    (204, 69, 255),
                ]
            )
            bright = rng.random()
            d.rectangle((xx, top, xx + width, H), fill=tone)
            d.rectangle((xx, top, xx + int(width * 0.31), H), fill=(10, 10, 41, 87))
            if bright > 0.57:
                d.rectangle(
                    (xx + width * 0.2, top - 8, xx + width * 0.75, top), fill=tone
                )
                mast = xx + width // 2
                tip = top - rng.randint(13, 52)
                d.line((mast, top, mast, tip), fill=tone, width=2)
                d.ellipse((mast - 1, tip - 1, mast + 1, tip + 1), fill=neon)
                g.ellipse((mast - 3, tip - 3, mast + 3, tip + 3), fill=neon)
            if bright > 0.76:
                d.line((xx + 1, top, xx + width - 1, top), fill=neon, width=2)
                g.line((xx, top, xx + width, top), fill=neon, width=3)
                if layer >= 1:
                    d.line(
                        (xx + width - 3, top, xx + width - 3, H),
                        fill=(*neon, 178),
                        width=2,
                    )
            cell = 4 + layer
            for row in range(top + 6, H, cell + 1):
                if rng.random() < 0.19:
                    continue
                for col in range(xx + 3, xx + width - 4, cell):
                    if rng.random() > 0.43:
                        continue
                    c = (
                        neon
                        if rng.random() < 0.7
                        else rng.choice(
                            [(255, 178, 97), (99, 154, 255), (206, 102, 222)]
                        )
                    )
                    d.rectangle(
                        (col, row, col + layer + 1, row + 1),
                        fill=(*c, rng.randrange(60, 237)),
                    )
            xx += width + rng.randint(0, 3)
    sky = ImageChops.add(sky, glows.filter(ImageFilter.GaussianBlur(7)))
    return sky


def planet(im, x0, y0, scale):
    # Analytic sphere shading, latitude bands and translucent ring plane.
    side = round(scale * 4.5)
    yy, xx = np.mgrid[:side, :side]
    x = (xx - side / 2) / scale
    y = (yy - side / 2) / scale
    u = x * 0.914 - y * 0.406
    v = x * 0.406 + y * 0.914
    r2 = u * u + v * v
    z = np.sqrt(np.maximum(0, 1 - r2))
    shadow = np.clip(0.58 - 0.46 * u - 0.71 * v + 0.34 * z, 0, 1)
    surface = (
        v * 0.86 + 0.39 * z + 0.036 * np.sin(u * 6.0 + v * 3.0) + 0.008 * np.cos(28 * u)
    )
    bands = (
        0.20 * np.cos(surface * 16.0)
        + 0.08 * np.sin(surface * 38.0)
        + 0.06 * np.cos(surface * 91.0)
    )
    globe = color(
        np.clip(0.44 - 0.38 * surface + bands, 0, 1),
        [0, 0.26, 0.43, 0.73, 1],
        [
            (86, 43, 233),
            (193, 42, 227),
            (255, 91, 167),
            (255, 142, 77),
            (255, 229, 143),
        ],
    )
    globe = globe * (0.25 + 0.75 * shadow[:, :, None]) + [18, 4, 47]
    globe += ((1 - z) ** 2)[:, :, None] * [87, 54, 151]
    ringR = np.sqrt(u * u + (v / 0.237) ** 2)
    ringVis = (
        (ringR > 1.25)
        & (ringR < 1.99)
        & ((r2 > 1) | (v > 0))
        & ((ringR < 1.75) | (ringR > 1.81))
    )
    ring = color(
        ringR,
        [1.25, 1.35, 1.63, 1.78, 1.99],
        [
            (224, 75, 220),
            (248, 96, 222),
            (255, 213, 169),
            (255, 173, 57),
            (253, 100, 200),
        ],
    )
    ring += np.sin(ringR * 72)[:, :, None] * [19, 23, 32]
    pt = (x0 - side // 2, y0 - side // 2)
    a = np.array(im.crop((*pt, pt[0] + side, pt[1] + side)), dtype=float)
    a += np.exp(-r2 * 0.68)[:, :, None] * [80, 7, 126]
    a = np.where((r2 < 1)[:, :, None], globe, a)
    a = np.where(ringVis[:, :, None], ring, a)
    im.paste(image(a), pt)


def type_mask(what, size, x, y, tracking, mono=False):
    f = ImageFont.truetype(
        str(HERE / "fonts" / ("mono.ttf" if mono else "grotesk.ttf")), size
    )
    if not mono:
        f.set_variation_by_axes([700])
    layer = Image.new("L", (W, H))
    d = ImageDraw.Draw(layer)
    for i, c in enumerate(what):
        offset = f.getlength(what[: i + 1]) - f.getlength(c) + tracking * i
        d.text((round(x + offset), y), c, font=f, anchor="ls", fill=255)
    return layer


def lettering(im):
    first = type_mask("Dharanesh", 162, 67, 303, -6.2)
    last = type_mask("Kumar Gummalla", 111, 69, 424, -3.6)
    upper = type_mask("AI & MACHINE LEARNING", 33, 231, 141, 3.35, True)
    both = ImageChops.lighter(first, last)
    glow = both.filter(ImageFilter.GaussianBlur(17))
    im.paste((44, 24, 111), (0, 0, W, H), glow)
    for i in range(13, 0, -1):
        shade = (49 + 6 * (13 - i), 23 + 4 * (13 - i), 102 + 9 * (13 - i))
        im.paste(shade, (round(i * 0.11), i, W + round(i * 0.11), H + i), both)
    y, x = np.mgrid[:H, :W]
    grad = color(
        y, [177, 239, 302], [(255, 255, 255), (251, 252, 255), (206, 219, 255)]
    )
    im.paste(image(grad), (0, 0), first)
    grad = color(
        x + y * 0.175,
        [140, 370, 560, 811, 996],
        [
            (70, 255, 237),
            (80, 208, 255),
            (176, 154, 255),
            (255, 119, 222),
            (255, 168, 107),
        ],
    )
    im.paste(image(grad), (0, 0), last)
    im.paste("#aef9ff", (0, 0, W, H), upper)
    return im


def spark(d, x, y, r, col):
    d.polygon(
        [
            (x, y - r),
            (x + r * 0.17, y - r * 0.17),
            (x + r * 0.78, y),
            (x + r * 0.17, y + r * 0.17),
            (x, y + r),
            (x - r * 0.17, y + r * 0.17),
            (x - r * 0.78, y),
            (x - r * 0.17, y - r * 0.17),
        ],
        fill=col,
    )


def background():
    sky = skyline()
    planet(sky, 898, 108, 59)
    return lettering(sky)


def frame(i, studio, bg):
    p = i / N
    t = p * tau
    im = bg.copy()
    d = ImageDraw.Draw(im, "RGBA")
    for j, (x, y, r) in enumerate(
        [
            (112, 59, 5),
            (389, 80, 7),
            (671, 48, 10),
            (874, 266, 19),
            (981, 211, 8),
            (978, 54, 10),
            (1086, 102, 8),
            (1001, 346, 13),
            (930, 483, 9),
            (749, 153, 12),
            (58, 470, 7),
            (542, 483, 9),
            (1536, 199, 11),
            (1458, 83, 15),
            (1577, 343, 8),
            (1496, 335, 16),
            (343, 503, 8),
            (761, 478, 6),
            (37, 249, 7),
        ]
    ):
        k = 0.5 + 0.5 * sin(2 * t + j * 1.88)
        c = [(157, 252, 255), (255, 185, 91), (255, 163, 238), (222, 229, 255)][j % 4]
        spark(d, x, y, r * (0.66 + 0.56 * k), (*c, int(137 + 116 * k)))
    for start, x, y, length in [
        (0.04, 1289, -20, 378),
        (0.37, 643, -10, 237),
        (0.65, 1624, 31, 295),
    ]:
        f = (p - start + 0.154) % 1
        if f < 0.39:
            k = f / 0.39
            x -= length * k
            y += length * 0.389 * k
            for j in range(141):
                d.line(
                    (x + j, y - j * 0.389, x + j + 1, y - (j + 1) * 0.389),
                    fill=(151, 237, 255, int(248 * sin(pi * k) * (1 - j / 141) ** 2)),
                    width=2,
                )
            spark(d, x, y, 6, (247, 254, 255, int(255 * sin(pi * k))))
    for j in range(19):
        a = (
            2
            + sin(pi * j / 18) ** 0.7
            * (0.5 + 0.5 * sin(t * 4 + j * 0.91) ** 2)
            * (0.57 + 0.43 * cos(t * 3 - j))
            * 29
        )
        x = 81 + j * 7
        d.rounded_rectangle(
            (x, 129 - a, x + 4, 129 + a),
            2,
            fill=(round(67 + 8 * j), round(248 - j * 4), 255),
        )
    # A light well and orbiting sparks under the engine.
    cx = 1242 + 31 * sin(t)
    cy = 581 - 14 * sin(t)
    light = Image.new("RGB", (W, H))
    g = ImageDraw.Draw(light)
    for r, c in [(175, (1, 28, 57)), (121, (4, 59, 131)), (61, (31, 128, 192))]:
        g.ellipse((cx - r, cy - 66 - r * 0.34, cx + r, cy + r * 0.26), fill=c)
    g.polygon(
        [(cx - 80, cy - 87), (cx + 80, cy - 87), (cx + 136, H), (cx - 136, H)],
        fill=(4, 86, 161),
    )
    im = ImageChops.add(im, light.filter(ImageFilter.GaussianBlur(29)))
    d = ImageDraw.Draw(im, "RGBA")
    for j in range(4):
        k = (j / 4 + p * 2) % 1
        r = 71 + 96 * k
        yy = cy - 54 + 124 * k
        d.ellipse(
            (cx - r, yy - r * 0.145, cx + r, yy + r * 0.145),
            outline=(96, 254, 255, int(197 * (1 - k) ** 0.71)),
            width=3,
        )
    for j in range(31):
        k = (p * 2 + j * 0.37) % 1
        x = cx + (98 + 49 * k) * cos(j * 2.41 + t)
        y = cy - 68 + 145 * k
        d.ellipse(
            (x - 2, y - 2, x + 2, y + 2), fill=(178, 255, 252, int(254 * sin(pi * k)))
        )
    f = studio.render(t)
    im.paste(f, (888, -19), f)
    return bloom(im, 5).resize((1440, 612), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    studio = Studio(0, SIZE)
    bg = background()
    a = frame(0, studio, bg)
    a.save(OUT / "orbit-still.webp", quality=94, method=6)
    if "--still" not in sys.argv:
        a.save(
            OUT / "orbit.webp",
            quality=78,
            method=4,
            save_all=True,
            append_images=(frame(i, studio, bg) for i in range(1, N)),
            duration=[42, 42, 41] * (N // 3),
            loop=0,
            kmin=56,
            kmax=91,
        )
    studio.close()
