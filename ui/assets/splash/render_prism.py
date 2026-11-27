"""Bake the Lemma splash using NumPy and Pillow.

Reference notes
---------------
DNA helix (vt.tiktok.com/ZSskJUwyR/): use colored overlap to show depth during the turn.
Butterfly (vt.tiktok.com/ZSskJytan/): open from a narrow silhouette into a broad profile.
Flower (vt.tiktok.com/ZSskJMqdS/): let a few lit cells drift off in one direction.
ASCII study (youtu.be/CukOuGfjm6Y): show a traveling highlight through the glyph density.

Run with --angles study.jpg to compare three camera positions or --preview prism.webp
to export a looping motion study. The app plays the baked atlas once.
"""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

COLS, ROWS = 128, 42
CW, CH = 7, 11
WIDTH, HEIGHT = COLS * CW, ROWS * CH
FRAMES, ACROSS, PER_SHEET = 64, 4, 32
BACKGROUND = (9, 9, 15)
RAMP = " .,:;-~=+!*ox%&#@"
Y, X = np.mgrid[:ROWS, :COLS]
GRID = np.stack((X + 0.5, Y + 0.5), axis=-1)
# A triangular glass billet, extruded along z; the end caps are visible through one another.
SECTION = np.array([[-1.62, -1.10], [1.62, -1.10], [0, 1.65]])
# Two bevel rings catch narrow reflections around each polished end.
RINGS = [(-0.90, 0.91), (-0.76, 1), (0.76, 1), (0.90, 0.91)]
VERTICES = np.array([[x * scale, y * scale, z] for z, scale in RINGS for x, y in SECTION])
FACES = [(0, 1, 2), (9, 10, 11)]
for ring in range(len(RINGS) - 1):
    for i in range(3):
        a, b = ring * 3 + i, ring * 3 + (i + 1) % 3
        FACES.append((a, b, b + 3, a + 3))
SPECTRUM = np.array(
    [
        (255, 63, 87),
        (255, 139, 57),
        (255, 213, 97),
        (117, 229, 144),
        (70, 204, 230),
        (103, 134, 255),
        (166, 106, 255),
    ]
)
OUT = Path(__file__).resolve().parents[2] / "src/splash/prism.webp"


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def unit(v):
    return v / np.linalg.norm(v)


class Camera:
    def __init__(self, yaw, pitch, distance, roll):
        a, b = np.radians([yaw, pitch])
        self.eye = distance * np.array([np.sin(a) * np.cos(b), np.sin(b), np.cos(a) * np.cos(b)])
        self.forward = unit(-self.eye)
        self.right = unit(np.cross(self.forward, [0, 1, 0]))
        up = np.cross(self.right, self.forward)
        bank = np.radians(roll)
        self.right, self.up = (
            self.right * np.cos(bank) + up * np.sin(bank),
            up * np.cos(bank) - self.right * np.sin(bank),
        )

    def project(self, points):
        delta = np.asarray(points) - self.eye
        scale = 79 / (delta @ self.forward)
        return np.stack(
            (49 + scale * (delta @ self.right), 22 - scale * (CW / CH) * (delta @ self.up)), axis=-1
        )


def line_field(a, b):
    delta = b - a
    along = np.clip(((GRID - a) @ delta) / max(delta @ delta, 1e-8), 0, 1)
    return np.linalg.norm(GRID - (a + along[..., None] * delta), axis=-1), along


def glass(camera, t):
    vertices = camera.project(VERTICES)
    rgb = np.zeros((ROWS, COLS, 3))
    # Painter's order includes the back surfaces, which tint the glass through the front.
    faces = sorted(FACES, key=lambda f: -np.linalg.norm(VERTICES[list(f)].mean(0) - camera.eye))
    for face in faces:
        world = VERTICES[list(face)]
        center = world.mean(0)
        normal = unit(np.cross(world[1] - world[0], world[2] - world[0]))
        normal *= np.sign(normal @ center)
        facing = normal @ unit(camera.eye - center)
        poly = vertices[list(face)]
        sides = np.roll(poly, -1, axis=0) - poly
        crosses = [
            (GRID[..., 1] - p[1]) * s[0] - (GRID[..., 0] - p[0]) * s[1] for p, s in zip(poly, sides)
        ]
        inside = (np.min(crosses, axis=0) >= 0) | (np.max(crosses, axis=0) <= 0)
        edge = np.min([line_field(p, p + s)[0] for p, s in zip(poly, sides)], axis=0)
        # Broad moving studio reflection, narrow edge glint and a secondary warm bounce.
        strip = np.exp(-(((X * 0.70 + Y - 41 - 25 * t - facing * 13) / 5.8) ** 2))
        diffuse = max(0, normal @ unit(np.array([-0.55, 0.83, 0.52])))
        # The triangular cap keeps a smoked interior while the long facets catch the softbox.
        cap = abs(normal[2]) > 0.9
        tint = np.array([22, 48, 73]) if cap else np.array([38, 77, 100])
        tint = tint + diffuse * np.array([95, 103, 101])
        face_rgb = (
            tint + strip[..., None] * [100, 122, 134] + (1 - abs(facing)) * np.array([30, 22, 40])
        )
        rim = np.exp(-((edge / 0.65) ** 2))[..., None]
        rgb[inside] = (
            rgb * (0.34 if cap else 0.24)
            + face_rgb * (0.68 if cap else 0.95)
            + rim * [87, 112, 130]
        )[inside]
    return rgb


def scene(t, yaw_offset=0):
    # Rise over the incoming beam, bank past the exit facet, then ease back to the wide fan.
    orbit = smooth(t / 0.70)
    settle = smooth((t - 0.68) / 0.32)
    crest = np.sin(np.pi * orbit)
    camera = Camera(
        62 - 94 * orbit + 15 * settle + yaw_offset,
        11 + 15 * crest - 6 * orbit + 2 * settle,
        7.0 - 1.55 * orbit + 0.24 * settle,
        -7 * crest + 2.5 * np.sin(np.pi * settle),
    )
    rgb = glass(camera, t) * smooth((t - 0.055) / 0.33)
    entry = [-1.62 * (1.65 - 0.22) / 2.75, 0.22, 0]
    exit_point = [1.62 * (1.65 - 0.12) / 2.75, 0.12, 0]

    def light_path(start, end, color, reveal, width, flare=0):
        a, b = camera.project([start, end])
        distance, along = line_field(a, b)
        radius = width + flare * along
        coverage = np.exp(-1.45 * (distance / radius) ** 2)
        front = np.clip((reveal - along) * 22, 0, 1)
        tail = 1 - 0.92 * smooth((along - 0.80) / 0.20) if flare else 1
        # A second light pulse runs down the opened spectral bands.
        pulse = np.exp(-(((along - (t - 0.70) * 4.6) / 0.12) ** 2)) if flare else 0
        rgb[:] += (coverage * front * tail * (1 + 0.58 * pulse))[..., None] * color

    light_path([-6, 0.28, 0], entry, np.array([255, 232, 221]), smooth(t / 0.31), 0.83)
    light_path(entry, exit_point, np.array([235, 196, 180]), smooth((t - 0.27) / 0.17), 0.50)
    # The outgoing fan rotates with the glass. Its spectral bands stay joined near the exit.
    for i, color in enumerate(SPECTRUM):
        spread = 0.28 + 0.72 * smooth((t - 0.43) / 0.34)
        height = 0.12 + (0.11 - 0.11 * i) * 6 * spread
        light_path(
            exit_point,
            [7, height, -0.08 * i],
            color,
            smooth((t - 0.41 - i * 0.006) / 0.25),
            0.51,
            2.05,
        )
    spot = camera.project([exit_point])[0]
    r = np.linalg.norm(GRID - spot, axis=-1)
    rgb += (np.exp(-r / 1.1) * smooth((t - 0.36) / 0.14))[..., None] * [235, 205, 183]
    # A handful of anchored flecks separate from the spectral edge and drift out.
    rng = np.random.default_rng(73)
    for i in range(16):
        u, lift, z = rng.random(3)
        p = camera.project(
            [[1.4 + 4 * u + t * 0.48, 0.45 - 0.7 * u + lift * 0.85 + t * 0.19, z - 0.5]]
        )[0]
        x, y = p.astype(int)
        if 0 <= x < COLS and 0 <= y < ROWS:
            rgb[y, x] += SPECTRUM[i % 7] * 0.34 * smooth((t - 0.59 - u * 0.20) / 0.14)
    # Pull the terminal cursor back to the source before the incident beam crosses the glass.
    cursor = np.array([66.5, ROWS / 2 + 0.5])
    source = camera.project([[-6, 0.28, 0]])[0]
    head = cursor + (source - cursor) * smooth(t / 0.18)
    tail = cursor + (source - cursor) * smooth((t - 0.065) / 0.17)
    distance, _ = line_field(tail, head)
    rgb += (
        np.exp(-((distance / 0.48) ** 2))[..., None]
        * np.array([232, 222, 215])
        * (1 - smooth(t / 0.24))
    )
    return rgb * (smooth(X / 9) * smooth((COLS - 1 - X) / 4))[..., None]


def draw_frame(t, font, yaw_offset=0):
    rgb = np.clip(scene(t, yaw_offset), 0, 255)
    light = (0.72 * (rgb @ [0.213, 0.715, 0.072]) + 0.28 * rgb.max(axis=2)) / 255
    layer = Image.new("RGB", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(layer)
    for y, x in np.argwhere(light > 0.045):
        density = int(np.clip(light[y, x] ** 0.77 * (len(RAMP) - 1), 1, len(RAMP) - 1))
        draw.text(
            (int(x) * CW, int(y) * CH),
            "_" if t == 0 else RAMP[density],
            font=font,
            fill=tuple(rgb[y, x].astype(int)),
            anchor="lt",
        )
    # Bloom is made from the same glyphs, keeping the terminal texture in the sharp layer.
    emission = layer.point(lambda v: max(0, v - 78) * 1.4)
    halo = np.asarray(emission.filter(ImageFilter.GaussianBlur(5)), dtype=float)
    glow = np.asarray(emission.filter(ImageFilter.GaussianBlur(13)), dtype=float)
    return Image.fromarray(
        np.uint8(np.clip(np.asarray(layer) + halo * 1.3 + glow * 0.85 + BACKGROUND, 0, 255))
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", default="/System/Library/Fonts/Menlo.ttc")
    parser.add_argument("--preview", type=Path)
    parser.add_argument("--angles", type=Path, help="Write a three-angle lighting proof")
    args = parser.parse_args()
    font = ImageFont.truetype(args.font, 11)
    frames = [draw_frame(i / (FRAMES - 1), font) for i in range(FRAMES)]
    for start, path in [(0, OUT), (PER_SHEET, OUT.with_name("prism-spectrum.webp"))]:
        atlas = Image.new("RGB", (WIDTH * ACROSS, HEIGHT * (PER_SHEET // ACROSS)), BACKGROUND)
        for i, frame in enumerate(frames[start : start + PER_SHEET]):
            atlas.paste(frame, ((i % ACROSS) * WIDTH, (i // ACROSS) * HEIGHT))
        atlas.save(path, quality=83, method=6)
    if args.angles:
        proof = Image.new("RGB", (WIDTH, HEIGHT * 3))
        for i, angle in enumerate([-27, 0, 30]):
            proof.paste(draw_frame(0.84, font, angle), (0, i * HEIGHT))
        proof.save(args.angles)
    if args.preview:
        word = Image.new("RGB", (WIDTH, HEIGHT), BACKGROUND)
        ImageDraw.Draw(word).text(
            (WIDTH / 2, HEIGHT / 2), "Lemma_", font=font, fill="#fff1eb", anchor="mm"
        )
        fade = [
            Image.blend(frames[-1], Image.new("RGB", frames[-1].size, BACKGROUND), a)
            for a in [0.28, 0.62, 1]
        ]
        word.save(
            args.preview,
            save_all=True,
            append_images=frames + fade,
            duration=[340]
            + [round((i + 1) * 1000 / 30) - round(i * 1000 / 30) for i in range(FRAMES - 1)]
            + [80, 60, 60, 60],
            loop=0,
        )


if __name__ == "__main__":
    main()
