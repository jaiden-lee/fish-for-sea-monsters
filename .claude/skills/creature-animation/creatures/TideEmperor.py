"""Tide Emperor, a pearl white sea dragon with gold antlers and a flowing turquoise mane. Sheet 08-Unknown-5000m/70-72.png, row 2."""


def KIND(r):
    """The long body bends in an S that grows toward the tail, and diagonal legs paddle together. The face stays stiff. Every lock of the mane, the
    long whiskers and the tail plume are chains that start late and trail in slow waves."""
    X, Y, Z, limb, hinge = r["X"], r["Y"], r["Z"], r["limb"], r["hinge"]
    def leg(name, parent, m, late, reach):
        f = limb(name, parent, -Z, [(X, reach, -3, late), (Y, -5 * m, -2 * m, late + 1.3)], bones=3, lag=.5); return f
    lock = lambda n, late, m=1, parent="Face", k=1.: limb(n, parent, -Y, [(Z, 5 * k * m, 4 * k * m, late), (X, 3 * k, 3 * k, late + .9)], bones=3, lag=.85)
    fins = [limb("ManeTop", "Face", -Y, [(X, 3, 3, 1.4), (Z, 4, 4, .8)], bones=4, lag=.8)]
    for side, m, d in (("Right", 1, 0), ("Left", -1, .35)):
        fins += [lock(side + "ManeHigh", 1.2 + d, m), lock(side + "Mane", 1.7 + d, m), lock(side + "ManeLow", 2.2 + d, m), lock(side + "Plume", .9 + d, 1, "Tail"),
                 limb(side + "Whisker", "Face", X * m, [(Y, 5 * m, 5 * m, 1 + d), (Z, 6 * m, 4 * m, 2 + d)], bones=4, lag=.8)]
    return dict(spine=["Head", "Body", "Spine1", "Spine2", "Spine3", "Spine4", "Tail", "TailTip"], wave=1.15, turn=(4, 15, 30), lobes=None, seconds=2.4, bob=.2, roll=3,
        fins=[dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Head", moves=[(X, 3, .8), (Z, 2, 2)])]),
              hinge("Jaw", "Face", Y, [(X, 6, 1, r["feather"])]), lock("Plume", .7, 1, "Tail"), *fins,
              leg("RightFrontLeg", "Body", 1, 0, 14), leg("LeftBackLeg", "Spine3", -1, .3, 14), leg("LeftFrontLeg", "Body", -1, math.pi, 14), leg("RightBackLeg", "Spine3", 1, math.pi + .3, 14)])


m = StudModel("TideEmperor", [("Pearl", "F8EDE2", True), ("PearlDeep", "DFCCBF", True), ("PearlShade", "C9B2A5", True), ("Gold", "FBC03A", True), ("GoldDeep", "DC962A", True), ("Aqua", "17C2C2", True), ("AquaLight", "4DEBDD", True), ("Teal", "0A8A9E", True),
    ("Cream", "F9DFA6", True), ("Mouth", "5E1230", False), ("Tongue", "C8405F", False), ("White", "FFFDF6", False), ("Lid", "2A1712", False), ("Eye", "FFE01E", False), ("EyeDeep", "FFAA1C", False), ("Line", "F4B02C", False)], OUT)
c = .78; s = (c, c, c); S = 13.5
Y = lambda px: (370 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (686 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
px_ = lambda y: 370 - y * S
py_ = lambda z: 686 - z * S


def on(table, v): return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])


def carve(poly, wide, c, color, power=3.):
    """A shape cut out along its side view. wide: (y) -> half width. Its top and bottom edges are rounded off."""
    ys, zs = [p[0] for p in poly], [p[1] for p in poly]; w = max(wide(y) for y in ys) + 1
    def span(y):
        hits = [a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0]) for a, b in zip(poly, poly[1:] + poly[:1]) if (a[0] > y) != (b[0] > y)]
        return (min(hits), max(hits)) if hits else (0, 0)
    def inside(x, y, z):
        if not in_polygon((y, z), poly): return False
        a, b = span(y); h = max(.01, (b - a) / 2); return abs(x) <= wide(y) * max(0, 1 - abs((z - a) / h - 1) ** power) ** (1 / power) + .02
    return solid(inside, (-w, min(ys), min(zs)), (w, max(ys), max(zs)), c, color)


def near(p, line):
    p = Vector(p); best = 99
    for a, b in zip(line, line[1:]): a, b = Vector(a), Vector(b); d = b - a; best = min(best, (p - a - d * min(1, max(0, (p - a).dot(d) / d.length_squared))).length)
    return best


def key(part, cells, size, at, long, flip):
    """A square gold spiral set into the outside of a leg. at: its middle, on the outside. long: half its height."""
    x = max((i + 1) * size for i, j, k in cells if abs((j + .5) * size - at[1]) < 1.1 and abs((k + .5) * size - at[2]) < 1.1); w = long * .34
    path = [(1.1, -1), (-1, -1), (-1, 1), (1, 1), (1, -.3), (-.1, -.3), (-.1, .35)]
    for n, (p, q) in enumerate(zip(path, path[1:])):
        lo = [min(p[k], q[k]) * long - w / 2 for k in (0, 1)]; hi = [max(p[k], q[k]) * long + w / 2 for k in (0, 1)]
        f = Matrix.Translation((x + .12 - 1.1, at[1] + lo[0], at[2] + lo[1])); m.grid(part, {(0, 0, 0): "Line"}, (1.1 + n % 2 * .02, hi[0] - lo[0], hi[1] - lo[1]), MIRROR @ f if flip else f)


def sweep(path, e, color):
    """Square steps along a path of (x, y, z, blocks thick)."""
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


# ---- body: it rises over the hips and drops to the tail, in gold-rimmed scales
TOP = [(208, 550), (222, 536), (240, 538), (262, 560), (300, 586), (340, 594), (370, 585), (400, 565), (425, 552), (450, 549), (475, 555), (500, 568), (520, 577), (545, 572)]
LOW = [(208, 600), (218, 622), (240, 638), (270, 645), (310, 645), (340, 640), (370, 632), (400, 627), (425, 630), (450, 634), (475, 632), (500, 630), (520, 626), (545, 606)]
WIDE = [(208, 26), (225, 38), (260, 44), (300, 44), (350, 42), (400, 42), (450, 42), (490, 33), (520, 24), (545, 17)]
def around(x, y, z):
    """0 on the middle of the back, 1 on the middle of the belly."""
    a = px_(y); mid = (on(TOP, a) + on(LOW, a)) / 2; h = (on(LOW, a) - on(TOP, a)) / 2; return math.atan2(abs(x) * S / on(WIDE, a), (mid - py_(z)) / h) / math.pi
def scales(x, y, z):
    """The gold rims, counted in blocks: rows of round scales down each side, half a scale apart."""
    a = math.floor(abs(x) / c) + math.floor((Z(on(TOP, px_(y))) - z) / c + .5) - 1; row, q = divmod(a, 4); p = (math.floor(y / c) + 2 * (row % 2)) % 4
    return a >= 0 and around(x, y, z) < .62 and (p == 0 if q in (1, 2) else p == 1)
def skin(x, y, z):
    v = around(x, y, z); a = px_(y)
    if a < 255 and v > .4 or v > .68: return ("PearlShade", "PearlDeep")[math.floor((y - z * .6) / c) % 4 != 0]
    return "Gold" if a > 268 and scales(x, y, z) else "Pearl" if v < .6 else "PearlDeep"
torso = hull([(Y(a), Z(on(LOW, a)), Z(on(TOP, a)), on(WIDE, a) / S) for a in sorted({q[0] for q in TOP + LOW + WIDE})], c, skin, power=2.4)
m.part("Torso", (0, 0, Z(600)))
CREST = P((330, 600), (345, 585), (360, 566), (372, 546), (374, 568), (388, 552), (398, 532), (406, 512), (410, 540), (424, 524), (450, 508), (440, 532), (462, 520), (496, 516), (478, 536), (502, 538), (524, 554), (508, 558), (530, 566), (542, 580), (500, 590), (440, 570), (400, 585), (350, 606))
crest = {q: v for q, v in upright(CREST, c, lambda y, z: ("Teal", "Aqua", "AquaLight")[min(2, max(0, int((on(TOP, px_(y)) - py_(z)) / 11)))]).items() if q not in torso}
m.grid("Torso", torso, s); m.grid("Torso", crest, s)

# ---- head
h = .65; hs = (h, h, h)
hwide = lambda y: on([(136, 15), (146, 21), (168, 24), (182, 30), (205, 38), (250, 38)], px_(y)) / S
def face(x, y, z):
    a, b = px_(y), py_(z)
    if a > 158 and 548 < b < 572 and a < 216 and (a > 196 or abs(x) < hwide(y) - .5): return "Mouth"
    if abs(x) < .6 and b < 520 and a < 215: return "PearlDeep" if a < 180 else "Pearl"
    if b > 541 + (a - 140) * .05 and a < 200: return "PearlDeep"
    return "Pearl" if a < 235 else "Teal"
head = carve(P((136, 547), (138, 536), (150, 529), (166, 530), (178, 517), (196, 501), (225, 495), (258, 505), (262, 575), (205, 580), (200, 553), (160, 553), (148, 559), (138, 554)), hwide, h, face)
heart = solid(lambda x, y, z: 160 < px_(y) < 205 and 546 < py_(z) < on([(160, 578), (205, 562)], px_(y)) and abs(x) < hwide(y) - 1, (-3, Y(205), Z(580)), (3, Y(160), Z(545)), h, "Mouth"); head = {**heart, **head}
m.part("Head", (0, Y(228), Z(560)))
eyes(m, "Head", head, h, at=(2.0, Y(178), Z(527)), out=(.72, .66, .16), size=2.1, skin="Lid", colors={"K": "Lid", "Y": "Eye", "O": "EyeDeep"},
     pattern=["K K K . . . . . . . .", "K Y Y K K K . . . . .", "K Y Y Y Y K K K K . .", "K O Y Y K Y Y Y Y K K", ". K O Y K Y Y Y Y K .", ". K O O K O O K K . .", ". . K K K K K . . . ."])
for n in (-2, -1):                                                               # the eye plates need two layers, not four
    cells, e, f = m.parts["Head"][1][n]; m.parts["Head"][1][n] = ({(i, j, k): cells[i, j, 0 if k == 0 else -1] for i, j, z in cells if z == 0 for k in (-1, 0)}, Vector((e.x, e.y, .2)), f @ Matrix.Translation((0, 0, -.1)))
m.grid("Head", head, hs)
def plate(part, at, along, up, poly, size, color, thick=2):
    f = frame(at, along, up); cells = flat(poly, size, color, thick)
    for q in (f, MIRROR @ f): m.grid(part, cells, (size, size, size), q)
plate("Head", (1.15, Y(160), Z(521)), (.6, -.8, .4), (0, .2, 1), [(0, -.3), (0, .4), (1.6, .8), (3.4, 1.1), (5.4, 1.1), (3.6, .1), (1.5, -.3)], .55, lambda u, v: "Gold" if v < .5 else "Pearl", 2)      # gold brow that ends in a white spike
SPIKE = [(-.4, -1.15), (-.4, 1.15), (1.5, 1.05), (3, .6), (4.9, 0), (2.6, -.6), (1.2, -1.15)]
for at, along, up in (((2.2, Y(205), Z(517)), (.62, -.72, .5), (-.4, 0, 1)), ((2.4, Y(205), Z(537)), (.74, -.72, .08), (0, 0, 1)), ((2.3, Y(206), Z(560)), (.62, -.75, -.36), (0, 0, 1))): plate("Head", at, along, up, SPIKE, .65, lambda u, v: "Pearl" if v > -.3 else "PearlDeep", 1)
for x in (.8, -.8): m.grid("Head", {(0, 0, 0): "Lid"}, (.5, .5, .35), Matrix.Translation((x - .25, Y(143), Z(539))))
def fang(part, x, a, py, up, w, tall):
    for i in range(3):
        t = w * (1, .7, .4)[i]; low = i * tall / 3 - (.3 if i == 0 else 0); high = (i + 1) * tall / 3
        for f in (1, -1): m.grid(part, {(0, 0, 0): "White"}, (t, t, high - low), Matrix.Translation((x * f - t / 2, Y(a) - t / 2, Z(py) + (low if up > 0 else -high))))
fang("Head", .95, 143, 556, -1, .75, 1.7); fang("Head", 1.35, 160, 553, -1, .55, 1.0); fang("Head", 1.55, 174, 553, -1, .55, .9)
jwide = lambda y: on([(150, 14), (165, 20), (185, 25), (212, 34)], px_(y)) / S
def jaw_skin(x, y, z):
    a, b = px_(y), py_(z)
    if a > 158 and abs(x) < jwide(y) - .45 and b < on([(150, 584), (212, 562)], a): return "Tongue" if abs(x) < .8 and a > 164 else "Mouth"
    return "PearlDeep" if b > on([(150, 590), (212, 574)], a) else "Pearl"
jaw = carve(P((150, 574), (149, 590), (156, 596), (170, 594), (205, 580), (216, 574), (214, 556), (200, 556), (184, 568), (165, 577)), jwide, h, jaw_skin, 5)
m.part("Jaw", (0, Y(208), Z(562))); m.grid("Jaw", {q: v for q, v in jaw.items() if q not in head}, hs)
fang("Jaw", .75, 154, 578, 1, .65, 1.2)
m.grid("Jaw", upright(P((151, 592), (155, 606), (162, 622), (171, 606), (181, 616), (187, 602), (202, 606), (204, 584), (170, 588)), h, "PearlDeep"), hs)      # chin beard

# gold antlers
antler = {}
for color, path in (("Gold", A((18, 206, 516, 2), (30, 238, 493, 2), (42, 280, 478, 2), (54, 304, 464, 2))), ("Gold", A((54, 304, 464, 2), (74, 344, 450, 2), (88, 362, 432, 1), (92, 374, 404, 1))),
                    ("Gold", A((54, 304, 464, 2), (48, 304, 440, 2), (40, 318, 424, 1), (36, 326, 398, 1))), ("GoldDeep", A((46, 290, 474, 1), (76, 314, 476, 1), (102, 332, 466, 1), (114, 344, 448, 1))), ("Gold", A((28, 238, 494, 2), (22, 242, 470, 1), (22, 254, 444, 1)))):
    antler = {**sweep(path, .66, color), **antler}
for cells in (antler, mirrored(antler)): m.grid("Head", cells, (.66, .66, .66))

# whiskers
W = sweep(A((18, 144, 551, 1), (34, 124, 560, 1), (54, 108, 580, 1), (80, 100, 574, 1), (106, 94, 556, 1), (130, 92, 556, 1), (142, 92, 574, 1), (142, 94, 592, 1)), .6, "Cream")
for side, cells, f in (("Right", W, 1), ("Left", mirrored(W), -1)): m.part(side + "Whisker", (18 / S * f, Y(144), Z(551))); m.grid(side + "Whisker", cells, (.6, .6, .6))


# ---- mane and plume: every lock is a cut-out flame with light upper edges, dark lower edges and strands
def flame(poly, e, strands=(), thick=2, curl=0):
    """poly: outline in studs, (back along the lock, up). curl: how far the blade bows out sideways, in studs."""
    long = max(q[0] for q in poly)
    on_ = {(i, j) for i in range(-40, 60) for j in range(-40, 40) if in_polygon(((i + .5) * e, (j + .5) * e), poly)}; cells = {}
    for i, j in on_:
        name = "AquaLight" if (i, j + 1) not in on_ else "Teal" if (i, j - 1) not in on_ or strands and near(((i + .5) * e, (j + .5) * e), strands[0]) < e * .6 or len(strands) > 1 and near(((i + .5) * e, (j + .5) * e), strands[1]) < e * .6 else "Aqua"
        bow = round(curl / e * math.sin(4.2 * max(0, i + .5) * e / long))
        for k in range(-1, thick - 1): cells[i, j, k + bow] = name
    return cells
b = .96
Q = lambda x0, y0, pts: [((a - x0) / 11.5, (y0 - q) / 11.5) for a, q in pts]
def lock(name, at, along, up, poly, strands, thick=2, curl=0):
    cells = flame(poly, b, strands, thick, curl); f = frame(at, along, up)
    if at[0]: both_sides(m, name, at, cells, (b, b, b), f)
    else: m.part(name, at); m.grid(name, cells, (b, b, b), f)
def tress(x, y, z):                                                              # the big lock down the middle, with strands
    return "Teal" if z < tress_mid(y) - .7 else "AquaLight" if abs(x) < .7 and z > tress_mid(y) else "Aqua"
CURL = [(0, 236, 520, 2.4), (0, 280, 514, 2.7), (0, 325, 528, 2.2), (0, 365, 522, 1.6), (0, 398, 498, 1.1), (0, 418, 478, .7)]
tress_mid = lambda y: Z(on([(q[1], q[2]) for q in CURL], px_(y)))
m.part("ManeTop", (0, Y(236), Z(512))); m.grid("ManeTop", tube([(x, Y(a), Z(z), w) for x, a, z, w in CURL], b, tress), (b, b, b))
HIGH = Q(225, 516, [(214, 500), (240, 490), (272, 488), (296, 494), (322, 480), (352, 478), (334, 494), (330, 504), (352, 500), (376, 482), (412, 476), (392, 492), (376, 512), (396, 508), (424, 500), (404, 520), (372, 538), (336, 540), (300, 534), (262, 540), (214, 536)])
MID = Q(225, 540, [(214, 520), (244, 522), (272, 530), (300, 518), (328, 516), (308, 532), (306, 544), (334, 546), (362, 566), (336, 562), (330, 566), (340, 580), (352, 596), (318, 586), (290, 566), (258, 560), (214, 562)])
DOWN = Q(225, 562, [(214, 542), (246, 546), (276, 558), (300, 556), (324, 566), (304, 570), (300, 576), (322, 588), (336, 612), (310, 602), (296, 600), (290, 610), (276, 596), (250, 584), (214, 582)])
lock("ManeHigh", (2.0, Y(232), Z(512)), (.4, -1, .14), (-.35, 0, 1), HIGH, (Q(225, 516, [(214, 518), (270, 510), (320, 518), (372, 502)]), Q(225, 516, [(262, 530), (320, 530), (380, 522)])), 2, 1.5)
lock("Mane", (2.5, Y(230), Z(536)), (.66, -.9, 0), (-.1, 0, 1), MID, (Q(225, 540, [(214, 540), (270, 542), (330, 560)]),), 2, 1.4)
lock("ManeLow", (2.3, Y(226), Z(560)), (.8, -.62, -.3), (.1, 0, 1), DOWN, (Q(225, 562, [(214, 562), (260, 566), (310, 594)]),), 2, 1.4)

# ---- tail: a pearl tip that curls up into the plume
tail = tube([(0, Y(528), Z(602), 1.75), (0, Y(546), Z(588), 1.5), (0, Y(556), Z(566), 1.15), (0, Y(562), Z(548), .8), (0, Y(576), Z(534), .45)], c, lambda x, y, z: "PearlDeep" if py_(z) > 604 or px_(y) > 556 + (py_(z) - 566) * -.1 and abs(x) > .8 else "Pearl")
m.part("Tail", (0, Y(524), Z(600))); m.grid("Tail", {q: v for q, v in tail.items() if q not in torso}, s)
PLUME = [(-1.5, -1.6), (-1.2, 1.2), (-.2, 3.4), (.6, 4.8), (.9, 3.4), (2.2, 4.6), (3.6, 6.4), (3.7, 4.6), (5.2, 4.8), (7.4, 6.4), (6.9, 4.4), (8.6, 3.6), (11, 3.8), (12.8, 5), (12, 2.6), (10.2, 1.2), (12.4, .6), (14.2, -.6), (11.6, -1.4), (9, -1.2), (9.6, -2.8), (7, -2.4), (5, -1.6), (5, -3.2), (2.8, -2.4), (.6, -2.2)]
lock("Plume", (0, Y(550), Z(576)), (0, -.72, .7), (0, .7, .72), PLUME, ([(0, 0), (4, 1.4), (9.5, 2.2)], [(1, -1), (5, 0), (11, -.4)]))
FAN = [(-1, -1), (-1, .8), (1.4, 1.8), (3.2, 4.0), (3.4, 2.4), (5.2, 3.6), (6.8, 5.4), (6.8, 3.4), (8.6, 3.8), (11.4, 5.4), (10.6, 3), (9, 1.6), (11, .8), (12.6, -.8), (9, -1), (6, -.6), (3, -1.4)]
lock("Plume", (.5, Y(552), Z(578)), (.3, -1, .3), (.75, .2, .62), FAN, ([(0, 0), (4, .8), (9, 2.4)],), 2, -1.5)


# ---- legs
g_ = 1.
def leg(name, path, paw, swirl, claws):
    cells = tube([(x / S, Y(a), Z(z), w) for x, a, z, w in path], g_, lambda x, y, z: "Pearl" if z > Z(path[1][2] + 12) and x > path[0][0] / S - .3 else "PearlDeep")
    cells.update(ball((paw[0] / S, Y(paw[1]), 1.05), (1.9, 2.2, 1.2), g_, "Pearl", 2.8)); cells = {q: v for q, v in cells.items() if q[2] >= 0}
    claw = [((-.42, .42), -.4, .7, .5, 1.5), ((-.36, .36), .5, 1.4, .2, 1.15), ((-.24, .24), 1.2, 1.95, 0, .7)]
    for side, left in (("Right", False), ("Left", True)):
        n = side + name; put = mirrored if left else (lambda q: q); m.part(n, ((-1 if left else 1) * path[0][0] / S, Y(path[0][1]), Z(path[0][2]))); m.grid(n, put(cells), (g_, g_, g_))
        key(n, cells, g_, (0, Y(swirl[0]), Z(swirl[1])), swirl[2], left)
        for turn in claws:
            t = math.radians(turn); d = Vector((math.sin(t), math.cos(t), 0)); g = Matrix((Vector((d.y, -d.x, 0)), d, Vector((0, 0, 1)))).transposed().to_4x4(); g.translation = Vector((paw[0] / S, Y(paw[1]), 0)) + Vector((d.x * 1.7, d.y * 1.9, 0))
            for (x0, x1), y0, y1, z0, z1 in claw: box = g @ Matrix.Translation((x0, y0, z0)); m.grid(n, {(0, 0, 0): "Gold" if y1 < 1.9 else "GoldDeep"}, (x1 - x0, y1 - y0, z1 - z0), MIRROR @ box if left else box)
leg("FrontLeg", [(40, 298, 612, 1.7), (58, 308, 614, 1.8), (70, 334, 632, 1.4), (74, 312, 652, 1.15), (76, 296, 666, 1.1)], (78, 286), (306, 608, 1.15), (-38, -12, 14, 42))
leg("BackLeg", [(38, 450, 610, 2.1), (56, 450, 614, 2.2), (66, 484, 632, 1.5), (72, 492, 650, 1.1), (74, 480, 666, 1.1)], (76, 470), (450, 609, 1.4), (-38, -12, 14, 42))

# the head is a quarter bigger than on the sheet, so the face reads from far away
tidy(m)                                                                          # before the parts are scaled, so it still finds shared blocks
K, H = 1.25, Vector((0, Y(236), Z(572)))
for name, (at, grids) in m.parts.items():
    big = name in ("Head", "Jaw", "RightWhisker", "LeftWhisker")
    if not big and "Mane" not in name: continue
    new = H + (at - H) * K; move = Matrix.Translation(H) @ Matrix.Diagonal((K, K, K, 1)) @ Matrix.Translation(-H) if big else Matrix.Translation(new - at)
    m.parts[name] = (new, [(cells, scale, move @ f) for cells, scale, f in grids])
G = .84                                                                          # and everything a bit smaller, so Endless stays the longest
for name, (at, grids) in m.parts.items(): m.parts[name] = (at * G, [(cells, scale, Matrix.Diagonal((G, G, G, 1)) @ f) for cells, scale, f in grids])
