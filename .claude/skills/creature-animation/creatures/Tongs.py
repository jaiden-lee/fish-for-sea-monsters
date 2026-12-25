"""Tongs, a dark lava crab with shaggy white arms and burning claws. Sheet 06-Volcanic-Trench-1500m/49-51.png, row 2."""
KIND = "Crab"
m = StudModel("Tongs", [("Night", "4C3B4F", True), ("NightLight", "604D64", True), ("NightDeep", "382A3A", True), ("Fur", "F0DED2", True), ("FurDeep", "D0BAAE", True), ("FurDark", "AE988E", True), ("Lava", "FFD010", False), ("Ember", "FE7010", False),
    ("Flame", "E23C12", True), ("FlameDeep", "A82612", True), ("Fire", "FF7A12", True), ("Tip", "FFC90B", True), ("EyeDark", "1E1018", False), ("EyeGlow", "FFD81E", False), ("EyeEdge", "FE7A12", False), ("EyeHot", "FFF6B0", False)], OUT)
c = .6; s = (c, c, c); S = 47
Y = lambda px: (780 - px) / S            # pixels of the side view at double size, to studs
Z = lambda py: (330 - py) / S
def on(table, v):                         # read a value between two entries of a table
    return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])
def far(lines, a, b):
    """Distance from a point to the nearest of these lines."""
    best = 99; p = Vector((a, b))
    for l in lines:
        for p0, p1 in zip(l, l[1:]):
            p0 = Vector(p0); d = Vector(p1) - p0; best = min(best, (p - p0 - d * min(1, max(0, (p - p0).dot(d) / (d.length_squared or 1)))).length)
    return best
def crack(d, core=.31, glow=.6): return "Lava" if d < core else "Ember" if d < glow else None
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



# ---- shell: a low dome with a sharp rim, over a small dark belly
TOP = [(560, 184), (640, 128), (740, 88), (860, 80), (960, 112), (1040, 180), (1075, 214)]
RIM = [(560, 250), (700, 244), (820, 262), (1000, 262), (1075, 236)]
WIDE = [(560, 2.3), (620, 3.4), (700, 4.3), (800, 4.8), (900, 4.6), (980, 3.6), (1040, 2.0), (1075, 1.0)]
def shell_in(x, y, z):
    px = 780 - y * S; low, top, w = Z(on(RIM, px)), Z(on(TOP, px)), on(WIDE, px)
    if not 560 <= px <= 1075: return False
    if z < low: return low - z < 1.0 and abs(x) < w - 1.1 * (low - z) - .4                     # the rim slopes in underneath
    return (abs(x) / w) ** 2 + ((z - low) / (top - low)) ** 1.35 <= 1
def shell_skin(x, y, z):
    low = Z(on(RIM, 780 - y * S)); return "NightDeep" if z < low else "NightLight" if low + .3 < z < low + 1 or z > Z(130) else "Night"
shell = solid(shell_in, (-5, Y(1075), -2), (5, Y(560), 6), c, shell_skin)
belly = hull([(Y(a), Z(b), Z(250), w) for a, b, w in [(570, 340, 1.8), (640, 368, 2.2), (800, 378, 2.4), (900, 368, 2.1), (980, 330, 1.6)]], c, "NightDeep", power=3)
dome = dict(shell)
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
for poly in (P((655, 130), (735, 36), (752, 36), (762, 140)), P((790, 110), (880, 28), (900, 28), (906, 130)), P((925, 125), (1000, 84), (1022, 84), (1012, 190))):      # the ridge
    for q, name in upright(poly, c, lambda y, z: "NightLight" if z > Z(on(TOP, 780 - y * S)) + .9 else "Night").items(): shell.setdefault(q, name)
for x, px, back in ((4.0, 800, 0), (3.1, 975, 1)):                                                        # points along the rim, aimed out and a little up
    for n, (wide, tall) in enumerate(((4, 2), (4, 2), (3, 2), (2, 1), (1, 1))):
        for b in range(wide):
            for k in range(tall):
                a = math.floor(x / c) + n; q = (math.floor(Y(px) / c) - b - min(3, n // 2 * (1 + back)) + 1, math.floor(Z(232) / c) + n // 2 + k)
                for i in (a, -1 - a): shell.setdefault((i, *q), "NightLight" if n > 2 else "Night")
for n, w in enumerate((2, 2, 1, 1)):                                                                      # the point at the back
    for a in range(-w, w):
        for k in range(2 if n < 2 else 1): shell.setdefault((a, math.floor(Y(1075) / c) - n, math.floor(Z(222) / c) - k + 1), "Night")
torso = {**belly, **shell}

# ---- head: a wedge with a crest and heavy brows, and two mouth plates
rows = [(492, 178, 236, 1.0), (520, 160, 262, 1.9), (590, 142, 296, 2.6), (660, 130, 320, 2.8), (680, 130, 320, 2.7)]
head = hull([(Y(a), Z(b), Z(t), w) for a, t, b, w in rows], c, lambda x, y, z: "NightLight" if z > Z(178) and abs(x) < .7 else "Night" if z > Z(246) else "NightDeep", power=2.7)
j = math.floor(Y(610) / c)
for n, (w, long) in enumerate(((1, 4), (1, 3), (1, 1))):
    for a in range(-w, w):
        for b in range(long): head.setdefault((a, j - b - n, math.floor(Z(140) / c) + n), "NightLight")
f = math.floor(Y(512) / c)
for k, cols in enumerate(((1, 2), (1, 2), (1, 2), (1,), (1,))):
    for a in cols:
        for b in (0, 1) if k < 3 else (0,):
            for q in (a, -1 - a): head[q, f - b, math.floor(Z(276) / c) - k] = "NightLight" if b == 0 and a < 3 else "Night"
torso = {q: v for q, v in torso.items() if q not in head}
GLARE = ["D D D . . . . . .", "D E E D D . . . .", "D G G G E D D . .", "D G H H G G E D D", "D E G H H G G E D", ". D E G G G E D .", ". . D D D D D . ."]
m.part("Head", (0, Y(650), Z(230))); m.part("Torso", (0, 0, 0))
eyes(m, "Head", head, c, at=(1.8, Y(548), Z(212)), out=(.68, .73, 0), size=1.75, pattern=GLARE, colors={"D": "EyeDark", "G": "EyeGlow", "E": "EyeEdge", "H": "EyeHot"}, skin="NightDeep")
m.grid("Head", head, s); m.grid("Torso", torso, s)

# ---- lava: a web of six-sided plates, seen from the top. (side pixel, studs from the middle)
WEB = [[(819, 0), (819, .65), (743, 1.7), (772, 3.3), (765, 4.7)], [(743, 1.7), (650, 1.0), (610, 1.9)], [(772, 3.3), (690, 3.0), (610, 3.3)], [(819, .65), (896, 1.8), (980, 1.4), (1030, 1.9)], [(896, 1.8), (925, 3.0), (915, 4.5)]]
WEB = [[(Y(a), b) for a, b in l] for l in WEB]
def lava(x, y, z): return crack(far(WEB, y, abs(x))) if z > Z(on(RIM, 780 - y * S)) + .3 else None
paint("Torso", {q: v for q, v in dome.items() if q not in head}, s, lava, solid_={**torso, **head}, axes=(2, 0, 1))

# ---- legs with a glowing joint and a hot tip
b = .66
for n, pts in enumerate(([(2.3, Y(750), Z(325), .8), (5.3, Y(730), Z(304), 1.0), (6.7, Y(722), Z(390), .85), (7.1, Y(718), Z(470), .7), (7.1, Y(718), Z(540), .45)],
                         [(2.3, Y(870), Z(325), .8), (5.2, Y(900), Z(304), 1.0), (6.6, Y(925), Z(390), .85), (7.0, Y(935), Z(470), .7), (7.0, Y(938), Z(540), .45)],
                         [(1.9, Y(940), Z(325), .8), (3.8, Y(1060), Z(304), 1.0), (4.6, Y(1112), Z(390), .85), (4.5, Y(1122), Z(470), .7), (4.4, Y(1126), Z(540), .45)]), 1):
    leg = tube(pts, b, lambda x, y, z: "Ember" if Z(412) < z < Z(412) + b or z < Z(512) else "Night" if z > Z(400) else "NightLight" if z > Z(460) else "Night")
    leg = {q: v for q, v in leg.items()}; m.part(f"RightLeg{n}", pts[0][:3]); m.grid(f"RightLeg{n}", leg, (b, b, b)); m.part(f"LeftLeg{n}", (-pts[0][0], *pts[0][1:3])); m.grid(f"LeftLeg{n}", mirrored(leg), (b, b, b))

# ---- arms: rows of thick fur tufts that overlap like a pine cone, pointing at the claw
e = .66; ROOT = Vector((2.7, Y(655), Z(275))); WRIST = Vector((5.1, Y(455), Z(415))); LONG = (WRIST - ROOT).length; ARM = frame(ROOT, WRIST - ROOT, (0, .3, 1))
THICK = [(-.6, .9), (.6, 1.45), (2.5, 1.75), (4.5, 1.95), (LONG, 1.8), (LONG + 1.4, 1.5)]
def tuft(u, v, w):
    """How far along its tuft this spot is, 0 to 1. Neighbors around the arm are half a tuft apart."""
    a = (math.degrees(math.atan2(w, v)) + 30) / 60 % 6; side = abs(a % 1 - .5) * 2; return (u / 2.5 + .5 * (int(a) % 2) + .28 * side) % 1
def fur_in(u, v, w):
    if not -.6 < u < LONG + 1.7: return False
    t = tuft(u, v, w); r = max(abs(v), abs(w), (abs(v) + abs(w)) * .74)
    if u > LONG - .8 and u - LONG + .8 > 2.5 * (1 - tuft(LONG - .8, v, w)): return False      # the last row ends in points
    return r < on(THICK, u) - .2 + .62 * t
def fur_skin(u, v, w): t = tuft(u, v, w); return "FurDark" if t < .15 else "FurDeep" if t < .36 else "Fur"
fur = solid(fur_in, (-1, -3, -3), (LONG + 2, 3, 3), e, fur_skin)
def slab(poly, c, color, half):
    """A flat shape that gets thicker in steps toward its middle, on both faces. color: (along, up) -> name."""
    r = [range(math.floor(min(p[k] for p in poly) / c), math.ceil(max(p[k] for p in poly) / c)) for k in (0, 1)]
    on = {(i, j) for i in r[0] for j in r[1] if in_polygon(((i + .5) * c, (j + .5) * c), poly)}; layer, cells = on, {}
    for h in range(half):
        for i, j in layer:
            for k in (-1 - h, h): cells[i, j, k] = color((i + .5) * c, (j + .5) * c)
        layer = {(i, j) for i, j in layer if all((i + a, j + b) in layer for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    return cells
BIG = [(-1.2, -1.5), (-1.2, 1.2), (1.2, 1.2), (2.0, .4), (3.1, .4), (4.3, 1.1), (5.6, 3.0), (6.2, 3.0), (6.0, 1.2), (5.0, -.5), (3.8, -1.7), (2.4, -2.3), (.6, -2.0)]
SMALL = [(.4, .6), (.7, 2.0), (1.6, 3.0), (2.8, 3.5), (3.9, 3.5), (3.5, 2.7), (2.7, 1.9), (1.7, .9)]
CLAW = frame(WRIST + Vector((.1, -.2, -.1)), (-.05, .84, -.55), (-.85, 0, .5))
def fire(a, b, c_): return lambda u, v: "FlameDeep" if u < a else "Flame" if u + .25 * abs(v) < b else "Fire" if u < c_ else "Tip"
big, small = slab(BIG, e, fire(.6, 2.6, 4.2), 3), slab(SMALL, e, fire(.6, 2.2, 3.1), 2)
for side, k, M in (("Right", 1, Matrix.Identity(4)), ("Left", -1, MIRROR)):
    m.part(side + "Claw", (ROOT.x * k, ROOT.y, ROOT.z)); m.grid(side + "Claw", fur, (e, e, e), M @ ARM); m.grid(side + "Claw", big, (e, e, e * .9), M @ CLAW)
    m.part(side + "Pincer", M @ CLAW @ Vector((.9, 1.0, 0))); m.grid(side + "Pincer", small, (e, e, e * .86), M @ CLAW)
