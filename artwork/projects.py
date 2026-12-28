"""Build animated covers, with still frames for reduced motion."""

import math, random, sys


import numpy as np
from PIL import Image, ImageDraw
from scene import Studio, OUT, bloom

W, H = 464, 290
N = 72
PALETTES = [
    ("proxie", (10, 12, 53), (0, 162, 220), (78, 254, 241)),
    ("storage", (15, 11, 63), (116, 68, 244), (186, 159, 255)),
    ("sdlc", (28, 8, 58), (205, 43, 129), (254, 146, 203)),
    ("hdi", (4, 24, 66), (4, 151, 122), (138, 250, 202)),
]


def background(k):
    slug, ink, base, accent = PALETTES[k]
    y, x = np.mgrid[0:H, 0:W]
    a = np.exp(-(((x - W * 0.49) / 175) ** 2) - ((y - H * 0.67) / 142) ** 2)
    b = np.exp(-(((x - W * 0.88) / 76) ** 2) - ((y - H * 1.06) / 94) ** 2)
    rgb = (
        np.array(ink)
        + a[:, :, None] * np.array(base) * 0.83
        + b[:, :, None] * np.array(accent) * 0.31
    )
    im = Image.fromarray(np.clip(rgb, 0, 255).astype("uint8"))
    d = ImageDraw.Draw(im, "RGBA")
    rng = random.Random(13 + k)
    for j in range(110):
        px = rng.randint(0, W)
        py = rng.randint(0, H)
        w = rng.choice([0.4, 0.7, 1.1])
        d.ellipse(
            (px - w, py - w, px + w, py + w), fill=(*accent, rng.randint(44, 190))
        )
    for j in range(3):
        pts = [point(a, k, j) for a in np.linspace(0, math.tau, 224)]
        d.line(pts, fill=(*accent, [89, 45, 28][j]), width=1)
    return im


def point(angle, k, j=0):
    tilt = 0.31 if k % 2 else -0.31
    x = (207 + j * 35) * math.cos(angle)
    y = (61 + j * 19) * math.sin(angle)
    return (
        232 + x * math.cos(tilt) - y * math.sin(tilt),
        145 + x * math.sin(tilt) + y * math.cos(tilt),
    )


def frame(i, k, studio, sky):
    t = i * math.tau / N
    im = sky.copy()
    d = ImageDraw.Draw(im, "RGBA")
    glint = PALETTES[k][3]
    for j in range(3):
        x, y = point(t + j * 2.094, k)
        for r, op in [(13, 28), (7, 83), (3, 255)]:
            d.ellipse((x - r, y - r, x + r, y + r), fill=(*glint, op))
    for j, (x, y) in enumerate([(78, 67), (368, 200), (395, 94), (55, 192)]):
        r = 6 + 4 * math.sin(j * 3 + 2 * t)
        d.polygon(
            [
                (x - r * 0.8, y),
                (x - 2, y - 2),
                (x, y - r),
                (x + 2, y - 2),
                (x + r * 0.8, y),
                (x + 2, y + 2),
                (x, y + r),
                (x - 2, y + 2),
            ],
            fill=(*glint, 218),
        )
    if k == 0:
        for j in range(-15, 16):
            r = (7 + 33 * math.cos(j * 0.61 - 3 * t) ** 2) * math.sin(
                (j + 15) * math.pi / 30
            ) ** 0.5
            x = W / 2 + 13 * j
            d.rounded_rectangle((x - 2, 145 - r, x + 2, 145 + r), 2, fill=(*glint, 181))
    item = studio.render(t)
    im.paste(item, ((W - H) // 2, 0), item)
    return bloom(im, 4).resize((400, 250), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    for k, (slug, *_) in enumerate(PALETTES):
        studio = Studio(k + 1, H)
        sky = background(k)
        a = frame(0, k, studio, sky)
        a.save(OUT / (slug + "-still.webp"), quality=94, method=6)
        if "--still" not in sys.argv:
            a.save(
                OUT / (slug + ".webp"),
                quality=78,
                method=4,
                save_all=True,
                append_images=(frame(i, k, studio, sky) for i in range(1, N)),
                loop=0,
                duration=50,
                kmin=37,
                kmax=60,
            )
        studio.close()
        print("Rendered", slug, flush=True)
