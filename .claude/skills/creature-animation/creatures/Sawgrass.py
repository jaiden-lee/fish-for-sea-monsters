"""Sawgrass, a moray eel with a wide toothy grin and a leafy frill down its back. Sheet 02-Kelp-Forest-50m/16-18.png, row 3."""
KIND = "Serpent"
m = StudModel("Sawgrass", [("Green", "3F6B3A", True), ("GreenDeep", "335A30", True), ("Brow", "2C4F2A", False), ("Olive", "A4B509", True), ("OliveDeep", "8B9B06", True), ("Lime", "CDD322", True), ("Spot", "ECEF50", True),
    ("Cream", "F7E795", True), ("CreamDeep", "E3CF7E", True), ("Tooth", "DFE030", False), ("Mouth", "6B1F2A", True), ("Tongue", "E07088", True), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .32; s = (c, c, c)

# one straight body. Rows are (y, bottom, top, half width)
rows = [(5.95, -1.6, 1.15, .95), (5.5, -1.72, 1.3, 1.15), (4.8, -1.72, 1.42, 1.32), (4.0, -1.66, 1.52, 1.45), (3.2, -1.6, 1.56, 1.52), (2.4, -1.6, 1.5, 1.5), (1.5, -1.5, 1.35, 1.38), (.3, -1.3, 1.18, 1.22),
        (-1, -1.15, 1.08, 1.1), (-2.5, -1.0, .98, .95), (-4, -.85, .85, .76), (-5.4, -.68, .65, .52), (-6.4, -.45, .4, .35)]
def at(y, n): y = min(5.94, max(-6.39, y)); return next(a[n] + (b[n] - a[n]) * (y - a[0]) / (b[0] - a[0]) for a, b in zip(rows, rows[1:]) if b[0] <= y <= a[0])
APEX = 3.1; roof = lambda y: .02 + .22 * (y - APEX); floor = lambda y: -.15 - .34 * (y - APEX)      # the open mouth is a wedge between these
def near(y, z, *pts):                     # distance to a line drawn on the side view
    q = Vector((y, z)); best = 9
    for a, b in zip(pts, pts[1:]): a, b = Vector(a), Vector(b); d = b - a; best = min(best, (q - a - d * min(1, max(0, (q - a).dot(d) / d.length_squared))).length)
    return best
# yellow patches on the flanks: (y, z) of the middle, then blocks along and up
SPOTS = [(.3, .8, 2, 1), (-.95, .65, 3, 2), (-2.4, .5, 2, 2), (-3.3, .15, 2, 1), (-4.2, .5, 2, 1), (-5.2, .15, 1, 1)]
PATCH = {(round(y / c - w / 2) + i, round(z / c - h / 2) + k) for y, z, w, h in SPOTS for i in range(w) for k in range(h)}
def skin(x, y, z):
    side = abs(x) > .5 * at(y, 3); low, high = at(y, 1), at(y, 2); line = low + .42 * (high - low); a = abs(x)
    if y > APEX - .35:                    # around the mouth: cream lips, dark inside
        gap = max(z - floor(y), roof(y) - z)
        if roof(y) + c * 1.05 > z > floor(y) - c * 1.05 and a < at(y, 3) - .42 - .1 * (y - APEX) and y < 5.6: return "Mouth"
        if z < floor(y) + .1 or z < roof(y) + c * (1.05 if y > 3.6 else 1.6): return "Cream" if z > low + .3 else "CreamDeep"
    if y <= APEX - .35 and side:
        if near(y, z, (3.0, .8), (2.4, .8), (1.75, .5), (1.75, -.1), (2.4, -.45)) < .17: return "Cream"
        if min(near(y, z, (1.12, .5), (1.12, -.6)), near(y, z, (.48, .2), (.48, -.6))) < .16: return "Cream"
    if a > .75 * at(y, 3) * .8 and near(y, z, (3.1, 1.25), (2.2, 1.0)) < .15: return "Spot"
    if side and (math.floor(y / c), math.floor(z / c)) in PATCH: return "Spot"
    if z < line: return "CreamDeep" if z < low + .3 or math.floor(y / c) % 4 == 0 else "Cream"
    if z > high - .4 and (a < c and y < 3.3 or c < a < 2 * c and 3.2 < y < 3.55): return "Spot"
    return "Green" if z > line + .5 or y > 2 else "GreenDeep"
body = hull(rows, c, skin); yz = lambda b: ((b[1] + .5) * c, (b[2] + .5) * c); HEAD, TAIL = 2.6, -4.2
body = {b: v for b, v in body.items() if yz(b)[0] < APEX or not floor(yz(b)[0]) < yz(b)[1] < roof(yz(b)[0])}
jaw = {b: v for b, v in body.items() if yz(b)[0] > APEX - .2 and yz(b)[1] < floor(yz(b)[0]) and yz(b)[0] < 5.7}
head = {b: v for b, v in body.items() if b not in jaw and yz(b)[0] > HEAD and not (yz(b)[1] < -.5 and yz(b)[0] > 5.6)}
torso = {b: v for b, v in body.items() if TAIL < yz(b)[0] <= HEAD}; tail = {b: v for b, v in body.items() if yz(b)[0] <= TAIL}
for i in range(-2, 2):                    # the tongue lies on the lower jaw
    for j in range(math.floor(3.0 / c), math.floor((4.9 - .3 * (i in (-2, 1))) / c)):
        k = max([b[2] for b in jaw if b[0] == i and b[1] == j] or [None], key=lambda v: -99 if v is None else v)
        if k is not None: jaw[i, j, k] = "Tongue"
m.part("Head", (0, HEAD, 0)); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, TAIL, 0)); m.part("Jaw", (0, APEX - .1, -.3))
FIERCE = ["B B B . . . . . .", "B B B B B . . . .", ". W W B B B B . .", ". W I I B B B B B", "W I I I I I B B B", "W I G G I I I W .", "W I G G I I I W .", "W I I I I I I W .", ". W I I I I W . .", ". . W W W W . . ."]
eyes(m, "Head", head, c, at=(1.2, 3.95, .85), out=(.88, .42, .2), size=1.35, pattern=FIERCE, colors={"B": "Brow"})
m.grid("Head", head, s); m.grid("Jaw", jaw, s); m.grid("Torso", torso, s); m.grid("Tail", tail, s)

# teeth: square steps down to a point
b = .1
def tooth(part, x, y, z, up):
    cells = {(i, j, k): "Tooth" for k, n in enumerate((2, 2, 2, 1, 1, 0), -1) for i in range(-n, n + 1) for j in range(-n, n + 1)}
    m.grid(part, cells, (b, b, b), Matrix.Translation((x - b / 2, y - b / 2, z)) @ Matrix.Diagonal((1, 1, up, 1)))
for x in (1, -1):
    for y in (4.9, 4.2): tooth("Head", x * (at(y, 3) - .3), y, round(roof(y) / c) * c, -1)
    tooth("Head", x * .4, 5.6, round(roof(5.6) / c) * c, -1)
    tooth("Jaw", x * (at(4.6, 3) - .42), 4.6, round(floor(4.6) / c) * c, 1); tooth("Jaw", x * .5, 5.35, round(floor(5.3) / c) * c, 1)

# frill: leaves that lean back, one row on the middle line and one on each side
def leaves(lobes, low):
    """lobes: (front, back, height), as distances along the body. Returns an outline."""
    out = [(lobes[0][0], -.4)]
    for a, z, h in lobes: L = z - a; out += [(a, low * .7), (a + .3 * L, .62 * h), (a + .55 * L, .95 * h), (a + .8 * L, h), (a + 1.12 * L, .92 * h), (a + 1.15 * L, .72 * h), (a + .95 * L, .55 * h), (a + .93 * L, low)]
    return out + [(lobes[-1][1], -.4)]
def leafy(cells, up):                      # bright on the upper edge, darker toward the body. up: which way the leaves grow, 1 or 2
    over = lambda q, n: tuple(v + n * (i == up) for i, v in enumerate(q)) in cells
    return {q: "Lime" if not (over(q, 1) and over(q, 2)) else v for q, v in cells.items()}
e = .22; inside = lambda y, z, by: z < at(y, 2) - by
LOBES = [(-2.4, -.8, 1.15), (-.8, 1.2, 1.75), (1.2, 2.95, 1.45), (2.95, 4.5, 1.3), (4.5, 6.05, 1.1)]
crest = leafy(upright([(-a, h + at(-a, 2)) for a, h in leaves(LOBES, .3)], e, lambda y, z: "OliveDeep" if z < at(y, 2) + .4 else "Olive"), 2)
m.grid("Torso", {q: v for q, v in crest.items() if (q[1] + .5) * e > TAIL and not inside((q[1] + .5) * e, (q[2] + .5) * e, .4)}, (e, e, e))
m.grid("Tail", {q: v for q, v in crest.items() if (q[1] + .5) * e <= TAIL and not inside((q[1] + .5) * e, (q[2] + .5) * e, .4)}, (e, e, e))
for front, back, high, lean in [(2.4, .95, 1.25, .72), (.95, -.8, 1.3, .48), (-.8, -2.55, 1.15, .4), (-2.55, -4.1, .95, .4), (-4.1, -5.6, .8, .4)]:
    leaf = leafy(flat(leaves([(0, front - back, high)], .3), e, lambda a, h: "OliveDeep" if h < .4 else "Olive"), 1)
    root = lambda y: Vector((.48 * at(y, 3), y, (at(y, 1) + at(y, 2)) / 2 + .4 * (at(y, 2) - at(y, 1)))); f = frame(root(front), root(back) - root(front), (lean, 0, .85))
    for g in (f, MIRROR @ f): m.grid("Torso" if back > -4.2 else "Tail", leaf, (e, e, .16), g)
