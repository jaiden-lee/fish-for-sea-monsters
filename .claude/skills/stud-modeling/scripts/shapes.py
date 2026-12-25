"""Shape helpers for creature files. They all make square blocks and keep every creature in one style.

Positions are in studs: +Y is forward, +X is the creature's right... seen from behind, and +Z is up.
A "color" is a palette name, or a function (x, y, z) -> name. Return None from it to leave the block out.
Bodies are symmetric when their shape and colors only use abs(x).
"""


def solid(inside, lo, hi, c, color):
    """Every block of size c between lo and hi whose center passes inside(x, y, z)."""
    r = [range(math.floor(lo[k] / c), math.ceil(hi[k] / c)) for k in range(3)]; cells = {}
    for i in r[0]:
        for j in r[1]:
            for k in r[2]:
                p = ((i + .5) * c, (j + .5) * c, (k + .5) * c)
                if inside(*p):
                    name = color(*p) if callable(color) else color
                    if name: cells[i, j, k] = name
    return cells


def hull(profile, c, color, power=2.6):
    """A fish-like body. profile: rows of (y, bottom z, top z, half width), in any order. power: 2 is round, 4 is boxy."""
    rows = sorted(profile)
    def at(y):
        for a, b in zip(rows, rows[1:]):
            if a[0] <= y <= b[0]: t = (y - a[0]) / (b[0] - a[0] or 1); return [a[n] + (b[n] - a[n]) * t for n in (1, 2, 3)]
    def inside(x, y, z):
        q = at(y)
        if not q: return False
        low, top, wide = q; h = (top - low) / 2
        return h > 0 and wide > 0 and (abs(x) / wide) ** power + (abs(z - low - h) / h) ** power <= 1
    w = max(r[3] for r in rows)
    return solid(inside, (-w, rows[0][0], min(r[1] for r in rows)), (w, rows[-1][0], max(r[2] for r in rows)), c, color)


def ball(at, radius, c, color, power=2.):
    """radius: one number or (x, y, z)."""
    r = radius if isinstance(radius, (tuple, list)) else (radius,) * 3
    return solid(lambda *p: sum((abs(p[k] - at[k]) / r[k]) ** power for k in range(3)) <= 1, [at[k] - r[k] for k in range(3)], [at[k] + r[k] for k in range(3)], c, color)


def tube(points, c, color):
    """A thick line through points (x, y, z, radius). Good for tentacles, legs, horns and whiskers."""
    P = [(Vector(p[:3]), p[3]) for p in points]
    def near(x, y, z):
        q = Vector((x, y, z))
        for (a, ra), (b, rb) in zip(P, P[1:]):
            d = b - a; t = min(1, max(0, (q - a).dot(d) / (d.length_squared or 1)))
            if (q - a - d * t).length <= ra + (rb - ra) * t: return True
        return False
    m = max(r for _, r in P); return solid(near, [min(p[k] for p, _ in P) - m for k in range(3)], [max(p[k] for p, _ in P) + m for k in range(3)], c, color)


def upright(poly, c, color, half=1):
    """A flat fin standing on the middle line. poly: outline in (y, z). color: (y, z) -> name or a name.
    half: blocks on each side of the middle. With 2 or more, the rim is one block thinner, so the edge steps down."""
    r = [range(math.floor(min(p[k] for p in poly) / c), math.ceil(max(p[k] for p in poly) / c)) for k in (0, 1)]
    on = {(j, k) for j in r[0] for k in r[1] if in_polygon(((j + .5) * c, (k + .5) * c), poly)}; cells = {}
    for j, k in on:
        inner = half > 1 and all((j + a, k + b) in on for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))); n = half if inner else max(1, half - 1)
        name = color((j + .5) * c, (k + .5) * c) if callable(color) else color
        for i in range(-n, n): cells[i, j, k] = name
    return cells


def flat(poly, c, color, thick=2):
    """A flat fin in its own space, to place with side_fins or frame. poly: outline in (along, up), starting at (0, 0)."""
    r = [range(math.floor(min(p[k] for p in poly) / c), math.ceil(max(p[k] for p in poly) / c)) for k in (0, 1)]
    on = {(i, j) for i in r[0] for j in r[1] if in_polygon(((i + .5) * c, (j + .5) * c), poly)}; cells = {}
    for i, j in on:
        inner = thick > 1 and all((i + a, j + b) in on for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        for k in range(-thick + 1 if inner else -max(1, thick - 1) + 1, 1): cells[i, j, k] = color((i + .5) * c, (j + .5) * c) if callable(color) else color
    return cells


def frame(at, along, up):
    """Turns a flat shape: its length goes along, its width goes up."""
    a = Vector(along).normalized(); u = Vector(up); u = (u - a * u.dot(a)).normalized()
    f = Matrix((a, u, a.cross(u))).transposed().to_4x4(); f.translation = Vector(at); return f


MIRROR = Matrix.Diagonal((-1, 1, 1, 1))


def both_sides(m, part, pivot, cells, scale, f):
    """Adds Right<part> and its mirror image Left<part>. pivot and f are for the right side (+X)."""
    m.part("Right" + part, pivot); m.grid("Right" + part, cells, scale, f)
    m.part("Left" + part, (-pivot[0], pivot[1], pivot[2])); m.grid("Left" + part, cells, scale, MIRROR @ f)


def mirrored(cells):
    """The same loose blocks on the other side, for parts that sit straight on the grid."""
    return {(-1 - i, j, k): v for (i, j, k), v in cells.items()}


def rays(origin, step, name, deep):
    """Color function for fins: thin rays that fan out from origin, alternating two shades. step: degrees."""
    return lambda a, b: deep if int(math.degrees(math.atan2(b - origin[1], a - origin[0])) // step) % 2 else name


EYE = [". . W W W . .", ". W I I I W .", "W I I I I I W", "W I G G I I W", "W I G G I I W", "W I I I I I W", "W I I I I I W", ". W I I I W .", ". . W W W . ."]


def eyes(m, part, cells, c, at, out, size=1.2, pattern=EYE, colors=None, skin=None):
    """Two flat square-block eyes on the body blocks `cells` (which must be symmetric). Call it before m.grid(part, cells, ...).
    at: near the middle of the right eye. out: the way it looks. size: height in studs. Blocks that would poke through get trimmed.
    skin: the head color around the eyes. It colors the sides of the plate, so the eye looks set in instead of stuck on.
    pattern letters are looked up in colors: W White, I Ink, G White unless you pass your own."""
    names = {"W": "White", "I": "Ink", "G": "White", **(colors or {})}; rows = [r.split() for r in pattern]; e = size / len(rows); wide = e * len(rows[0])
    n = Vector(out).normalized(); side = Vector((-n.y, n.x, 0)).normalized(); up = n.cross(side); at = Vector(at); up = up if up.z > 0 else -up; side = up.cross(n)
    corners = lambda b: [Vector((b[0] + (q & 1), b[1] + (q >> 1 & 1), b[2] + (q >> 2))) * c - at for q in range(8)]
    near = lambda d, k: abs(d.dot(side)) < wide * k and abs(d.dot(up)) < size * k
    front = sorted(d.dot(n) for b in cells if (b[0] + .5) * at.x > 0 for d in corners(b) if near(d, .45) and d.dot(n) > -size * .5); reach = front[int(len(front) * .93)] if front else 0
    for b in [b for b in cells if any(near(d, .58) and d.dot(n) > reach - .06 for d in corners(b))]: cells.pop(b, None); cells.pop((-1 - b[0], b[1], b[2]), None)
    thick = .1; f = Matrix((side, up, n)).transposed().to_4x4(); f.translation = at + n * reach - side * wide / 2 - up * size / 2
    plate = {(i, len(rows) - 1 - r, k): skin if skin and k < 0 else names[ch] for r, row in enumerate(rows) for i, ch in enumerate(row) if ch != "." for k in range(-3, 1)}
    for s in (Matrix.Identity(4), MIRROR): m.grid(part, plate, (e, e, thick), s @ f)


SMILE = ["X......X", "XX....XX", ".XXXXXX."]
GRIN = ["XXXXXXXXXX", "X.WWWWWW.X", "XX......XX", ".XXXXXXXX."]


def mouth(m, part, cells, c, z, pattern=SMILE, size=.11, colors=None):
    """A flat mouth on the very front of `cells`, centered, with its middle at height z. Letters: X Ink, W White, or your own in colors."""
    names = {"X": "Ink", "W": "White", **(colors or {})}; w, h = len(pattern[0]), len(pattern)
    front = max(b[1] + 1 for b in cells if abs((b[2] + .5) * c - z) <= max(c, h * size / 2) and abs((b[0] + .5) * c) <= w * size / 2) * c
    plate = {(i, 0, h - 1 - r): names[ch] for r, row in enumerate(pattern) for i, ch in enumerate(row) if ch in names}
    m.grid(part, plate, (size, .09, size), Matrix.Translation((-w * size / 2, front - .02, z - h * size / 2)))


def sticker(m, part, cells, c, at, out, pattern, colors, size=.12):
    """A flat drawing laid on the body on both sides, for cheeks, marks and runes. at and out work as in eyes."""
    rows = [r.replace(" ", "") for r in pattern]; n = Vector(out).normalized(); at = Vector(at); up = Z_UP - n * n.z; up = up.normalized() if up.length > .1 else Vector((0, 1, 0)); side = up.cross(n)
    w, h = len(rows[0]) * size, len(rows) * size
    near = lambda x, y: [d.dot(n) for b in cells for q in range(8) for d in [Vector((b[0] + (q & 1), b[1] + (q >> 1 & 1), b[2] + (q >> 2))) * c - at] if abs(d.dot(side)) < x and abs(d.dot(up)) < y]
    hits = near(w * .45, h * .45) or near(max(w * .45, c), max(h * .45, c))      # a drawing smaller than a block can miss every corner
    f = Matrix((side, up, n)).transposed().to_4x4(); f.translation = at + n * ((max(hits) if hits else 0) - .03) - side * w / 2 - up * h / 2
    plate = {(i, len(rows) - 1 - r, 0): colors[ch] for r, row in enumerate(rows) for i, ch in enumerate(row) if ch in colors}
    for s in (Matrix.Identity(4), MIRROR): m.grid(part, plate, (size, size, .09), s @ f)


Z_UP = Vector((0, 0, 1))


def spots(points, name, other):
    """Color function for round spots on a curved body. points: (x, y, z, radius) on the skin, right side only.
    other: the color, or color function, everywhere else."""
    def color(x, y, z):
        if any((abs(x) - a) ** 2 + (y - b) ** 2 + (z - d) ** 2 < r * r for a, b, d, r in points): return name
        return other(x, y, z) if callable(other) else other
    return color


def spike(m, part, at, out, width, length, color, deep=None, steps=3):
    """A stepped square spike that stands straight out of the body at `at`. deep: a darker color for its foot."""
    n = Vector(out).normalized(); a = n.cross(Vector((0, 1, 0)) if abs(n.y) < .8 else Vector((1, 0, 0))).normalized()
    f = Matrix((a, n.cross(a), n)).transposed().to_4x4(); f.translation = Vector(at); h = length / steps
    for i in range(steps):
        w = width * (1 - i / steps) / 2; low = i * h - (.2 * width if i == 0 else 0)
        m.grid(part, {(q, r, 0): deep if deep and i == 0 else color for q in (-1, 0) for r in (-1, 0)}, (w, w, (i + 1) * h - low), f @ Matrix.Translation((0, 0, low)))


def tidy(m):
    """Drops blocks that two parts share, so their colors can't flicker. The part added first keeps the block."""
    taken = {}
    for name, (_, grids) in m.parts.items():
        for cells, scale, f in grids:
            if f != Matrix.Identity(4): continue
            key = tuple(round(s, 4) for s in scale); have = taken.setdefault(key, {})
            for b in [b for b in cells if have.get(b, name) != name]: del cells[b]
            for b in cells: have[b] = name


# ---- few big blocks: for models of 300 to 800 triangles, see creature-animation/creatures/Button.py
def slices(rows, names, bottom=0):
    """A symmetric body, one row per slice from the nose back: (widths, color letter). widths has one digit per layer, top to bottom,
    all odd or 0, such as "03530". A color may also be a string with one letter per layer. Place it with at_middle."""
    out = {}
    for j, (row, col) in enumerate(rows):
        for r, w in enumerate(row):
            w = int(w); assert w == 0 or w % 2, "slice widths must be odd or 0"
            for i in range(-(w // 2), w // 2 + 1) if w else (): out[i, -1 - j, len(row) - 1 - r + bottom] = names[col[r] if len(col) > 1 else col]
    return out


def drawn(rows, names):
    """An upright picture, one block thick, seen with the nose to the left. Its first letter is the top front block. "." is empty."""
    return {(0, -1 - j, -1 - r): names[ch] for r, row in enumerate(rows) for j, ch in enumerate(row) if ch != "."}


def drawn_flat(rows, names):
    """A side fin or wing drawn flat, root first, centered on its length. Place it with frame, or with both_sides."""
    return {(i, len(rows) // 2 - r, 0): names[ch] for r, row in enumerate(rows) for i, ch in enumerate(row) if ch != "."}


def at_middle(c, front, height=0):
    """The place for slices() and drawn(): block 0 sits on the middle line, the front face at y = front, and layer 0 starts (for drawn: the top is) at z = height."""
    return Matrix.Translation((-c / 2, front, height))
