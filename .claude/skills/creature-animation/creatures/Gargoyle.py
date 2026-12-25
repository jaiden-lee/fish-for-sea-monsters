"""Gargoyle, a stone hammerhead shark with turquoise runes and a gold brow. Sheet 03-Sunken-City-150m/25-27.png, row 1."""
KIND = "Fish"
m = StudModel("Gargoyle", [("Stone", "756D90", True), ("StoneDeep", "655D7E", True), ("StoneLight", "8C84A4", True), ("Slab", "B5A3AE", True), ("SlabDeep", "9D8C99", True),
    ("Sand", "E1C8B3", True), ("SandDeep", "CDB29B", True), ("Rune", "01EEE4", False), ("Gold", "FDC61D", True), ("GoldDeep", "EBA915", True),
    ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Mouth", "8E2A36", False), ("Tongue", "E05A55", False), ("Tooth", "FFF1DC", False), ("Lid", "8C84A4", False)], OUT)
c = .3; s = (c, c, c)


def runes(part, cells, axis, lines, width=.27, color="Rune", mirror=True):
    """Draws lines on the outside of `cells` with thin half-size plates that follow the steps. axis: 0 the sides, 1 the front, 2 the top.
    lines: lists of points in the other two directions, for the right side."""
    a, b = [q for q in range(3) if q != axis]; top = {}; e = c / 2; out = {}
    for q in cells:
        if mirror and q[0] < 0: continue
        top[q[a], q[b]] = max(top.get((q[a], q[b]), -999), q[axis])
    for (u, v), t in top.items():
        for i in (2 * u, 2 * u + 1):
            for j in (2 * v, 2 * v + 1):
                p = Vector(((i + .5) * e, (j + .5) * e)); hit = False
                for l in lines:
                    for p0, p1 in zip(l, l[1:]):
                        p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; k = min(1, max(0, (p - p0).dot(d) / (d.length_squared or 1))); w = p - p0 - d * k
                        if max(abs(w.x), abs(w.y)) < width / 2: hit = True
                if hit: cell = [0, 0, 0]; cell[a], cell[b], cell[axis] = i, j, (t + 1) * 6; out[tuple(cell)] = color
    scale = [e, e, e]; scale[axis] = c / 6
    if out: m.grid(part, {**out, **(mirrored(out) if mirror else {})}, scale)


# body. Rows are (y, bottom, top, half width)
rows = [(2.9, -1.4, 1.05, 1.1), (2.2, -1.5, 1.3, 1.3), (1.2, -1.5, 1.5, 1.45), (.2, -1.4, 1.45, 1.4), (-.8, -1.12, 1.25, 1.12), (-1.6, -.75, .95, .8), (-2.4, -.42, .68, .55), (-3.1, -.28, .5, .36)]
def skin(x, y, z):
    if z < -.62 + .16 * max(0, 1.6 - y): return "Sand" if int((y + 9) / .9) % 2 else "SandDeep"
    return "StoneDeep" if any(abs(y - q) < c / 2 for q in (2.55, -.75, -1.95)) else "Stone"
torso = hull(rows, c, skin, power=2.5)
m.part("Head", (0, 2.7, .2)); m.part("Torso", (0, 0, .2))

# head: a wide jaw under a stone hammer
jaw = hull([(4.8, -1.35, .3, 1.35), (4.5, -1.5, .5, 1.5), (3.6, -1.55, .9, 1.5), (2.7, -1.6, 1.05, 1.25)], c, lambda x, y, z: "Sand" if z < -.3 else "Stone", power=3.2)
def hammer(x, y, z):
    x = abs(x)
    if x < 2.1 and 2.9 + .12 * x < y < (5.15 if x < .6 else 4.8) and -.42 < z < .88: return True
    a, b, d = abs(x - 2.5), abs(y - 3.75), abs(z - .3); return a < 1.05 and b < 1.4 and d < 1.1 and a + b < 1.75 and b + d < 1.85 and a + d < 1.6
def hskin(x, y, z):
    if z < (-.28 if abs(x) < 1.5 else -.58): return "Sand"
    return "StoneLight" if abs(x) > 1.5 and (z > 1.1 or abs(x) > 3.0) else "Stone"
ham = solid(hammer, (-3.6, 2.1, -1.2), (3.6, 5.4, 1.8), c, hskin)
head = {**jaw, **ham}; torso = {b: v for b, v in torso.items() if b not in head}
eyes(m, "Head", head, c, at=(2.95, 4.2, .3), out=(.76, .65, .04), size=1.5, skin="Lid")
mouth(m, "Head", jaw, c, z=-.82, size=.13, colors={"R": "Mouth", "T": "Tongue", "W": "Tooth"},
      pattern=["RWWWRRWWWWRRWWWR", "RRWRRRRWWRRRRWRR", "RRRRTTTTTTTTRRRR", ".RWRTTTTTTTTRWR.", "..WWRTWWWWTRWW..", "....WWRWWRWW...."])
m.grid("Head", head, s); m.grid("Torso", torso, s)

# gold brow, then plates down the neck
top = {}
for i, j, k in head: top[i, j] = max(top.get((i, j), -99), k)
brow = {}
for (i, j), k in top.items():
    x, y = abs((i + .5) * c), (j + .5) * c
    if x < .6:
        name = "Gold" if y > 3.9 else "Slab" if y > 3.3 else "StoneLight"
        brow[i, j, k + 1] = name
        if x < .3 and y > 3.9: brow[i, j, k + 2] = "Gold"
    elif .9 < x < 1.8 and 4.2 < y < 4.8: brow[i, j, k + 1] = "Gold"
front = max(j for i, j, k in brow)
for i in (-2, -1, 0, 1):
    for k in (1, 2): brow[i, front + 1, k] = "GoldDeep" if k == 1 else "Gold"
m.grid("Head", {b: v for b, v in brow.items() if b not in head}, s)

# rock plates on the shoulders
big = hull([(y, a - .3, b + .28, w + .28) for y, a, b, w in rows], c, "Slab", power=2.5)
def slab(b):
    x, y, z = abs((b[0] + .5) * c), (b[1] + .5) * c, (b[2] + .5) * c
    for hi, lo, name in ((2.35, .95, "Slab"), (.75, -.45, "Slab"), (-.85, -1.75, "StoneLight")):
        if lo < y < hi and x > .75:
            edge = min(hi - y, y - lo); low = (.45 if name == "Slab" else .1) + (.3 if edge < .3 else 0)
            if z > low: return name if z > low + .3 or name != "Slab" else "SlabDeep"
slabs = {b: slab(b) for b in big if b not in torso and b not in head and slab(b)}
m.grid("Torso", slabs, s)

def fin(name, pivot, poly, color, half=1): m.part(name, pivot); cells = upright(poly, c, color, half); m.grid(name, cells, s); return cells
edge = lambda o, step: rays(o, step, "Stone", "StoneDeep")
tail = fin("Tail", (0, -2.8, .1), [(-2.5, -.2), (-2.5, .45), (-3.2, 1.0), (-4.0, 1.8), (-4.6, 2.3), (-5.4, 2.45), (-5.05, 1.6), (-4.5, .7), (-4.4, 0), (-4.6, -.8), (-5.1, -1.5), (-4.6, -1.6), (-4.0, -1.35), (-3.3, -.7)], edge((-1.6, .1), 15))
m.part("DorsalFin", (0, .6, 1.3)); back = [(2.0, 1.1), (1.5, 1.9), (.8, 2.6), (0, 3.0), (-1.05, 3.15), (-.9, 2.5), (-.6, 1.9), (-.6, 1.1)]
dorsal = {**upright(back, c, lambda y, z: "StoneLight" if z > 2.7 else "Stone"), **upright([(1.75, 1.1), (1.3, 1.65), (-.35, 1.65), (-.4, 1.1)], c, "Stone", 2)}; m.grid("DorsalFin", dorsal, s)
fin("BackFin", (0, -1.7, .8), [(-1.3, .7), (-1.75, 1.35), (-2.35, 1.6), (-2.3, 1.1), (-2.25, .4), (-1.6, .4)], "StoneDeep")
fin("AnalFin", (0, -1.6, -.5), [(-1.1, -.6), (-1.6, -1.25), (-2.3, -1.45), (-2.15, -.9), (-2.1, -.2), (-1.4, -.3)], "StoneDeep")
side = flat([(-.3, -.7), (-.3, .6), (.5, .75), (1.4, .55), (2.3, .1), (3.1, -.6), (2.2, -.5), (1.3, -.55), (.6, -.75)], c, lambda a, b: "StoneLight" if b > .5 - .28 * max(0, a - .6) else "Stone" if b > -.35 else "StoneDeep")
both_sides(m, "Fin", (1.15, 1.7, -.6), side, (c, c, .17), frame((1.1, 1.75, -.55), (.88, -.2, -.5), (.35, -.1, 1)))

# runes
runes("DorsalFin", dorsal, 0, [[(.45, 1.72), (.95, 1.95), (.7, 2.55), (-.32, 2.7), (-.32, 1.95), (.3, 2.02), (.3, 2.33)]], width=.2)
runes("Tail", tail, 0, [[(-3.95, 1.45), (-4.1, 1.05), (-3.55, .75), (-3.95, .15), (-3.65, -.45), (-4.1, -.6)]])
runes("Torso", {b: v for b, v in {**torso}.items() if v != "Sand"}, 0, [[(1.05, .15), (.45, -.45), (-.35, .3), (-.6, -.3), (-.15, -.4)]])
runes("Torso", torso, 2, [[(.45, 1.45), (.85, .75), (.45, 0)]], width=.24)
runes("Head", ham, 2, [[(.75, 3.15), (.9, 3.9), (1.9, 3.75), (2.0, 4.35), (2.95, 4.35), (2.95, 3.15), (2.1, 3.15), (2.1, 3.75), (2.5, 3.75)]], width=.24)
runes("Head", {b: v for b, v in ham.items() if True}, 1, [[(.75, -.22), (.75, .22)], [(.98, .68), (1.12, .38), (1.42, .22), (1.72, .22), (1.72, .6)]], width=.27)
