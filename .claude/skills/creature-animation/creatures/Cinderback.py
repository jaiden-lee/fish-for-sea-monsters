"""Cinderback, a dark shark with glowing lava cracks and square spots. Sheet 06-Volcanic-Trench-1500m/49-51.png, row 3."""
KIND = "Fish"
m = StudModel("Cinderback", [("Night", "49374F", True), ("NightDeep", "392A42", True), ("NightLight", "5B4562", True), ("Cream", "EBCFB0", True), ("CreamDeep", "D3B08E", True), ("Lava", "FFD010", False), ("Ember", "FE7010", False),
    ("Spot", "FFA51E", True), ("Slit", "24182E", False), ("Mouth", "6E1923", False), ("Tooth", "FFF4E2", False), ("EyeDark", "2A101C", False), ("EyeGlow", "FFD81E", False), ("EyeEdge", "FE7A12", False), ("EyeHot", "FFF6B0", False)], OUT)
c = .7; s = (c, c, c); S = 43
Y = lambda px: (600 - px) / S            # pixels of the side view at double size, to studs
Z = lambda py: (350 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
def on(table, v):                         # read a value between two entries of a table
    return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])
def far(lines, a, b):
    """Distance from a point to the nearest of these lines."""
    best = 99; p = Vector((a, b))
    for l in lines:
        for p0, p1 in zip(l, l[1:]):
            p0 = Vector(p0); d = Vector(p1) - p0; best = min(best, (p - p0 - d * min(1, max(0, (p - p0).dot(d) / (d.length_squared or 1)))).length)
    return best
def crack(d, core=.36, glow=.68): return "Lava" if d < core else "Ember" if d < glow else None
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
                    while n[d] < 6 and all(out.get(at(*((n[0], i) if d == 0 else (i, n[1])))) == name for i in range(n[1 - d])): n[d] += 1
                best.append((n[0] * n[1], *n))
            _, w, h = max(best)
            for i in range(w):
                for j in range(h): del out[at(i, j)]
            box = list(half); box[a] *= w; box[b] *= h
            m.grid(part, {(0, 0, 0): name}, box, (f or Matrix.Identity(4)) @ Matrix.Translation([g[q] * half[q] for q in range(3)]))

# ---- body
TOP = [(100, 304), (125, 288), (150, 278), (200, 264), (300, 236), (400, 210), (550, 192), (700, 200), (800, 225), (900, 252), (1000, 276), (1060, 288)]
LOW = [(100, 372), (125, 410), (150, 440), (200, 466), (300, 486), (400, 496), (550, 497), (700, 464), (800, 436), (900, 404), (1000, 366), (1060, 342)]
WIDE = [(100, 1.1), (125, 1.75), (150, 2.15), (200, 2.7), (300, 3.3), (400, 3.55), (550, 3.55), (700, 3.05), (800, 2.4), (900, 1.65), (1000, 1.05), (1060, .75)]
LIP, CHIN = [(100, 352), (170, 352), (240, 366), (300, 384)], [(100, 434), (300, 434)]       # upper and lower edge of the open mouth
def body_in(x, y, z, shrink=0):
    px = 600 - y * S; top, low = Z(on(TOP, px)) - shrink, Z(on(LOW, px)) + shrink; h = (top - low) / 2; w = on(WIDE, px) - shrink
    return px < 1060 and px >= 100 + shrink * S and (abs(x) / w) ** 2.4 + (abs(z - low - h) / h) ** 2.4 <= 1
def in_mouth(px, z): return px < 300 and Z(on(CHIN, px)) < z < Z(on(LIP, px))
def shape(x, y, z):
    px = 600 - y * S
    if z < Z(on(CHIN, px)) and px < 150: return False                                      # the chin sits behind the nose
    return body_in(x, y, z, .85 if in_mouth(px, z) else 0)
SIDE = [P((345, 288), (440, 266), (520, 270), (572, 310), (628, 310), (664, 268), (732, 276), (790, 312), (850, 296), (960, 314), (1070, 314))]
OVER = [[(0, Y(465)), (0, Y(570))], [(0, Y(465)), (2.6, Y(352))], [(0, Y(560)), (2.6, Y(660))]]
cell = lambda y, z: (math.floor(y / c), math.floor(z / c))
BELLY = [(100, 334), (200, 334), (330, 372), (420, 392), (540, 432), (720, 432), (1060, 348)]
def skin(x, y, z):
    px = 600 - y * S; a = abs(x)
    if in_mouth(px, z): return "Mouth"
    if a > 1.6 or px > 850:
        n = math.floor((px - 398) / (c * S))
        if 0 <= n < 5 and Z(438) < z < Z(322) and a > 2: return "Slit" if n % 2 else "Cream"
    if z < Z(on(BELLY, px)): return "CreamDeep" if z < Z(on(LOW, px)) + 1.2 * c and px > 200 else "Cream"
    return "NightLight" if z > Z(on(TOP, px)) - .9 else "Night"
def lava(x, y, z):
    a = abs(x); px = 600 - y * S; lo, hi = Z(on(LOW, px)), Z(on(TOP, px)); h = (hi - lo) / 2; skin_x = on(WIDE, px) * max(0, 1 - min(1, abs(z - lo - h) / h) ** 2.4) ** (1 / 2.4)
    return crack(min(max(far(SIDE, y, z), abs(a - skin_x) - .5), far(OVER, a, y) if z > Z(275) else 99))
body = solid(shape, (-4, Y(1060), Z(500)), (4, Y(100), Z(185)), c, skin)
head = {b: v for b, v in body.items() if (b[1] + .5) * c > Y(352)}; torso = {b: v for b, v in body.items() if b not in head}
m.part("Head", (0, Y(352), 0)); m.part("Torso", (0, 0, 0))

# teeth: stepped points that hang from the lip and stand on the chin, all the way around
def tooth(x, y, z, wide, long):
    for i in range(3): w = wide * (1 - i / 3); h = long / 3; m.grid("Head", {(0, 0, 0): "Tooth"}, (w, w, abs(h)), Matrix.Translation((x - w / 2, y - w / 2, z + i * h - (abs(h) if h < 0 else 0))))
for x, px in ((.62, 142), (1.7, 148), (2.0, 192), (2.35, 240)):
    for q in (x, -x): tooth(q, Y(px), 0 if px < 230 else -c, .8 if px < 150 else .66, -1.25 if px < 230 else -.85)
for x, px in ((0, 166), (1.15, 166), (1.85, 216), (2.3, 266)):
    for q in {x, -x}: tooth(q, Y(px), -3 * c, .75 if px < 170 else .62, .95)
GLARE = ["D D D . . . . . .", "D E E D D . . . .", "D G G G E D D . .", "D G H H G G E D D", "D E G H H G G E D", ". D E G G G E D .", ". . D D D D D . ."]
eyes(m, "Head", head, c, at=(2.8, Y(262), Z(312)), out=(.82, .56, .1), size=1.75, pattern=GLARE, colors={"D": "EyeDark", "G": "EyeGlow", "E": "EyeEdge", "H": "EyeHot"}, skin="NightDeep")
m.grid("Head", head, s); m.grid("Torso", torso, s)
paint("Head", head, s, lava, solid_=body); paint("Torso", torso, s, lava, solid_=body)
def square(axis, u, v, color, size=1):
    """One flat square spot on the outside of the body, on both halves. axis: 0 on the flank at (y, z), 1 on the front at (x, z), 2 on the back at (x, y)."""
    a, b = [q for q in range(3) if q != axis]; u, v = math.floor(u / c), math.floor(v / c); t = max(q[axis] for q in body if q[a] == u and q[b] == v) + 1
    at = [0, 0, 0]; at[a], at[b], at[axis] = (u + .5) * c, (v + .5) * c, t * c; box = [size * c] * 3; box[axis] = .05; at = [q - w / 2 if k != axis else q for k, (q, w) in enumerate(zip(at, box))]
    for side in (Matrix.Identity(4), MIRROR): m.grid("Head" if at[1] > Y(352) else "Torso", {(0, 0, 0): color}, box, side @ Matrix.Translation(at))
for x, px in ((1.6, 190), (1.6, 262), (.9, 318), (2.2, 330), (1.6, 610), (.9, 690), (1.6, 740), (.9, 800), (.9, 890)): square(2, x, Y(px), "Spot")
for x, py in ((1.0, 282), (.35, 252)): square(1, x, Z(py), "Spot")
for px, py in ((168, 312), (225, 290), (520, 232), (700, 238)): square(0, Y(px), Z(py), "Spot")
for px, py, w in ((600, 372, 1), (656, 345, 1), (686, 385, 1.3), (736, 345, .8), (770, 372, 1), (826, 358, 1), (880, 352, .8), (930, 350, .8)): square(0, Y(px), Z(py), "Cream", w)

# ---- fins
def fin_skin(lines, spots, edge=None):
    at = {cell(*p) for p in spots}
    def color(y, z): return ("Spot" if cell(y, z) in at else "NightLight" if edge and edge(y, z) else "Night")
    return color, lines
def fin(name, pivot, poly, look, half=1):
    color, lines = look if isinstance(look, tuple) else (look, []); m.part(name, pivot); cells = {b: v for b, v in upright(poly, c, color, half).items() if b not in body}
    m.grid(name, cells, s); paint(name, cells, s, lambda x, y, z: crack(far(lines, y, z), .3, .56), solid_={**body, **cells}, axes=(0,))
fin("DorsalFin", (0, Y(660), Z(215)), P((555, 200), (610, 140), (680, 85), (760, 45), (868, 30), (868, 62), (846, 92), (832, 140), (836, 235), (700, 240), (560, 230)),
    fin_skin([P((560, 195), (720, 208)), P((660, 190), (715, 118), (840, 92))], P((672, 122), (770, 62), (770, 152), (800, 196))))
fin("Tail", (0, Y(1020), Z(312)), P((1000, 280), (1060, 215), (1120, 156), (1190, 118), (1226, 118), (1212, 160), (1185, 205), (1150, 260), (1134, 315), (1156, 390), (1186, 440), (1186, 494), (1110, 462), (1060, 400), (1000, 350)),
    fin_skin([P((1000, 312), (1066, 312), (1100, 238), (1180, 204)), P((1066, 312), (1105, 362), (1160, 392))], P((1130, 172), (1122, 286), (1090, 402), (1140, 440))))
fin("BackFin", (0, Y(900), Z(262)), P((875, 255), (920, 215), (987, 194), (968, 235), (968, 290), (890, 290)), fin_skin([], P((940, 242))))
fin("AnalFin", (0, Y(870), Z(400)), P((835, 415), (880, 445), (944, 455), (922, 420), (912, 375), (850, 385)), "NightDeep")
fin("BellyFin", (0, Y(600), Z(480)), P((560, 480), (600, 530), (655, 552), (662, 465)), "NightDeep")
b = .64
WING = [(-.6, -1.7), (-.6, 2.0), (1.4, 2.2), (3.4, 1.8), (5.4, .7), (7.8, -1.6), (5.9, -1.5), (4.6, -1.8), (3.2, -2.3), (1.4, -2.5)]
wing_at = {(math.floor(a / b), math.floor(h / b)) for a, h in ((1.5, -.9), (2.7, -1.2), (3.9, -1.0), (3.6, 1.0), (5.0, .3), (1.8, 1.4))}
def wing(a, h): return ("Spot" if (math.floor(a / b), math.floor(h / b)) in wing_at else "NightDeep" if h < -1.5 and a > 1 else "Night")
root = (2.9, Y(545), Z(425)); f = frame(root, (.76, -.42, -.48), (-.04, .7, -.55)); blades = flat(WING, b, wing); scale = (b, b, .34)
both_sides(m, "Fin", root, blades, scale, f)
vein = lambda a, h, _: crack(far([[(-.4, 1.0), (.9, .8), (2.2, -.1), (3.8, -.2), (5.2, -.7), (6.8, -.9)]], a, h), .32, .58)
paint("RightFin", blades, scale, vein, f, axes=(2,)); paint("LeftFin", blades, scale, vein, MIRROR @ f, axes=(2,))
