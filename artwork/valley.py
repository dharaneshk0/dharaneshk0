"""Procedural alpine sky, voice visualizer and typography. Renders at a 2x display scale."""

from pathlib import Path
from PIL import Image, ImageFont, ImageDraw, ImageFilter, ImageChops
from math import tau, sin, cos, pi, exp
from scene import snap
import random, sys, numpy as np

here = Path(__file__).resolve().parent
out = here.parent / "assets"
W, H = 1600, 600
n = 96


def font(name, sz, w=0):
    f = ImageFont.truetype(str(here / "fonts" / (name + ".ttf")), sz)
    if w:
        f.set_variation_by_axes([w])
    return f


def text(d, xy, s, f, c, spacing=0):
    x, y = xy
    for i, t in enumerate(s):
        dx = f.getlength(s[: i + 1]) - f.getlength(t)
        d.text((round(x + dx + spacing * i), y), t, font=f, anchor="ls", fill=c)
    return x + f.getlength(s) + spacing * (len(s) - 1)


def grad(x, xp, col):
    return np.stack([np.interp(x, xp, c) for c in zip(*col)], axis=-1)


def base():
    R = random.Random(11)
    y, x = np.mgrid[0:H, 0:W]
    night = grad(y / H, [0, 0.57, 1], [(11, 19, 40), (22, 35, 65), (47, 51, 89)])
    dusk = grad(
        y / H,
        [0, 0.32, 0.55, 0.69, 0.79, 1],
        [
            (18, 33, 74),
            (62, 79, 150),
            (153, 122, 180),
            (246, 151, 142),
            (255, 201, 139),
            (255, 157, 120),
        ],
    )
    factor = np.minimum(1.0, np.exp(-(((x - 1370) / 558) ** 2)))[:, :, None]
    sky = (1 - factor) * night + factor * dusk
    sky += np.exp(-(((x - 1075) / 300) ** 2) - ((y - 226) / 219) ** 2)[:, :, None] * [
        0,
        23,
        35,
    ]
    # A faint diagonal band of high, streaky evening cloud.
    flow = (
        np.sin(0.05 * y + 0.0033 * x)
        + np.sin(0.107 * y + 0.008 * x)
        + np.sin(0.23 * y + 0.013 * x)
        + np.sin(0.017 * y + 0.005 * x)
    ) / 4
    sky += (
        np.maximum(0, flow)[:, :, None]
        * factor
        * np.exp(-(((y - 345) / 100) ** 2))[:, :, None]
        * [52, 29, 21]
    )
    sky += np.random.default_rng(2).normal(0, 1.19, (H, W, 1))
    im = Image.fromarray(np.uint8(np.clip(sky, 0, 255)))
    d = ImageDraw.Draw(im, "RGBA")
    for _ in range(490):
        px = R.randrange(0, W)
        py = R.randrange(0, 467)
        if 60 < px < 960 and 90 < py < 457:
            continue
        r = R.choices([0.25, 0.6, 1.15, 1.55], [0.47, 0.33, 0.17, 0.03])[0]
        d.ellipse(
            (px - r, py - r, px + r, py + r),
            fill=(221, 240, 255, int(R.uniform(45, 185) * max(0.12, 1 - py / 555))),
        )

    # Terrain is sampled at three frequencies, then populated with trees along the ridges.
    def mountain(points, amp, c0, c1, tree=0):
        ridge = np.interp(np.arange(W), [p[0] for p in points], [p[1] for p in points])
        for count, gain in [(42, 0.84), (136, 0.28), (358, 0.119), (W, 0.055)]:
            ridge += (
                amp
                * gain
                * np.interp(
                    np.arange(W),
                    np.linspace(0, W - 1, count),
                    [R.uniform(-1, 1) for _ in range(count)],
                )
            )
        for i, top in enumerate(ridge):
            a = exp(-(((i - 1280) / 388) ** 2))
            c = tuple(int(v + a * (u - v)) for v, u in zip(c0, c1))
            j = int(top)
            d.line((i, j, i, H), c)
            if tree and R.random() < 0.31:
                h = R.random() * tree + 2
                d.polygon([(i - h * 0.18, j + 6), (i, j - h), (i + h * 0.18, j + 6)], c)

    mountain(
        [
            (0, 350),
            (324, 475),
            (568, 494),
            (790, 476),
            (891, 432),
            (980, 393),
            (1005, 407),
            (1060, 356),
            (1132, 402),
            (1292, 443),
            (1413, 382),
            (1464, 405),
            (1542, 327),
            (1600, 355),
        ],
        17,
        (32, 42, 72),
        (158, 108, 158),
    )
    mountain(
        [
            (0, 430),
            (267, 516),
            (732, 510),
            (891, 470),
            (978, 427),
            (1010, 455),
            (1059, 421),
            (1224, 488),
            (1381, 431),
            (1472, 410),
            (1600, 379),
        ],
        18,
        (26, 36, 64),
        (100, 87, 147),
        5,
    )
    mountain(
        [
            (0, 439),
            (182, 490),
            (579, 563),
            (757, 512),
            (865, 487),
            (966, 454),
            (1163, 499),
            (1241, 521),
            (1337, 494),
            (1462, 488),
            (1600, 403),
        ],
        14,
        (19, 32, 57),
        (58, 66, 118),
        10,
    )
    # A handful of tiny distant windows.
    for x0, y0 in [(970, 485), (1418, 506), (1507, 470), (1108, 522), (784, 532)]:
        for _ in range(23):
            xc = R.gauss(x0, 24)
            yc = R.gauss(y0, 6)
            d.rectangle(
                (xc, yc, xc + R.random() * 3, yc + 1),
                fill=(255, 196, 130, R.randint(80, 225)),
            )
    mountain(
        [
            (0, 422),
            (152, 500),
            (359, 543),
            (594, 566),
            (721, 552),
            (886, 529),
            (982, 516),
            (1189, 566),
            (1363, 554),
            (1452, 539),
            (1600, 468),
        ],
        12,
        (12, 22, 41),
        (28, 40, 79),
        17,
    )
    mountain(
        [
            (0, 490),
            (300, 574),
            (640, 611),
            (899, 568),
            (1027, 559),
            (1242, 626),
            (1459, 573),
            (1600, 508),
        ],
        11,
        (7, 15, 30),
        (12, 22, 50),
        35,
    )

    def pine(x0, y0, h, c):
        d.line((x0, y0, x0, y0 - h), c, width=max(1, int(h * 0.023)))
        for j in range(1, 32):
            yy = y0 - h * (1 - j / 36)
            width = h * (0.011 + 0.16 * j / 32)
            for side in [-1, 1]:
                dx = side * width * R.uniform(0.52, 1.08)
                d.polygon(
                    [
                        (x0, yy - 0.091 * h),
                        (x0 + dx * 0.61, yy),
                        (x0 + dx, yy + h * 0.039),
                        (x0 + dx * 0.55, yy + h * 0.023),
                        (x0 + dx * 0.85, yy + h * 0.056),
                        (x0, yy + h * 0.01),
                    ],
                    c,
                )

    for x0, y0, h in [
        (12, 535, 186),
        (48, 513, 87),
        (72, 531, 108),
        (121, 558, 74),
        (143, 544, 80),
        (182, 579, 88),
        (319, 598, 53),
        (845, 615, 65),
        (886, 612, 76),
        (995, 625, 109),
        (1021, 624, 90),
        (1391, 620, 46),
        (1479, 603, 109),
        (1512, 593, 82),
        (1542, 570, 144),
        (1583, 562, 195),
        (1601, 557, 131),
    ]:
        pine(x0, y0, h, (7, 16, 34))
    # Set the name as real glyphs in the artwork, with the same content in the README alt text.
    text(d, (249, 163), "AI & MACHINE LEARNING", font("mono", 32), "#87eee8", 3.5)
    f = font("grotesk", 116, 700)
    text(d, (84, 292), "Dharanesh", f, "#f9f8f3", -5)
    xend = text(d, (84, 413), "Kumar Gummalla", f, "#f9f8f3", -5)
    d.ellipse((xend + 10, 394, xend + 30, 414), fill="#ff9467")
    return im


def star(d, x, y, r, c):
    d.polygon(
        [
            (x, y - r),
            (x + r * 0.19, y - r * 0.2),
            (x + r * 0.76, y),
            (x + r * 0.19, y + r * 0.19),
            (x, y + r),
            (x - r * 0.19, y + r * 0.19),
            (x - r * 0.76, y),
            (x - r * 0.19, y - r * 0.2),
        ],
        c,
    )


def frame(still, i):
    t = i / n * tau
    im = still.copy()
    d = ImageDraw.Draw(im, "RGBA")
    for j, (x, y, r) in enumerate(
        [
            (66, 64, 5),
            (776, 273, 10),
            (882, 102, 5),
            (991, 202, 12),
            (1507, 132, 14),
            (1430, 63, 6),
            (1030, 344, 6),
            (1550, 237, 5),
            (794, 417, 0),
            (522, 74, 5),
            (653, 480, 6),
            (65, 328, 0),
            (1149, 85, 7),
        ]
    ):
        a = (sin(t * 2 + 2.59 * j) + 1) * 0.5
        star(d, x, y, r * (0.62 + 0.6 * a), (226, 253, 255, int(113 + 122 * a)))
    for start, x, y, length in [(0, 1214, 25, 332), (0.55, 1616, 105, 238)]:
        f = (t / tau - start + 0.14) % 1
        if f < 0.42:
            k = f / 0.42
            x -= length * k
            y += length * k * 0.41
            for j in range(106):
                d.line(
                    (x + j, y - j * 0.41, x + j + 1, y - (j + 1) * 0.41),
                    fill=(185, 234, 255, int(225 * sin(pi * k) * (1 - j / 106) ** 2)),
                    width=2,
                )
            star(d, x, y, 3, (244, 249, 255, int(245 * sin(pi * k))))
    for j in range(19):
        amp = (
            2
            + (0.56 + 0.44 * sin(4 * t + 0.74 * j) ** 2)
            * (0.6 + 0.4 * cos(1.4 * j - 3 * t))
            * 25
            * sin(pi * j / 18) ** 0.87
        )
        x = 95 + j * 7
        d.rounded_rectangle((x, 151 - amp, x + 4, 151 + amp), 2, fill="#87eee8")
    # Elliptic light projected under Proxie.
    cx = 1239 + sin(t) * 7
    cy = 551
    gl = Image.new("RGB", im.size)
    gd = ImageDraw.Draw(gl)
    for r, c in [(119, (6, 42, 56)), (86, (11, 92, 111)), (48, (28, 153, 176))]:
        gd.ellipse((cx - r, cy - r * 0.19, cx + r, cy + r * 0.19), fill=c)
    gl = gl.filter(ImageFilter.GaussianBlur(18))
    im = ImageChops.add(im, gl)
    d = ImageDraw.Draw(im, "RGBA")
    for j in range(3):
        k = (j / 3 + i / n * 2) % 1
        r = 24 + k * 120
        d.ellipse(
            (cx - r, cy - r * 0.145, cx + r, cy + r * 0.145),
            outline=(124, 250, 251, int(150 * (1 - k))),
            width=2,
        )
    for j in range(20):
        a = j * 2.31
        k = (i / n * 2 + j * 0.307) % 1
        x = cx + sin(a) * (40 - k * 27)
        y = cy - 84 * k
        d.ellipse(
            (x - 1, y - 1, x + 2, y + 2), fill=(172, 255, 255, int(200 * sin(pi * k)))
        )
    bot = snap(t)
    im.paste(bot, (951, -27), bot)
    return im


if __name__ == "__main__":
    out.mkdir(exist_ok=True)
    bg = base()
    a = frame(bg, 0)
    a.save(out / "valley-still.webp", "WEBP", quality=94, method=6)
    if "--still" not in sys.argv:
        a.save(
            out / "valley.webp",
            "WEBP",
            quality=84,
            method=4,
            save_all=True,
            append_images=(frame(bg, k) for k in range(1, n)),
            duration=[42, 42, 41] * (n // 3),
            loop=0,
            minimize_size=False,
            kmin=32,
            kmax=48,
        )
