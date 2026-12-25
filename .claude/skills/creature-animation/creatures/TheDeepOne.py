"""The Deep One, a huge round indigo toad with coral antlers and stars on its back. Sheet 08-Unknown-5000m/70-72.png, row 1."""


def KIND(r):
    """A slow, heavy walk. Diagonal legs move together and each foot lifts while it reaches forward. The jaw breathes and the throat below it
    swells a little later. The antlers are one stiff piece with the head."""
    X, Y, Z, limb, hinge = r["X"], r["Y"], r["Z"], r["limb"], r["hinge"]; lift = lambda x: max(0, math.cos(x)) ** 2      # up only while the leg swings forward
    def leg(name, m, late, reach):
        f = limb(name, "Body", -Z, [], bones=2)
        f["bones"][0]["moves"] = [(X, reach, late), (Y, -8 * m, late, lift)]
        f["bones"][1]["moves"] = [(X, -reach * .55, late), (X, -10, late + .25, lift), (Y, 4 * m, late, lift)]              # the foot stays level, then its toes hang as it lifts
        return f
    breath = lambda x: math.sin(x + .4 * math.sin(x))
    return dict(spine=["Head", "Body"], wave=0, turn=(2, 1.5, 1.5), head=[(X, 2, .9), (Y, 1, 2)], lobes=None, seconds=3.2, bob=.12, roll=2.2, rise=(.45, .6, lambda x: .5 + .5 * math.sin(2 * x)),
        fins=[leg("RightFrontLeg", 1, 0, 14), leg("LeftBackLeg", -1, .3, 12), leg("LeftFrontLeg", -1, math.pi, 14), leg("RightBackLeg", 1, math.pi + .3, 12),
              hinge("Antlers", "Head", Y, [(X, 0, 0)]), hinge("Jaw", "Head", Y, [(X, 3.5, .6, breath)]),
              limb("Throat", "Jaw", -Z, [(X, 5, 4, 1.6)], bones=2, lag=.5)])


m = StudModel("TheDeepOne", [("Indigo", "4B2F90", True), ("IndigoDeep", "38246E", True), ("Violet", "6440AC", True), ("Spine", "8A49C8", True), ("SpineDeep", "6A35A4", True), ("Lilac", "CB9CE0", True), ("LilacDeep", "AE80C8", True),
    ("LilacLight", "E6C4F4", False), ("Coral", "FF6B70", True), ("CoralLight", "FF8E8C", True), ("Mint", "45E6CC", False), ("MintLight", "A6FFEA", False), ("Cream", "FCEDCB", False), ("Tan", "D8B88C", False), ("Mouth", "560F3C", False), ("Lid", "120C22", False)], OUT)
c = 1.; s = (c, c, c); S = 12.
Y = lambda px: (365 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (388 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
px_ = lambda y: 365 - y * S
py_ = lambda z: 388 - z * S


def on(table, v): return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])


# drawings are boxes of (width, height), out of 9. Together they make a stepped star or dot
STAR, SPARK, DOT, SQUARE = [(9, 1), (1, 9), (5.4, 2.4), (2.4, 5.4), (3.8, 3.8)], [(9, 1.3), (1.3, 9), (4, 4)], [(9, 5), (5, 9)], [(9, 9)]
def inlay(part, cells, at, out, up, rows, size, name, flip=(False, True), deep=.75):
    """A flat drawing set into the skin like a tile, so it stays whole on a stepped slope. at: near the skin. out: the way it faces."""
    n = Vector(out).normalized(); u = Vector(up); u = (u - n * u.dot(n)).normalized(); a = u.cross(n); at = Vector(at); w = size * (.28 if size > 3 else .62)
    hits = [d.dot(n) for b in cells for q in range(8) for d in [Vector((b[0] + (q & 1), b[1] + (q >> 1 & 1), b[2] + (q >> 2))) * c - at] if abs(d.dot(a)) < w and abs(d.dot(u)) < w and abs(d.dot(n)) < 2.5]
    f = Matrix((a, u, n)).transposed().to_4x4(); f.translation = at + n * ((max(hits) if hits else 0) + .1 - deep)
    for i, (x, y) in enumerate(rows):
        x, y = x * size / 9, y * size / 9; g = f @ Matrix.Translation((-x / 2, -y / 2, 0))
        for left in flip: m.grid(part, {(0, 0, 0): name}, (x, y, deep + i * .02), MIRROR @ g if left else g)


# ---- one big round body. The mouth is cut out of it, and the lilac bowl under the cut is the jaw
TOP = [(175, 256), (184, 240), (202, 222), (235, 203), (270, 194), (315, 189), (400, 194), (440, 206), (490, 234), (530, 268), (560, 306)]
LOW = [(175, 322), (184, 336), (205, 350), (240, 362), (275, 370), (320, 377), (380, 380), (440, 376), (490, 362), (530, 338), (560, 312)]
WIDE = [(175, 30), (182, 44), (195, 62), (215, 80), (240, 93), (275, 101), (330, 105), (380, 106), (430, 98), (475, 76), (510, 48), (560, 14)]
LIP = [(175, 320), (205, 316), (240, 308), (290, 290), (322, 268)]                # top edge of the lower jaw
GUM = [(175, 262), (230, 267), (322, 268)]                                       # bottom edge of the upper jaw
wide = lambda y: on(WIDE, px_(y)) / S
def skin_of(p):
    def inside(x, y, z):
        if not 175 <= px_(y) <= 560: return False
        t, b = Z(on(TOP, px_(y))), Z(on(LOW, px_(y))); h = (t - b) / 2; return (abs(x) / wide(y)) ** p + (abs(z - b - h) / h) ** p <= 1
    return inside
def skin(x, y, z):
    a, b = px_(y), py_(z)
    if a < 322:
        if b > on(LIP, a): return "Bowl"
        if b > on(GUM, a): return "Mouth" if a > 206 and abs(x) < wide(y + 2) - 2.3 else None             # a dark heart, so the teeth stand out from every side
        if b > on(GUM, a) - 11: return "Mouth" if a > 200 and abs(x) < wide(y + 1.6) - 1.5 else "Violet"
        return "Violet" if b < 236 and abs(x) < 3.2 and a < 262 else "Indigo"
    if a < 340 and 262 < b < 330 and abs(x) < wide(y) - 1.3: return "Mouth"
    if b > on([(322, 283), (345, 300), (400, 327), (440, 330), (500, 312), (560, 306)], a): return ("LilacDeep", "Lilac")[b < 352]
    if b < on(TOP, a) + 28 and 6.2 > abs(x) > 4.4 and 330 < a < 500: return "Violet"
    return "IndigoDeep" if b > 292 else "Indigo"
whole = solid(skin_of(2.4), (-9, Y(560), 0), (9, Y(175), 17), c, skin)
bowl = {q: v for q, v in whole.items() if v == "Bowl"}; body = {q: v for q, v in whole.items() if v != "Bowl"}
for q in list(bowl):
    x, y, z = ((n + .5) * c for n in q); a, b = px_(y), py_(z); deep = b - on(LIP, a); inner = abs(x) < wide(min(Y(176), y + 1.7)) - 1.6 and y < Y(176) - 1.4
    if inner and deep < 20: del bowl[q]
    else: bowl[q] = "Mouth" if inner and deep < 36 and b < on(LOW, a) - 30 else ("Lilac", "LilacDeep")[b > 346]
m.part("Head", (0, Y(330), Z(275)))
pat = ["K K K . . . . . . . . .", "K M M K K . . . . . . .", "K M M M M K K . . . . .", "K M M M M M K K K . . .", "K M L L M M K K M K K .", ". K M L M M K K M M M K", ". K M M M M K K M M K K", ". . K K M M K K K K K .", ". . . . K K K K . . . ."]
eyes(m, "Head", body, c, at=(5.6, Y(212), Z(240)), out=(.66, .74, .1), size=3.9, skin="Lid", colors={"K": "Lid", "M": "Mint", "L": "MintLight"}, pattern=pat)
for n in (-2, -1):                                                               # the eye plates need two layers, not four
    cells, e, f = m.parts["Head"][1][n]; m.parts["Head"][1][n] = ({(i, j, k): cells[i, j, 0 if k == 0 else -1] for i, j, z in cells if z == 0 for k in (-1, 0)}, Vector((e.x, e.y, .2)), f @ Matrix.Translation((0, 0, -.1)))
m.grid("Head", body, s)
b = .9                                                                           # heavy brows that slope down to the nose
brow = {(i, j, k): "Violet" for i in range(7) for j in range(2) for k in range(2 if 0 < i < 6 else 1)}
f = frame((3.3, Y(190), Z(236)), (.62, -.72, .33), (-.2, -.1, 1))
for q in (f, MIRROR @ f): m.grid("Head", brow, (b, b, b), q)

# stars and freckles
def on_skin(x, y=None, z=None):
    """The point of the smooth body at this height (or, from above, at this x), and the way the skin faces there."""
    t, b, w = Z(on(TOP, px_(y))), Z(on(LOW, px_(y))), wide(y); h = (t - b) / 2; p = 2.4
    if x is None: x = w * (1 - min(1, abs(z - b - h) / h) ** p) ** (1 / p)
    else: z = b + h + h * (1 - min(1, x / w) ** p) ** (1 / p)
    n = Vector(((x / w) ** (p - 1) / w, 0, max(0, z - b - h) ** (p - 1) / h ** p)).normalized(); n.y = -(wide(y + 1) - wide(y - 1)) / 2 * n.x - (Z(on(TOP, px_(y + 1))) - Z(on(TOP, px_(y - 1)))) / 2 * n.z
    return (x, y, z), n
UP, AHEAD = (0, 0, 1), (0, 1, 0)
for a, b, rows, size in ((404, 238, STAR, 5.2), (352, 236, DOT, 1.6), (322, 254, DOT, 1.4), (364, 268, SQUARE, 1.1), (392, 278, DOT, 1.6), (444, 246, DOT, 1.5), (468, 260, SQUARE, 1.1), (490, 274, SQUARE, .9)): inlay("Head", body, *on_skin(None, Y(a), Z(b)), UP, rows, size, "Cream")
for a, rows, size in ((312, STAR, 6.6), (228, STAR, 4.4)): inlay("Head", body, *on_skin(0, Y(a)), AHEAD, rows, size, "Cream", (False,))
for x, a, rows, size in ((3.9, 400, SPARK, 3.4), (2.9, 356, DOT, 1.5), (2.6, 252, SQUARE, 1.0), (2.4, 212, SQUARE, .9), (3.7, 434, DOT, 1.3)): inlay("Head", body, *on_skin(x, Y(a)), AHEAD, rows, size, "Cream")
inlay("Head", body, (1.2, Y(188), Z(243)), (0, 1, .25), UP, SQUARE, .7, "Lid")

# back spines: a row of diamonds that lean back
SPINES = [P((400, 215), (436, 190), (500, 162), (486, 196), (470, 240)), P((474, 240), (500, 216), (554, 208), (534, 242), (524, 272)), P((522, 276), (540, 254), (586, 262), (564, 286), (552, 304))]
for ridge in SPINES:
    y0, y1 = min(q[0] for q in ridge), max(q[0] for q in ridge); low, high = ridge[-1][1], max(q[1] for q in ridge); mid = y0 * .45 + y1 * .55
    def fin(x, y, z): h = (z - low) / (high - low); return in_polygon((y, z), ridge) and abs(x) <= max(.5, min(2.9, 4.4 * (1 - h)) * (1 - .6 * abs(y - mid) / (y1 - y0) * 2))
    m.grid("Head", {q: v for q, v in solid(fin, (-3, y0, low), (3, y1, high), c, lambda x, y, z: "Spine" if abs(x) < 2 * c else "SpineDeep").items() if q not in body}, s)

# ---- teeth: stepped spikes along the edge of the mouth
def tooth(part, at, out, up, w, h, flip=(False, True)):
    n = Vector(out).normalized(); a = Vector((-n.y, n.x, 0)); f = Matrix((a, n, Vector((0, 0, 1)))).transposed().to_4x4(); f.translation = Vector(at)
    for i in range(3):
        t = w * (1, .62, .28)[i]; d = .8 - .2 * i; low = i * h / 3 - (.4 if i == 0 else 0); high = (i + 1) * h / 3
        box = Matrix.Translation((-t / 2, -d / 2, low if up > 0 else -high))
        for left in flip or (False,): m.grid(part, {(0, 0, 0): "Cream"}, (t, d, high - low), (MIRROR @ f if left else f) @ box)
def rim(inset):
    pts = [Vector((0, Y(175) - inset))] + [Vector((w / S - inset, Y(a) - inset * .5)) for a, w in WIDE if a <= 330]
    def at(d):
        for p, q in zip(pts, pts[1:]):
            if d <= (q - p).length: t = (q - p).normalized(); return p + t * d, (-t.y, t.x) if t.x < 0 else (abs(t.y), abs(t.x))
            d -= (q - p).length
        return pts[-1], (1, 0)
    return at
m.part("Jaw", (0, Y(330), Z(280)))
upper, lower = rim(.75), rim(.85)
for i, (d, h) in enumerate(((1.2, 2.3), (3.7, 2.0), (6.2, 2.6), (8.7, 2.1), (11.2, 1.7))):
    p, n = upper(d); tooth("Head", (p.x, p.y, Z(on(GUM, px_(p.y)))), (*n, 0), -1, 1.85, h)
for i, (d, h) in enumerate(((0, 2.0), (2.45, 2.5), (4.95, 2.1), (7.45, 2.4), (9.95, 1.9))):
    p, n = lower(d); tooth("Jaw", (p.x, p.y, Z(on(LIP, px_(p.y)))), (*n, 0), 1, 1.85, h, (False,) if d == 0 else (False, True))
m.part("Throat", (0, Y(255), Z(306))); m.grid("Throat", bowl, s)

# ---- coral antlers
def sweep(path, e, color):
    cells = {}; pts = [(Vector(p[:3]), p[3]) for p in path]
    for (a, na), (b, nb) in zip(pts, pts[1:]):
        steps = max(2, int((b - a).length / e * 4))
        for t in range(steps + 1):
            t /= steps; n = max(1, round(na + (nb - na) * t)); lo = [round(v / e - n / 2) for v in a.lerp(b, t)]
            for i in range(n):
                for j in range(n):
                    for k in range(n): cells[lo[0] + i, lo[1] + j, lo[2] + k] = color
    return cells
A = lambda *pts: [(x / S, Y(a), Z(b), n) for x, a, b, n in pts]
antler = {}
for color, path in (("Coral", A((42, 286, 228, 3), (54, 316, 204, 3), (70, 350, 190, 3), (84, 392, 186, 3))), ("Coral", A((84, 392, 186, 3), (100, 418, 156, 2))), ("Coral", A((54, 332, 196, 3), (52, 338, 154, 2))), ("Coral", A((80, 372, 188, 2), (116, 384, 192, 2), (138, 388, 182, 2))),
                    ("CoralLight", A((52, 338, 154, 2), (68, 330, 138, 2), (70, 328, 112, 2))), ("CoralLight", A((52, 338, 154, 2), (30, 362, 146, 2), (22, 374, 124, 2))), ("CoralLight", A((138, 388, 182, 2), (154, 394, 160, 2))),
                    ("CoralLight", A((100, 418, 156, 2), (98, 398, 134, 2), (94, 390, 104, 2))), ("CoralLight", A((100, 418, 156, 2), (124, 440, 144, 2), (134, 460, 112, 2)))):
    antler = {**sweep(path, .72, color), **antler}
m.part("Antlers", (0, Y(292), Z(222)))
for cells in (antler, mirrored(antler)): m.grid("Antlers", cells, (.72, .72, .72))

# ---- legs: a round shoulder or thigh, a flat foot and three claws
def leg(name, hip, shoulder, size, foot, spread, spots):
    parts = [ball(foot, (2.9, 3.5, 2.3), c, lambda x, y, z: "Violet" if z > 2.1 else "Indigo", 2.6), ball(shoulder, size, c, lambda x, y, z: "Violet" if z > shoulder[2] + size[2] * .62 else "Indigo" if z > shoulder[2] - size[2] * .45 else "IndigoDeep", 2.05)]
    cells = {q: v for part in parts for q, v in part.items() if q[2] >= 0}
    claw = [((-.8, .8), 0, 1.5, 1.8), ((-.6, .6), 1.0, 2.2, 1.35), ((-.35, .35), 1.7, 2.9, .8)]
    for side, flip in (("Right", False), ("Left", True)):
        n = side + name; put = mirrored if flip else (lambda q: q); m.part(n, ((-1 if flip else 1) * hip[0], *hip[1:])); m.grid(n, put(cells), s)
        for a, b, w in spots:
            v = Vector((0, Y(a) - shoulder[1], Z(b) - shoulder[2])); q = max(0, 1 - (v.y / size[1]) ** 2 - (v.z / size[2]) ** 2) ** .5 * size[0]
            inlay(n, cells, (shoulder[0] + q, Y(a), Z(b)), (q / size[0] ** 2, v.y / size[1] ** 2, v.z / size[2] ** 2), UP, DOT if w > 1.3 else SQUARE, w, "LilacLight", (flip,))
        for turn in spread:
            t = math.radians(turn); d = Vector((math.sin(t), math.cos(t), 0)); at = Vector((foot[0], foot[1], 0)) + Vector((d.x * 2.6, d.y * 3.0, 0))
            g = Matrix((Vector((d.y, -d.x, 0)), d, Vector((0, 0, 1)))).transposed().to_4x4(); g.translation = at
            for (x0, x1), y0, y1, h in claw:
                box = g @ Matrix.Translation((x0, y0 - .3, 0)); m.grid(n, {(0, 0, 0): "Cream" if y1 < 2.5 else "Tan"}, (x1 - x0, y1 - y0 + .3, h), MIRROR @ box if flip else box)
leg("FrontLeg", (7.2, Y(332), Z(296)), (9.3, Y(342), Z(314)), (3.8, 3.7, 4.4), (10.3, Y(318), 1.2), (-32, 4, 40), ((338, 302, 1.9), (318, 310, 1.0), (326, 324, 1.1), (352, 322, .9)))
leg("BackLeg", (6.4, Y(466), Z(292)), (8.4, Y(472), Z(308)), (4.2, 4.6, 4.9), (10.0, Y(450), 1.2), (-32, 4, 40), ((468, 280, 1.7), (446, 294, 1.6), (486, 306, 1.9), (458, 312, 1.0)))
