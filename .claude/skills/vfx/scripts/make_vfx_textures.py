"""Draws every particle picture of the VFX bank, with smooth clean edges and flat cartoon shading.

    python .claude/skills/vfx/scripts/make_vfx_textures.py --out FOLDER [--only Ring,Bubble] [--sheet]

White and light grey on see-through, so ParticleEmitter.Color can tint them. --sheet also makes _sheet.png, to look at.
A picture is one frame, or 2x2 with four looks of one thing. To add one, write a function with @picture. It gets x, y (-1 to 1, y is up),
the distance r and angle t from the middle, and the frame i. It returns brightness and alpha. It's drawn three times as big and
made smaller, which makes the edges smooth. Things that are thick or fly close to the camera should be a mesh, not a picture.
"""
import argparse, os
import numpy as np
from PIL import Image, ImageDraw

PICTURES = {}
TILES = set()


def picture(name, grid=1, cell=256, tile=""):
    """tile is for pictures that repeat: x to the sides, y up and down."""
    def add(f):
        PICTURES[name] = (f, grid, cell)
        for way in tile: TILES.add((name, way))
        return f
    return add


def fade(v, start, end): k = np.clip((v - start) / (end - start), 0, 1); return k * k * (3 - 2 * k)      # 0 at start, 1 at end


# ---- water
@picture("Ring", cell=512)
def ring(x, y, r, t, i):                            # a wave: a hard bright front that fades inward
    a = np.where(r < .93, fade(r, .5, .93) ** 1.5 * .55, 0); a[(r > .85) & (r < .93)] = 1; return np.ones_like(r), a


@picture("Bubble", 2)
def bubble(x, y, r, t, i):
    s = [.88, .74, .6, .88][i]; q = r / s; a = np.where(q < 1, .1 + .3 * fade(q, .45, .95), 0); a[(q < 1) & (q > .9)] = .95
    if i == 3: return np.ones_like(r), np.where((q < 1) & (q > .87) & (np.sin(t * 5 + .8) > .1), .95, 0)      # popping
    a[(abs(q - .68) < .075) & (abs(t - 2.3) < .5)] = 1; a[np.hypot(x / s + .16, y / s - .72) < .07] = 1; a[(abs(q - .7) < .035) & (abs(t + .8) < .35)] = .7
    return np.ones_like(r), a


@picture("Mist", 2)
def mist(x, y, r, t, i):                            # a cartoon cloud, lit from above
    rng = np.random.default_rng(40 + i); a = np.zeros_like(r); top = np.zeros_like(r)
    for k in range(8):
        g = k * 2.4 + i; d = .46 * (k > 0); cx, cy, s = np.cos(g) * d, np.sin(g) * d * .8, rng.uniform(.3, .42); a[np.hypot(x - cx, y - cy) < s] = 1; top = np.maximum(top, np.hypot(x - cx + .05, y - cy - .09) < s * .8)
    return np.where(top > 0, 1, .84), a


@picture("Swirl", cell=512)
def swirl(x, y, r, t, i):
    p = np.mod(t * 3 + np.log(r + .06) * 5.2, 2 * np.pi); w = 2.3 * np.sin(np.pi * np.clip((r - .06) / .88, 0, 1)) ** .6; return np.ones_like(r), np.where((p < w) & (r < .94), np.where(p < w * .55, 1, .5), 0)


# ---- hits
@picture("Impact", 2)
def impact(x, y, r, t, i):                          # a comic hit: long and short spikes in turn, with curved sides
    n = [8, 10, 12, 8][i]; rng = np.random.default_rng(20 + i); m = np.zeros_like(r, bool); core = m.copy()
    for k in range(n):
        d = np.angle(np.exp(1j * (t - 2 * np.pi * (k + rng.uniform(-.1, .1)) / n))); long = .96 if k % 2 == 0 else rng.uniform(.55, .7); side = np.where(abs(d) < 1.5, abs(np.sin(d)) * r, 9); along = np.clip(np.cos(d) * r / long, 0, 1)
        m |= side < 1.9 / n * (1 - along) ** 1.35; core |= side < 1.3 / n * (1 - np.clip(along * 1.35, 0, 1)) ** 1.35
    return np.where(core, 1, .82), m.astype(float)


@picture("Streak")
def streak(x, y, r, t, i):                          # a speed line, thick in front (up) with a round head
    k = np.clip((y + .95) / 1.6, 0, 1); w = np.where(y < .65, .2 * k ** 1.3, np.sqrt(np.clip(.04 - (y - .65) ** 2, 0, 1))); return np.ones_like(r), np.where(abs(x) < w, fade(k, 0, .7), 0)


@picture("Bolt", 2)
def bolt(x, y, r, t, i):
    rng = np.random.default_rng([3, 8, 13, 21][i]); h = np.linspace(.92, -.92, 7); px = np.concatenate([[0], rng.uniform(.14, .38, 5) * np.where(np.arange(5) % 2, 1, -1), [0]]); d = np.full_like(r, 9)
    for a in range(6):
        ax, ay, bx, by = px[a], h[a], px[a + 1], h[a + 1]; k = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1); d = np.minimum(d, np.hypot(x - ax - k * (bx - ax), y - ay - k * (by - ay)) / (.35 + .65 * (1 - abs(y))))
    return np.ones_like(r), np.where(d < .075, 1, .5 * (1 - fade(d, .06, .24)))


# ---- shine
def star(x, y, size, thin): return (abs(x) / size) ** thin + (abs(y) / size) ** thin


@picture("Sparkle", 2)
def sparkle(x, y, r, t, i):                         # four moments of a twinkle
    s = [.95, .72, .46, .84][i]; return np.where(star(x, y, s * .7, .62) < 1, 1, .86), (star(x, y, s, .56) < 1).astype(float)


@picture("Flare", cell=512)
def flare(x, y, r, t, i): return np.ones_like(r), np.where((star(x, y, .96, .42) < 1) | (star((x + y) * .707, (x - y) * .707, .55, .45) < 1), 1, .55 * (1 - fade(r, .05, .6)))


@picture("Glow", cell=128)
def glow(x, y, r, t, i): return np.ones_like(r), np.clip(1 - r / .95, 0, 1) ** 1.9


@picture("Rays", cell=512)
def rays(x, y, r, t, i): w = np.cos(t * 9) + .5 * np.cos(t * 4 + 1); return np.ones_like(r), fade(w, .1, .5) * np.clip(1 - r / (.94 - .1 * np.cos(t * 4 + 2) ** 2), 0, 1) ** .8 * .9


@picture("Ember", 2)
def ember(x, y, r, t, i): s = [.42, .32, .5, .26][i]; return np.where(r < s * .65, 1, .85), np.where(r < s, 1, .4 * (1 - fade(r, s, s + .4)))


# ---- magic and nature
@picture("Snowflake", 2)
def snowflake(x, y, r, t, i):                       # three flakes with six arms, and one round one
    if i == 3: return np.ones_like(r), 1 - fade(r, .42, .6)
    d = np.angle(np.exp(1j * t * 6)) / 6; u, v = np.cos(d) * r, abs(np.sin(d) * r); long = [.92, .8, .88][i]; m = (v < .075) & (u < long)
    for at, size in [((.5, .3),), ((.42, .3), (.66, .16)), ((.36, .2), (.6, .24))][i]:
        a, b = u - at, v; k = np.clip((a + b) / 1.414, 0, size); m |= np.hypot(a - k * .707, b - k * .707) < .06
    return np.ones_like(r), (m | (r < .17)).astype(float)


@picture("Wisp", 2)
def wisp(x, y, r, t, i):                            # a ghostly flame
    bend = .22 * np.sin(y * 3.2 + i * np.pi / 2) * (y + .8) / 1.6; w = np.where(y < -.4, np.sqrt(np.clip(.27 - (y + .4) ** 2, 0, 1)), .52 * np.clip((.94 - y) / 1.34, 0, 1) ** 1.2); d = abs(x - bend)
    return np.where(d < w * .5, 1, .85), np.where(d < w * .5, 1, np.where(d < w, .6, 0))


@picture("Shard", 2)
def shard(x, y, r, t, i):
    a, b = [(.3, .92), (.42, .72), (.24, .78), (.46, .56)][i]; c = b * .45; w = np.where(abs(y) < c, a, a * (b - abs(y)) / (b - c)); return np.where(x < -w * .3, 1, np.where(x < w * .45, .88, .72)), ((abs(x) < w) & (abs(y) < b)).astype(float)


@picture("Leaf", 2)
def leaf(x, y, r, t, i):
    g = [.5, 1.1, .2, .8][i]; u, v = x * np.cos(g) + y * np.sin(g), -x * np.sin(g) + y * np.cos(g); v = v - .12 * (1 - u * u); w = .36 * np.clip(1 - (u / .88) ** 2, 0, 1); return np.where(abs(v) < .035 * (1 - u), .68, np.where(v > 0, 1, .84)), (abs(v) < w).astype(float)


# ---- moving surfaces. They repeat without a seam, so a Beam or a Texture can slide them
def lap(d): return np.mod(d + 1, 2) - 1             # the shortest way around


@picture("SeaLight", cell=512, tile="xy")
def sealight(x, y, r, t, i):                        # a net of light on water. Repeats both ways
    rng = np.random.default_rng(12); x, y = x + .05 * np.sin(np.pi * 2 * y) + .02 * np.sin(np.pi * 5 * y), y + .05 * np.sin(np.pi * 2 * x + 1); near = np.full_like(r, 9); next_ = near.copy()
    for gx in range(5):
        for gy in range(5):
            d = np.hypot(lap(x - (gx * .4 - .8 + rng.uniform(-.15, .15))), lap(y - (gy * .4 - .8 + rng.uniform(-.15, .15)))); next_ = np.where(d < near, near, np.minimum(next_, d)); near = np.minimum(near, d)
    edge = next_ - near; return np.ones_like(r), np.maximum(1 - fade(edge, .012, .05), .3 * (1 - fade(edge, .02, .2)))


@picture("Falling", cell=512, tile="y")
def falling(x, y, r, t, i):                         # water that falls. Repeats up and down
    rng = np.random.default_rng(7); a = np.full_like(r, .3)
    for k in range(34):
        cx, cy, w, long = rng.uniform(-.85, .85), rng.uniform(-1, 1), rng.uniform(.02, .07), rng.uniform(.3, .85); d = lap(y - cy) / long; a = np.maximum(a, np.where(abs(d) < 1, (abs(x - cx - .015 * np.sin(np.pi * 2 * y)) < w * np.sqrt(np.clip(1 - d * d, 0, 1))) * (.95 if k % 3 else .65), 0))
    return np.ones_like(r), a * (1 - fade(abs(x), .82, .98))


@picture("Aurora", cell=512, tile="y")
def aurora(x, y, r, t, i):                          # northern lights: thin rays above a wavy edge. On its side, because the top of a picture points along a Beam
    x, y = y, x; p = np.pi * x; low = -.62 + .13 * np.sin(p * 2 + .4) + .06 * np.sin(p * 3); tall = .62 + .2 * np.sin(p + 1) + .16 * np.sin(p * 5); beam = .5 + .2 * np.sin(p * 9 + 1) + .17 * np.sin(p * 16 + 2 * np.sin(p * 2)) + .13 * np.sin(p * 27)
    up = y - low; return np.ones_like(r), np.clip(np.where(up < 0, 1 - fade(-up, 0, .26), np.exp(-up / tall * 1.5)) * (beam + .2 * np.exp(-abs(up) * 5)), 0, 1) * .9 * (1 - fade(y, .7, .98)) * fade(y, -.98, -.85)


@picture("Studs", 2, 128, "xy")
def studs(x, y, r, t, i):                           # four square studs, lit from the top left. Lies over the color of a model
    q = np.maximum(abs(x), abs(y)); up = np.where(abs(x) > abs(y), x < 0, y > 0); rim, band = (q < .72) & (q > .64), (q <= .64) & (q > .53)      # the rim shows it on light colors too
    return np.where(rim | (band & ~up), 0, 1), np.select([rim, band & up, band, q <= .53], [.13, .32, .2, .1], 0)


# ---- water in color. It has the square studs and the patches of blue, white and grey of the map's water (stud_water in the build-map skill)
SHADES = ["#0F74CC", "#1795E0", "#26B8EE", "#4EDBF6", "#A6CBE6", "#F1FBFD"]                    # dark to light, then grey and white
def stud_picture(shade, px=48, clear=.88):
    """shade: for every stud, a number in SHADES. The first row is the top."""
    rgb = np.array([[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)] for h in SHADES])[shade]; h, w = shade.shape; img = rgb.repeat(px, 0).repeat(px, 1); y, x = np.mgrid[0:h * px, 0:w * px]
    X, Y = ((x % px + .5) / px * 2 - 1), ((y % px + .5) / px * 2 - 1); d = np.maximum(abs(X), abs(Y)); k = np.where(d < .57, .06, 0.); edge = (d >= .45) & (d < .57); k[edge] = np.where(X + Y < 0, .26, -.16)[edge]; k = k[..., None]
    img = np.where(k > 0, img + (1 - img) * k, img * (1 + k)); a = np.where(shade > 3, .98, clear).repeat(px, 0).repeat(px, 1)[..., None]; return Image.fromarray((np.concatenate([img, a], 2) * 255).round().astype(np.uint8))

def stud_wave():
    """12 x 12 studs of water that stands up: dark at its foot and white at its top. Repeats to the sides."""
    rng = np.random.default_rng(11); j, i = np.mgrid[0:12, 0:12]; a = i / 12 * np.pi * 2; v = 3.3 * (1 - j / 11) + .55 * np.sin(a * 2 + j * .8) + .45 * np.sin(a * 3 - j * .5 + 1) + rng.uniform(-.5, .5, (12, 12)); s = np.clip(np.round(v), 0, 3).astype(int)
    foam = 2 + np.array([1, 2, 0, 1, 0, 2, 3, 1, 0, 0, 2, 1]); s[j < foam] = 5; s[(j == foam - 1) & (i % 3 == 0)] = 4; s[7, 2] = s[8, 9] = 5; s[9, 5] = 4; return stud_picture(s)

def stud_fall():
    """4 x 8 studs of water that falls, in long streaks. Repeats up and down."""
    rng = np.random.default_rng(4); s = np.zeros((8, 4), int)
    for c in range(4): s[:, c] = np.roll([5, 5, 3, 3, 2, 1, 2, 3], c * 3 + rng.integers(0, 2))
    s[6, 1] = 4; return stud_picture(s, 64, .92)

def stud_sky(n=32, px=32):
    """Cartoon clouds of square studs, white with four strengths, for a sky of any color. Repeats up and down and fades at the sides,
    because the top of a picture points along a Beam, so its sides are the top and bottom of the sky."""
    i, j = np.mgrid[0:n, 0:n]; a, v = i / n * np.pi * 2, j / (n - 1) * 2 - 1       # a goes around the sky, v from one edge to the other
    s = .55 * np.sin(a * 2 + 3 * v) + .45 * np.sin(v * 9 + 1.4 * np.sin(a) + .8 * np.sin(a * 3 + 1)) + .3 * np.sin(a * 5 - v * 6 + 2) + np.random.default_rng(6).uniform(-.18, .18, (n, n))
    level = np.select([s > .75, s > .3, s > -.15], [1, .62, .32], .1) * (1 - fade(abs(v), .55, 1)); big = level.repeat(px, 0).repeat(px, 1)
    y, x = np.mgrid[0:n * px, 0:n * px]; X, Y = (x % px + .5) / px * 2 - 1, (y % px + .5) / px * 2 - 1; d = np.maximum(abs(X), abs(Y)); edge = (d > .5) & (d < .64)
    alpha = big * np.select([edge & (X + Y < 0), edge, d <= .5], [1, .55, .85], .74); out = np.full((n * px, n * px, 4), 255, np.uint8); out[..., 3] = (alpha * 255).round(); return Image.fromarray(out)
COLORED = dict(StudWave=stud_wave, StudFall=stud_fall, StudSky=stud_sky)


def make(name):
    if name in COLORED: return COLORED[name]()
    draw, g, c = PICTURES[name]; n = c * 3; a = (np.arange(n) + .5) / n * 2 - 1; x, y = np.meshgrid(a, -a); r, t = np.hypot(x, y), np.arctan2(y, x); out = np.full((g * c, g * c, 4), 255, np.uint8)
    for i in range(g * g):
        v, a = (np.asarray(k, float).reshape(c, 3, c, 3) for k in draw(x, y, r, t, i)); alpha = a.mean((1, 3)); light = np.where(alpha > .002, (v * a).mean((1, 3)) / np.maximum(alpha, .002), 1)
        if (name, "y") not in TILES: alpha[[0, 1, -2, -1]] = 0      # so frames never bleed into each other
        if (name, "x") not in TILES: alpha[:, [0, 1, -2, -1]] = 0
        k, j = divmod(i, g); at = np.s_[k * c:(k + 1) * c, j * c:(j + 1) * c]; out[at][..., :3] = (np.clip(light, 0, 1) * 255).astype(np.uint8)[..., None]; out[at][..., 3] = (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(out)


if __name__ == "__main__":
    q = argparse.ArgumentParser(); q.add_argument("--out", required=True); q.add_argument("--only"); q.add_argument("--sheet", action="store_true"); o = q.parse_args(); os.makedirs(o.out, exist_ok=True)
    names = o.only.split(",") if o.only else list(PICTURES) + list(COLORED); s = 230; wide = 5; sheet = Image.new("RGB", (wide * s, (len(names) + wide - 1) // wide * (s + 18)), "#17646C"); d = ImageDraw.Draw(sheet)
    for i, n in enumerate(names):
        im = make(n); im.save(os.path.join(o.out, n + ".png"), optimize=True); t = im.resize((s - 10, s - 10), Image.LANCZOS); at = (i % wide * s + 5, i // wide * (s + 18) + 18); sheet.paste(t, at, t); d.text((at[0], at[1] - 14), n, fill="white")
    if o.sheet: sheet.save(os.path.join(o.out, "_sheet.png"))
    print(len(names), "pictures in", o.out)
