"""Draws every particle picture of the VFX bank, as chunky square pixels.

    python .claude/skills/vfx/scripts/make_vfx_textures.py --out FOLDER [--only Foam,Drop] [--sheet]

White and light grey on see-through, so ParticleEmitter.Color can tint them. --sheet also makes _sheet.png, to look at.
A picture is a grid of frames: 1x1, 2x2 (four looks of one thing) or 4x4 (an animation of 16 frames).
To add one, write a function with @picture. It gets the frame (0, 1, 2...) and returns brightness and alpha.
"""
import argparse, os
import numpy as np
from PIL import Image, ImageDraw

ART = 32            # pixels of one frame before it's made bigger. This is what makes it look like blocks
PICTURES = {}


def picture(name, grid=1, art=ART, cell=None, smooth=False, margin=True):
    """cell: size of a frame in the file. margin: keep the edge empty, so frames never bleed into each other."""
    def add(f):
        PICTURES[name] = dict(draw=f, grid=grid, art=art, cell=cell or {1: 256, 2: 128, 4: 128}[grid], smooth=smooth, margin=margin)
        return f
    return add


def space(n):
    a = (np.arange(n) + .5) / n * 2 - 1
    x, y = np.meshgrid(a, -a)                       # -1 to 1, y is up
    return x, y, np.hypot(x, y), np.arctan2(y, x)


def shade(mask, light=1., mid=.88, dark=.7, edge=1):
    """A lit top left edge and a darker bottom right edge, like the studs of the models."""
    m = mask.astype(bool); p = np.pad(m, edge)
    def moved(dx, dy): return np.roll(p, (dy, dx), (0, 1))[edge:-edge, edge:-edge]
    v = np.full(m.shape, mid); v[m & ~(moved(edge, 0) & moved(0, edge))] = light; v[m & ~(moved(-edge, 0) & moved(0, -edge))] = dark
    return v, m.astype(float)


def boxes(n, list_):
    x, y, _, _ = space(n); m = np.zeros((n, n), bool)
    for cx, cy, w, h in list_: m |= (abs(x - cx) < w) & (abs(y - cy) < h)
    return m


# ---- water
@picture("Foam", 2)
def foam(i):
    return shade(boxes(ART, [
        [(0, 0, .5, .5), (-.4, .35, .3, .3), (.45, -.3, .32, .32), (.4, .5, .2, .2)],
        [(-.1, -.1, .55, .4), (.3, .3, .35, .35), (-.5, .3, .25, .25)],
        [(0, 0, .4, .6), (.4, -.2, .3, .3), (-.45, -.4, .25, .25), (-.3, .4, .3, .2)],
        [(0, 0, .55, .55), (.55, .55, .14, .14), (-.65, -.5, .16, .16)]][i]), edge=2)


@picture("Drop")
def drop(_):                                        # the thin end is up. Turn it half around with Along, so the tip is behind
    x, y, _, _ = space(ART); w = np.where(y < -.15, np.sqrt(np.clip(.36 - (y + .3) ** 2, 0, 1)), .58 * np.clip((.92 - y) / 1.07, 0, 1) ** .9)
    v, a = shade(abs(x) < w, edge=2); v[(abs(x + .22) < .1) & (abs(y + .2) < .2)] = 1; return v, a


@picture("Bubble", 2)
def bubble(i):
    s = [.8, .66, .5, .8][i]; x, y, r, t = space(ART); q = (abs(x) ** 3.2 + abs(y) ** 3.2) ** (1 / 3.2)
    a = np.where(q < s, .22, 0); a[(q < s) & (q > s - .17)] = .95
    if i == 3: a = np.where((q < s) & (q > s - .17) & (np.sin(t * 4 + .8) > -.1), .95, 0)      # popping
    else: a[(abs(x + s * .38) < .13) & (abs(y - s * .38) < .13)] = 1
    return np.ones_like(a), a


@picture("Mist", 2)
def mist(i):
    rng = np.random.default_rng(40 + i); x, y, _, _ = space(ART); a = np.zeros((ART, ART)); top = np.zeros_like(a, bool)
    for _ in range(7):
        cx, cy, s = rng.uniform(-.45, .45), rng.uniform(-.35, .3), rng.uniform(.25, .42); a[np.hypot(x - cx, y - cy) < s] = 1; top |= np.hypot(x - cx + .06, y - cy - .1) < s * .72
    v = np.where(top, 1, .82); return v, a


@picture("Splash", 4)
def splash(i):                                      # a burst that opens up and breaks into blocks
    t = i / 15; x, y, r, ang = space(ART); rng = np.random.default_rng(5)
    spikes = sum(np.cos(ang * k + p) * w for k, p, w in ((5, .4, .16), (8, 2, .1), (13, 1, .06)))
    out = .25 + .62 * (1 - (1 - t) ** 3); inner = max(0, (t - .15) / .85) ** .7 * .92
    body = (r < out * (1 + spikes)) & (r > inner * (1 + spikes * .6)); noise = rng.random((ART // 2, ART // 2)).repeat(2, 0).repeat(2, 1)
    v, a = shade(body & (noise > (t - .35) * 1.3)); return v, a


@picture("Ripple", 4)
def ripple(i):                                      # a ring that grows, gets thin and breaks up
    t = i / 15; n = 48; _, _, r, ang = space(n); out = .16 + .76 * (1 - (1 - t) ** 2); w = .2 * (1 - t) + .045
    gaps = np.sin(ang * 5 + 1) + .6 * np.sin(ang * 9 + 2); a = ((r < out) & (r > out - w) & (gaps > -1.7 + t * 2.1)).astype(float)
    a[(r < out - w * 2.2) & (r > out - w * 2.2 - w * .55) & (gaps < 1.1 - t * 1.6)] = .55
    return np.ones_like(a), a


# ---- hits
@picture("Ring", art=64)
def ring(_):
    _, _, r, _ = space(64); a = np.zeros((64, 64)); a[(r < .7) & (r > .5)] = .18; a[(r < .82) & (r >= .7)] = .5; a[(r < .94) & (r >= .82)] = 1; return np.ones_like(a), a


@picture("Impact", 2)
def impact(i):                                      # a comic hit: long and short spikes in turn
    rng = np.random.default_rng(20 + i); _, _, r, ang = space(ART); n = [8, 10, 12, 8][i]; a = np.zeros((ART, ART)); v = np.full((ART, ART), .8)
    for k in range(n):
        d = abs(np.angle(np.exp(1j * (ang - 2 * np.pi * (k + rng.uniform(-.12, .12)) / n)))); long = .95 if k % 2 == 0 else rng.uniform(.55, .7)
        side = np.where(d < 1.5, np.sin(np.minimum(d, 1.5)) * r, 9); along = np.cos(d) * r
        a[side < 2.4 / n * (1 - along / long)] = 1; v[side < 1.7 / n * (1 - along / (long * .75))] = 1
    a[r < .3] = v[r < .3] = 1; return v, a


@picture("Streak")
def streak(_):                                      # a speed line, thick in front (up)
    x, y, _, _ = space(ART); w = .02 + .2 * np.clip((y + .95) / 1.7, 0, 1) ** 1.4; a = ((abs(x) < w) & (y > -.95) & (y < .85)).astype(float); a *= np.where(y < -.45, .45, np.where(y < 0, .75, 1)); return np.ones_like(a), a


@picture("Slash", art=48)
def slash(_):
    x, y, r, _ = space(48); a = ((r < .92) & (np.hypot(x, y + .34) > .84)).astype(float); a[(np.hypot(x, y + .18) < .84) & (a > 0)] = .5; return np.ones_like(a), a


@picture("Bolt", 2)
def bolt(i):
    rng = np.random.default_rng([3, 8, 13, 21][i]); m = np.zeros((ART, ART), bool); c = 16; row = 1
    while row < 31:
        step = rng.integers(3, 7); new = int(np.clip(c + rng.choice([-7, -5, 5, 7]), 7, 25)); m[row:row + step, c - 1:c + 2] = 1; e = min(row + step, 30); m[e - 2:e, min(c, new) - 1:max(c, new) + 2] = 1; c = new; row += step
    m[31:] = 0; p = np.pad(m, 1); halo = p[1:-1, :-2] | p[1:-1, 2:] | p[:-2, 1:-1] | p[2:, 1:-1]
    return np.where(m, 1, .75), np.where(m, 1, np.where(halo, .4, 0))


# ---- shine
def star(n, long, wide, soft=.62):
    x, y, _, _ = space(n); return (abs(x) / long) ** soft + (abs(y) / wide) ** soft


@picture("Sparkle", 2)
def sparkle(i):                                     # four moments of a twinkle
    big = [.9, .66, .42, .78][i]; m = star(ART, big, big, .6) < 1; core = star(ART, big * .62, big * .62, .7) < 1; return np.where(core, 1, .84), m.astype(float)


@picture("Flare", art=64)
def flare(_):
    m = (star(64, .95, .95, .42) < 1) | (star(64, .5, .5, .7) < 1); _, _, r, _ = space(64); return np.ones((64, 64)), np.where(m, 1, np.where(r < .34, .35, np.where(r < .5, .15, 0)))


@picture("Glow", art=128, cell=128, smooth=True)
def glow(_):
    _, _, r, _ = space(128); return np.ones((128, 128)), np.clip(1 - r / .95, 0, 1) ** 1.9


@picture("Rays", art=96, cell=384)
def rays(_):
    _, _, r, ang = space(96); w = np.cos(ang * 9) + .5 * np.cos(ang * 4 + 1); a = np.where(w > .25, 1, 0) * np.clip(1 - r / (.93 - .14 * (np.cos(ang * 4 + 2) > 0)), 0, 1); return np.ones((96, 96)), np.ceil(a * 5) / 5 * .9


@picture("Ember", 2)
def ember(i):
    x, y, _, _ = space(ART); s = [.42, .32, .5, .26][i]; q = abs(x) + abs(y) if i % 2 else np.maximum(abs(x), abs(y)); return np.where(q < s * .6, 1, .8), np.where(q < s, 1, np.where(q < s + .22, .32, 0))


# ---- magic and creatures
@picture("Swirl", art=64)
def swirl(_):
    _, _, r, ang = space(64); a = np.zeros((64, 64)); phase = np.mod(ang * 3 + np.log(r + .06) * 5.2, 2 * np.pi); a[phase < 2.1] = .55; a[phase < 1.2] = 1; a[(r > .94) | (r < .1)] = 0; a[(r > .78) & (phase > .8)] *= .5; return np.ones((64, 64)), a


@picture("Wisp", 2)
def wisp(i):                                        # a ghostly flame
    x, y, _, _ = space(ART); bend = .22 * np.sin(y * 3.2 + i * np.pi / 2) * (y + .8) / 1.6; w = np.where(y < -.3, np.sqrt(np.clip(.3 - (y + .35) ** 2 * 1.2, 0, 1)), .52 * np.clip((.92 - y) / 1.22, 0, 1)); d = abs(x - bend)
    return np.where(d < w * .5, 1, .82), np.where(d < w * .5, 1, np.where(d < w, .6, 0))


@picture("Shard", 2)
def shard(i):
    x, y, _, _ = space(ART); a, b = [(.3, .9), (.42, .7), (.24, .75), (.5, .5)][i]; top = [.2, -.1, .35, 0][i]
    w = np.where(y > top, a * (b - y) / (b - top), a * (b + y) / (b + top)); return np.where(x < -w * .1, 1, .72), ((abs(x) < w) & (abs(y) < b)).astype(float)


@picture("Leaf", 2)
def leaf(i):
    x, y, _, _ = space(ART); t = [.5, 1.1, .2, .8][i]; u, v = x * np.cos(t) + y * np.sin(t), -x * np.sin(t) + y * np.cos(t); m = abs(v) < .36 * np.clip(1 - (u / .86) ** 2, 0, 1); return np.where(abs(v) < .06, .66, np.where(v > 0, 1, .84)), m.astype(float)


# ---- for Beams and Trails. They repeat along their length (left to right)
@picture("Flow", art=64, cell=256, margin=False)
def flow(_):
    rng = np.random.default_rng(9); a = np.full((64, 64), .3)
    for _ in range(26):
        x0, y0, w = rng.integers(0, 64), rng.integers(1, 31) * 2, rng.integers(10, 34); a[y0:y0 + 2, (x0 + np.arange(w)) % 64] = rng.choice([.65, 1])
    a[:3] = a[-3:] = 1; return np.ones((64, 64)), a


@picture("Tail", art=64, cell=256, margin=False)
def tail(_):                                        # one piece, not repeating: full on the left, breaking into blocks on the right
    x, y, _, _ = space(64); noise = np.random.default_rng(4).random((16, 16)).repeat(4, 0).repeat(4, 1); left = (x + 1) / 2; m = (abs(y) < 1 - left * .7) & (noise > (left - .35) * 1.5); return np.ones((64, 64)), np.where(m, np.where(abs(y) < .45 * (1 - left), 1, .6), 0)


def make(name):
    p = PICTURES[name]; g, c = p["grid"], p["cell"]; out = np.zeros((g * c, g * c, 4), np.uint8); out[..., :3] = 255
    for i in range(g * g):
        v, a = p["draw"](i); a = np.array(a, float)
        if p["margin"]: a[[0, -1]] = 0; a[:, [0, -1]] = 0
        px = np.full((*a.shape, 4), 255, np.uint8); px[..., :3] = np.where(a > 0, np.clip(v, 0, 1) * 255, 255).astype(np.uint8)[..., None]; px[..., 3] = (np.clip(a, 0, 1) * 255).astype(np.uint8)
        im = Image.fromarray(px).resize((c, c), Image.BILINEAR if p["smooth"] else Image.NEAREST); r, k = divmod(i, g); out[r * c:(r + 1) * c, k * c:(k + 1) * c] = np.array(im)
    return Image.fromarray(out)


if __name__ == "__main__":
    q = argparse.ArgumentParser(); q.add_argument("--out", required=True); q.add_argument("--only"); q.add_argument("--sheet", action="store_true"); o = q.parse_args(); os.makedirs(o.out, exist_ok=True)
    names = o.only.split(",") if o.only else list(PICTURES); s = 230; wide = 6; sheet = Image.new("RGB", (wide * s, (len(names) + wide - 1) // wide * (s + 18)), "#17646C"); d = ImageDraw.Draw(sheet)
    for i, n in enumerate(names):
        im = make(n); im.save(os.path.join(o.out, n + ".png"), optimize=True); t = im.resize((s - 10, s - 10), Image.LANCZOS); at = (i % wide * s + 5, i // wide * (s + 18) + 18); sheet.paste(t, at, t); d.text((at[0], at[1] - 14), n, fill="white")
    if o.sheet: sheet.save(os.path.join(o.out, "_sheet.png"))
    print(len(names), "pictures in", o.out)
