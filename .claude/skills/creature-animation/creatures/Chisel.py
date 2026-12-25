"""Chisel, a pink goblin shark with a long flat snout, jaws that stick out and glowing slashes on its fins. Sheet 05-The-Abyss-800m/40-42.png, row 1."""
KIND = "Fish"
m = StudModel("Chisel", [("Pink", "F9549F", True), ("PinkLight", "FF74B8", True), ("PinkDeep", "DD3A85", True), ("Fin", "C62C74", True), ("FinDeep", "A51E5E", True), ("Throat", "6E0D39", True),
    ("Cream", "FACBB8", True), ("CreamDeep", "E9AC9A", True), ("Glow", "5CF6FF", True), ("Tooth", "FFF4E2", False), ("Dark", "122A3E", False), ("Cyan", "5CF6FF", False), ("White", "D8FFFF", False), ("Halo", "1F8CA6", False)], OUT)
c = .38; s = (c, c, c); S = 36
Y = lambda px: (335 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (270 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
line = lambda pts, v: next((a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:]) if a[0] <= v <= b[0]), pts[0][1] if v < pts[0][0] else pts[-1][1])
at = lambda b: (335 - (b[1] + .5) * c * S, 270 - (b[2] + .5) * c * S)
def near(p, path):                        # distance from a point to a line of points
    best = 99
    for a, b in zip(path, path[1:]):
        d = (b[0] - a[0], b[1] - a[1]); t = min(1, max(0, ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]) / (d[0] ** 2 + d[1] ** 2))); best = min(best, math.hypot(p[0] - a[0] - d[0] * t, p[1] - a[1] - d[1] * t))
    return best

# ---- body: (pixel along the side view, top, bottom, half width in pixels). The snout and the jaw are two separate wedges.
CORNER, HEAD, TAIL = 232, 285, 528
skull = [(26, 240, 258, 14), (60, 239, 262, 18), (100, 236, 266, 25), (140, 233, 270, 33), (180, 227, 277, 45), (205, 221, 284, 55), (CORNER, 214, 294, 61), (246, 210, 296, 62)]
trunk = [(CORNER, 214, 338, 59), (262, 208, 342, 63), (300, 202, 341, 63), (350, 203, 332, 61), (400, 211, 322, 55), (450, 224, 310, 44), (500, 242, 295, 30), (530, 248, 286, 21), (560, 252, 280, 16)]
lower = [(122, 334, 356, 27), (140, 328, 357, 38), (170, 317, 353, 48), (200, 305, 347, 55), (CORNER, 292, 340, 59), (252, 292, 340, 57)]
BELLY = [(230, 293), (262, 302), (300, 303), (345, 291), (400, 293), (480, 286), (560, 279)]
GILL = {(math.floor(Y(286) / c) - 3 * n - d, k) for n in range(3) for k, d in ((2, 0), (1, 1), (0, 1), (-1, 1), (-2, 0))}
def skin(x, y, z):
    px, py, a = 335 - y * S, 270 - z * S, abs(x) * S; j, k = math.floor(y / c), math.floor(z / c)
    if a > 30 and (j, k) in GILL: return "Throat"
    if py > line(BELLY, px) and px >= CORNER: return "CreamDeep" if py > line([(r[0], r[2]) for r in trunk], px) - 16 else "Cream"
    top = line([(r[0], r[1]) for r in skull[:-2] + trunk], px)
    return "PinkLight" if py < top + 17 and px < 520 else "PinkDeep" if px > CORNER + 20 and py > line(BELLY, px) - 13 or px < CORNER and py > line([(r[0], r[2]) for r in skull], px) - 13 else "Pink"
H = lambda rows, color, power: hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in rows], c, color, power)
body = {**H(skull, skin, 3.2), **H(trunk, skin, 2.6)}
for b in body:                            # the dark roof and back of the mouth
    px, py = at(b); a = abs(b[0] + .5) * c * S
    if px < CORNER + 14 and ((b[0], b[1], b[2] - 1) not in body or px > CORNER) and a < min(line([(r[0], r[3]) for r in skull], px) - 12, 40 if px > CORNER else 99) and 266 < py < 318 and px > 112: body[b] = "Throat"
body.update({b: "Throat" for b in H([(196, 280, 312, 36), (CORNER + 6, 270, 330, 44)], "Throat", 3) if b not in body})
jaw = {b: v for b, v in H(lower, "Cream", 3).items()}
for b in jaw:                             # gums and tongue inside the lip
    a = abs(b[0] + .5) * c * S; px, py = at(b)
    if (b[0], b[1], b[2] + 1) not in jaw: jaw[b] = "Throat" if a < line([(r[0], r[3]) for r in lower], px) - 15 and px > 134 else "Cream"
    elif py > line([(r[0], r[2]) for r in lower], px) - 13: jaw[b] = "CreamDeep"
for px, down in ((366, 1), (405, 1), (446, 0)):      # pale spots on the back, two by two blocks
    j = math.floor(Y(px) / c); top = max(b[2] for b in body if b[1] == j) - down
    for q in (j, j - 1):
        for k in (top, top - 1):
            i = max(b[0] for b in body if b[1:] == (q, k)); body[i, q, k] = body[-1 - i, q, k] = "Cream"
head = {b: v for b, v in body.items() if at(b)[0] < HEAD}; torso = {b: v for b, v in body.items() if HEAD <= at(b)[0]}
jaw = {b: v for b, v in jaw.items() if b not in body}
m.part("Head", (0, Y(HEAD), Z(270))); m.part("Jaw", (0, Y(CORNER + 12), Z(296))); m.part("Torso", (0, 0, 0))

EYE_SLY = ["D D D . . . . . . . .", "D D D D D . . . . . .", "D D D D D D D . . . .", "D D H C C H D D D . .", "D H C W W C H D D D D", "D H C W W C H D D D .", "D D H C C H D D D . .", ". D D D D D D . . . ."]      # back edge first
eyes(m, "Head", head, c, at=(1.6, Y(222), Z(250)), out=(.95, .3, .06), size=1.2, pattern=EYE_SLY, colors={"D": "Dark", "C": "Cyan", "W": "White", "H": "Halo"}, skin="PinkDeep")
for px, r in ((386, 0), (415, 0), (444, 0), (471, 1)):                       # glowing dots along the side
    w = line([(q[0], q[3]) for q in trunk], px)
    sticker(m, "Torso", torso, c, at=(w / S, Y(px), Z(273)), out=(1, -.22, 0), pattern=[". C C .", "C W W C", "C W W C", ". C C ."] if not r else [". C .", "C W C", ". C ."], colors={"C": "Cyan", "W": "White"}, size=.135)
m.grid("Head", head, s); m.grid("Jaw", jaw, s); m.grid("Torso", torso, s)

def tooth(part, x, px, py, up, k=1.):      # square steps down to a point
    z = 0
    for w, h in ((.4, .26), (.28, .24), (.16, .22)):
        m.grid(part, {(0, 0, 0): "Tooth"}, (w * k, w * k, h * k + .02), Matrix.Translation((x - w * k / 2, Y(px) - w * k / 2, Z(py) + up * z)) @ Matrix.Diagonal((1, 1, up, 1))); z += h * k
half = lambda rows, px: line([(r[0], r[3]) for r in rows], px)
for q in (1, -1):
    for px, k in ((106, .9), (131, 1), (157, 1), (184, .9)): tooth("Head", q * (half(skull, px) - 13) / S, px, line([(r[0], r[2]) for r in skull], px) - 3, -1, k)
    for px, k in ((149, 1), (174, .9), (198, .75)): tooth("Jaw", q * (half(lower, px) - 9) / S, px, line([(r[0], r[1]) for r in lower], px) + 6, 1, k)
    tooth("Jaw", q * 13 / S, 128, 330, 1, 1.1)

# ---- fins: a bright front edge, a dark back edge
def fin(name, pivot, poly, lead, trail=()):
    a, b = P(*lead), P(*trail) if trail else None
    m.part(name, pivot); m.grid(name, upright(P(*poly), c, lambda y, z: "Pink" if near((y, z), a) < c * 1.25 else "FinDeep" if b and near((y, z), b) < c * 1.1 else "Fin"), s)
def slash(part, a, b, at_x, q=None, width=.12):
    """A glowing slash from a to b on a fin's flat side: three straight bars, so it's thickest in the middle."""
    a, b = Vector(a), Vector(b); d = b - a; n = round(d.length / width); d.normalize(); w = d.orthogonal() if d.orthogonal().y > 0 else -d.orthogonal()
    f = Matrix(((*[0, 0], 1), (d.x, w.x, 0), (d.y, w.y, 0))).to_4x4(); f.translation = (at_x, a.x, a.y)
    cells = {(i, 0, 0): "Cyan" for i in range(n)}; cells.update({(i, j, 0): "Cyan" for j in (-1, 1) for i in range(round(n * .22), round(n * .8))})
    for g in q or (Matrix.Identity(4), MIRROR): m.grid(part, cells, (width, width, .1), g @ f)
fin("DorsalFin", (0, Y(385), Z(222)), [(332, 206), (372, 160), (410, 144), (464, 130), (446, 170), (434, 228), (432, 240), (345, 240)], [(330, 206), (372, 160), (410, 144), (466, 130)], [(464, 135), (443, 172), (434, 230)])
for a, b in (P((386, 184), (434, 163)), P((382, 206), (430, 185))): slash("DorsalFin", a, b, c - .03)
fin("BackFin", (0, Y(470), Z(245)), [(438, 236), (468, 214), (504, 212), (494, 250), (445, 256)], [(438, 236), (468, 214), (504, 212)])
fin("AnalFin", (0, Y(472), Z(290)), [(444, 300), (468, 328), (500, 332), (490, 285), (446, 285)], [(444, 306), (468, 328)])
fin("BellyFin", (0, Y(300), Z(330)), [(264, 330), (282, 362), (318, 382), (322, 330)], [(264, 336), (284, 364)])
fin("Tail", (0, Y(TAIL), Z(268)), [(520, 254), (560, 226), (598, 203), (648, 186), (630, 236), (598, 272), (600, 300), (616, 344), (570, 324), (545, 300), (520, 284)], [(530, 250), (560, 226), (598, 203), (645, 190)], [(645, 196), (616, 238), (594, 276), (606, 340)])

lead = [(0, 1.0), (1.4, 1.0), (2.7, .35), (3.8, -.9)]
side = flat([(0, -.8), *lead, (3.5, -1.3), (2.3, -.9)], c, lambda a, b: "Pink" if near((a, b), lead) < c * 1.3 else "FinDeep" if b < -.4 else "Fin")
f = frame((1.35, Y(335), Z(313)), (.76, -.47, -.46), (0, .4, 1))
both_sides(m, "Fin", (1.45, Y(335), Z(313)), side, (c, c, .19), f)
turn = Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1)))       # slash() draws on a (y, z) plane, the fin lies on (x, y)
for a, b in (((1.2, .5), (2.6, .0)), ((1.1, -.2), (2.5, -.7))):
    for name, g in (("RightFin", f), ("LeftFin", MIRROR @ f)):
        for w in (.17, -.27): slash(name, a, b, w, q=[g @ turn])
