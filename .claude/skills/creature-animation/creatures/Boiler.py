"""Boiler, a giant tube worm with a toothed mouth, a crown of fire petals and lava cracks. Sheet 06-Volcanic-Trench-1500m/49-51.png, row 1."""
PETALS = 14
def petal(i):
    """Where petal i grows, counted clockwise from the top as seen from the front: the direction away from the middle."""
    a = math.tau * i / PETALS; return Vector((math.sin(a), 0, math.cos(a)))
def breathe(x): return -math.cos(x + .5 * math.sin(x))           # opens slowly, closes a little faster
def KIND(r):
    """A worm: slow up and down waves run from the neck to the tail. Petal1 to Petal14: each folds back and opens, and its tip trails. The mouth is stiff."""
    fins = []
    for i in range(PETALS):
        d = petal(i); fold = d.cross(-r["Y"]); f = r["limb"](f"Petal{i + 1}", "Head", d, [(fold, 6, 5, 0), (r["Y"], 2.5, 3, 1.2)], bones=3, lag=.7, delay=.45 * (1 - d.z) + .25 * (i % 2)); f["wave"] = breathe; fins.append(f)
    return dict(spine=["Head", "Body", "Spine1", "Spine2", "Spine3", "Spine4"], axis=r["X"], wave=.95, turn=(5, 9, 22), lobes=None, seconds=2.6, bob=.15, roll=3, fins=fins)


m = StudModel("Boiler", [("Bone", "EED8C9", True), ("BoneDeep", "D3B8AB", True), ("BoneDark", "B79C92", True), ("Rock", "5E4A52", True), ("RockDeep", "46363F", True), ("Red", "EF300E", True), ("RedDeep", "C81D10", True), ("RedDark", "9C1210", True),
    ("Orange", "FF8A12", True), ("Yellow", "FFC707", True), ("Lava", "FFD010", False), ("Ember", "FE7010", False), ("Tooth", "FFEBD6", False), ("Throat", "8A1218", False), ("ThroatDeep", "4E0910", False), ("Dark", "1D0508", False)], OUT)
c = .62; s = (c, c, c)
def on(table, v):                         # read a value between two entries of a table
    return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])
def far(lines, a, b):
    """Distance from a point to the nearest of these lines."""
    best = 99; p = Vector((a, b))
    for l in lines:
        for p0, p1 in zip(l, l[1:]):
            p0 = Vector(p0); d = Vector(p1) - p0; best = min(best, (p - p0 - d * min(1, max(0, (p - p0).dot(d) / (d.length_squared or 1)))).length)
    return best
def crack(d, core=.29, glow=.56): return "Lava" if d < core else "Ember" if d < glow else None
def paint(part, cells, size, color, f=None, solid_=None, axes=(0, 1, 2)):
    """Lays thin half-size plates on every open face of `cells`, so a line stays whole where it climbs over steps. color: (x, y, z) -> name or None."""
    solid_ = solid_ or cells
    for axis in axes:
        a, b = [q for q in range(3) if q != axis]; out = {}
        for q in cells:
            for way in (1, -1):
                n = list(q); n[axis] += way
                if tuple(n) in solid_: continue
                for i in (0, 1):
                    for j in (0, 1):
                        p = [0, 0, 0]; p[a] = (q[a] + .25 + i / 2) * size[a]; p[b] = (q[b] + .25 + j / 2) * size[b]; p[axis] = (q[axis] + (way > 0)) * size[axis]
                        name = color(*p)
                        if name: g = [0, 0, 0]; g[a], g[b], g[axis] = 2 * q[a] + i, 2 * q[b] + j, (q[axis] + 1) * 8 if way > 0 else q[axis] * 8 - 1; out[tuple(g)] = name
        half = [v / 2 for v in size]; half[axis] = size[axis] / 8
        while out:                                                                         # join equal neighbors into one box: far fewer triangles
            g = min(out); name = out[g]; at = lambda i, j: tuple(g[q] + (i if q == a else j if q == b else 0) for q in range(3)); best = []
            for first in (0, 1):
                n = [1, 1]
                for d in (first, 1 - first):
                    while n[d] < 10 and all(out.get(at(*((n[0], i) if d == 0 else (i, n[1])))) == name for i in range(n[1 - d])): n[d] += 1
                best.append((n[0] * n[1], *n))
            _, w, h = max(best)
            for i in range(w):
                for j in range(h): del out[at(i, j)]
            box = list(half); box[a] *= w; box[b] *= h
            m.grid(part, {(0, 0, 0): name}, box, (f or Matrix.Identity(4)) @ Matrix.Translation([g[q] * half[q] for q in range(3)]))


# ---- body: rings that overlap like roof tiles, wide at the front of each and dark at the back
WIDE = [(-10, 1.0), (-9.4, 1.45), (-8.7, 1.8), (-7.6, 2.1), (-5, 2.4), (0, 2.8), (5, 2.9), (6.5, 2.85), (8, 2.6), (10, 2.6)]
RING = 4                                                          # blocks per ring
def ring_at(y): return (math.floor(y / c) + 17) % RING             # 3 at the front of a ring, 0 at its back
def radius(y): return on(WIDE, y) + (-.12 if ring_at(y) == 0 else .32) * (y > -7.2)
def body_in(x, y, z): return -10 < y < 8.3 and math.hypot(x, z) < radius(y)
def skin(x, y, z): return "BoneDark" if ring_at(y) == 0 and y > -7.2 else "BoneDeep" if z < -1.4 else "Bone"
body = solid(body_in, (-4, -10, -4), (4, 8.3, 4), c, skin)
ZIG = [(6, .46), (3.8, .46), (3.1, -.46), (.7, -.46), (0, .46), (-2.5, .46), (-3.2, -.46), (-5.6, -.46), (-6.3, .16), (-8.7, .16)]
def side_lava(x, y, z): return crack(far([ZIG], y, z)) if abs(x) > .7 * radius(y) else None
def top_lava(x, y, z): return crack(far([[(a, -b) for a, b in ZIG]], y, x)) if z > .7 * radius(y) else None

# ---- mouth: a ring of twelve bony knuckles around a deep throat
def mouth_in(x, y, z): r = math.hypot(x, z); return r < 2.5 and y < 7.6 or 2.3 < r < 3.2
def mouth_skin(x, y, z): r = math.hypot(x, z); return ("Dark" if r < 1.4 else "ThroatDeep") if y < 7.6 and r < 2.5 else "Throat" if r < 2.65 else "BoneDark"
head = solid(mouth_in, (-3.5, 6.9, -3.5), (3.5, 9.2, 3.5), c, mouth_skin)
body = {b: v for b, v in body.items() if b not in head and not ((b[1] + .5) * c > 6.9 and math.hypot((b[0] + .5) * c, (b[2] + .5) * c) < 2.5)}
m.part("Head", (0, 6.4, 0)); m.part("Torso", (0, 0, 0))
for i in range(12):                                                # each knuckle holds a tooth that points at the middle
    a = math.tau * (i + .5) / 12; out = Vector((math.sin(a), 0, math.cos(a))); f = frame(out * 2.5, out, out.cross(Vector((0, 1, 0)))) ; k = f.to_3x3().col[2].y
    m.grid("Head", {(u, v, w): "Bone" for u in (0,) for v in (-1, 0) for w in (0, 1)}, (.8, .74, .7), f @ Matrix.Translation((0, 0, 8.55 if k > 0 else -9.95)))
    f = frame(out * 2.6 + Vector((0, 9.35, 0)), -out + Vector((0, .2, 0)), (0, 1, 0))
    for n, (w, h) in enumerate(((.82, .43), (.52, .43), (.26, .43))): m.grid("Head", {(0, 0, 0): "Tooth"}, (h, w, w), f @ Matrix.Translation((.43 * n, -w / 2, -w / 2)))
near = {b: v for b, v in body.items() if (b[1] + .5) * c > 6.6}; torso = {b: v for b, v in body.items() if b not in near}
m.grid("Head", {**near, **head}, s); m.grid("Torso", torso, s); paint("Torso", torso, s, side_lava, solid_=body, axes=(0, 1)); paint("Torso", torso, s, top_lava, solid_=body, axes=(2, 1))

# ---- boulders with a glowing star, in four rows between the cracks
def boulder(turn, y, size):
    a = math.radians(turn); out = Vector((math.sin(a), 0, math.cos(a))); q = size / 2; f = frame(out * (radius(y) - .2) + Vector((0, y, 0)), (0, 1, 0), out.cross(Vector((0, 1, 0))))
    if f.to_3x3().col[2].dot(out) < 0: f = f @ Matrix.Diagonal((1, -1, -1, 1))
    m.grid("Torso", {(i, j, 0): "RockDeep" if i < -1 else "Rock" for i in range(-2, 2) for j in range(-2, 2) if abs(i + .5) + abs(j + .5) < 2.6}, (q, q, .75), f)
    m.grid("Torso", {(0, 0, 0): "Rock"}, (q * 2.5, q * 2.5, .4), f @ Matrix.Translation((-q * 1.25, -q * 1.25, .75)))
    for u, v, h, name in ((2.0, .7, 1.2, "Ember"), (.7, 2.0, 1.2, "Ember"), (.8, .8, 1.25, "Lava")): m.grid("Torso", {(0, 0, 0): name}, (q * u, q * v, .1), f @ Matrix.Translation((-q * u / 2, -q * v / 2, h - .06)))   # a four-pointed star
for turn, rows in ((50, ((3.4, 1.25), (.1, 1.2), (-3.2, 1.05), (-6.2, .85))), (130, ((1.6, 1.25), (-1.6, 1.15), (-4.8, .95)))):
    for y, size in rows:
        for q in (turn, -turn): boulder(q, y, size)

# ---- crown: petals that lean back and curl. Every second one sits deeper and darker
b = .66
WIDTH = [1, 2, 2, 2, 2, 2, 2, 1, 1]
def leaf(back):
    cells = {}; curve = lambda i: int((.036 if back else .06) * i * i)
    for i, w in enumerate(WIDTH):
        for j in range(-w, w):
            tip = i + (0 if j in (-1, 0) else 1); name = "Yellow" if tip > 6 else "Orange" if tip > 5 else ("Red" if j in (-1, 0) else "RedDeep") if not back else ("RedDeep" if j in (-1, 0) else "RedDark")
            for k in {curve(i), curve(min(i + 1, len(WIDTH) - 1))}: cells[i, j, k] = name
    return cells
for i in range(PETALS):
    d = petal(i); back = i % 2; lean = math.radians(42 if back else 24); at = d * 2.8 + Vector((0, 7.3 if back else 8.0, 0))
    along = d * math.cos(lean) + Vector((0, -math.sin(lean), 0)); f = frame(at, along, d.cross(Vector((0, 1, 0))))
    if f.to_3x3().col[2].y > 0: f = f @ Matrix.Diagonal((1, -1, -1, 1))
    m.part(f"Petal{i + 1}", at); m.grid(f"Petal{i + 1}", leaf(back), (b * (1.08 if back else 1), .62, .46), f)
