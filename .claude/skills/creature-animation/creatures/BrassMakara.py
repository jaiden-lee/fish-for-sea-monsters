"""Brass Makara, half crocodile and half elephant, in gold armor, with a fish tail. Sheet 06-Volcanic-Trench-1500m/52-54.png, row 2."""


def KIND(r):
    """The body bends in a soft S and the fish tail trails late. The legs paddle in a diagonal walk, and a curl runs along the
    trunk through three limbs, each growing out of the one before."""
    X, Y, Z, limb, hinge = r["X"], r["Y"], r["Z"], r["limb"], r["hinge"]; lift = lambda x: max(0, math.cos(x)) ** 2      # up only while the leg reaches forward
    def leg(name, parent, m, late, reach):
        f = limb(name, parent, -Z, [], bones=2)
        f["bones"][0]["moves"] = [(X, reach, late), (Y, -8 * m, late, lift)]
        f["bones"][1]["moves"] = [(X, -reach * .4, late + .5), (X, -14, late + .3, lift)]
        return f
    ring = lambda name, m, late: hinge(name, "Face", -Z, [(X, 9, late, math.sin), (Y, 6 * m, late + .9, math.sin)])
    return dict(spine=["Head", "Body", "Spine1", "Spine2", "Tail", "TailTip"], wave=.95, turn=(1.5, 6, 34), lobes=(.5, .75), seconds=2.1, bob=.12, roll=2,
        fins=[dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Head", moves=[(X, 2.5, .8), (Z, 2, 2)])]),
              hinge("Jaw", "Face", Y, [(X, 6, 1, r["feather"])]),
              limb("Trunk", "Face", Y, [(X, 4, 3, .6), (Z, 4, 3, 1.4)], bones=2, lag=.5),
              limb("TrunkRise", "Trunk2", Z, [(X, 6, 2, 1.6), (Y, 4, 3, 2.4)], bones=2, lag=.5),
              limb("TrunkCurl", "TrunkRise2", -Y, [(X, 9, 4, 2.6), (Z, 3, 3, 3.2)], bones=2, lag=.5),
              ring("RightEarring", 1, 1.6), ring("LeftEarring", -1, 1.9), r["ripple"]("DorsalFin", "Body", Z, (2, 6, 11)),
              leg("RightFrontLeg", "Body", 1, 0, 17), leg("LeftBackLeg", "Spine1", -1, .3, 15), leg("LeftFrontLeg", "Body", -1, math.pi, 17), leg("RightBackLeg", "Spine1", 1, math.pi + .3, 15)])


m = StudModel("BrassMakara", [("Green", "1F6354", True), ("GreenDeep", "164C42", True), ("GreenLight", "2E7D69", True), ("Brass", "BC8A32", True), ("BrassDeep", "96691F", True), ("Gold", "F5B530", True), ("GoldDeep", "D8951F", True),
    ("Emerald", "0ACF95", True), ("EmeraldDeep", "0A9C76", True), ("Gem", "5FF0C4", False), ("Cream", "F8DCA6", True), ("CreamDeep", "DBB580", True), ("Mouth", "5E1418", False), ("Lid", "0C2E29", False), ("Eye", "FFD21E", False), ("Tooth", "FFFDF2", False)], OUT)
c = .57; s = (c, c, c); S = 29.5
Y = lambda px: (330 - px) / S            # sheet pixels to studs, side view, on the ground
Z = lambda py: (690 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
px_ = lambda y: 330 - y * S
py_ = lambda z: 690 - z * S


def on(table, v): return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])


def carve(poly, wide, color, power=3.5):
    """A shape cut out along its side view. wide: (y) -> half width. Its top and bottom edges are rounded off."""
    ys, zs = [p[0] for p in poly], [p[1] for p in poly]; w = max(wide(y) for y in ys) + 1
    def span(y):
        hits = [a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0]) for a, b in zip(poly, poly[1:] + poly[:1]) if (a[0] > y) != (b[0] > y)]
        return (min(hits), max(hits)) if hits else (0, 0)
    def inside(x, y, z):
        if not in_polygon((y, z), poly): return False
        a, b = span(y); h = max(.01, (b - a) / 2); return abs(x) <= wide(y) * max(0, 1 - abs((z - a) / h - 1) ** power) ** (1 / power) + .02
    return solid(inside, (-w, min(ys), min(zs)), (w, max(ys), max(zs)), c, color)


def near(p, lines):
    p = Vector(p); best = 99
    for l in lines:
        for a, b in zip(l, l[1:]): a, b = Vector(a), Vector(b); d = b - a; best = min(best, (p - a - d * min(1, max(0, (p - a).dot(d) / d.length_squared))).length)
    return best


# ---- body
ROWS = [(235, 530, 646, 1.85), (290, 519, 652, 2.2), (350, 521, 652, 2.2), (400, 530, 643, 2.0), (450, 545, 630, 1.55), (500, 561, 609, .95), (540, 566, 594, .6)]
def skin(x, y, z):
    a, b = px_(y), py_(z); low = on([(235, 622), (330, 630), (420, 618), (500, 597), (540, 586)], a)
    if b > low: return "CreamDeep" if math.floor(y / c) % 4 == 0 else "Cream"
    if a > 345 and b > low - 16: return "EmeraldDeep"
    return "GreenDeep" if math.floor(y / c) % 4 == 0 else "Green"
torso = hull([(Y(a), Z(b), Z(t), w) for a, t, b, w in ROWS], c, skin, power=2.7)
# five gold plates on the back. Each one hangs down to a point
PLATES = [322, 376, 420, 460, 492, 516, 540]
def plate(a): n = next((i for i in range(6) if a < PLATES[i + 1]), 5); return n, (a - PLATES[n]) / (PLATES[n + 1] - PLATES[n])
def armor_skin(x, y, z):
    a, b = px_(y), py_(z); n, f = plate(a); low = on([(322, 570), (420, 572), (540, 582)], a) + 13 * (1 - abs(2 * f - 1)) - 4
    if a < 322 or b > low: return None
    if b > low - 17: return "Gold"
    return "BrassDeep" if px_(y + c) < PLATES[n] else "Brass"
armor = hull([(Y(a), Z(b), Z(t) + .5, w + .5) for a, t, b, w in ROWS], c, armor_skin, power=2.7)
torso = {**armor, **{b: v for b, v in torso.items()}}
m.part("Torso", (0, 0, 2.5))
GEMS = [(349, 547, .27), (398, 552, .24), (440, 559, .2), (476, 567, .16), (504, 573, .13)]
KITE = ["...G...", "..GGG..", ".GGLGG.", "GGLEEGG", ".GGEGG.", "..GGG..", "...G..."]; KIT = {"G": "Gold", "E": "Emerald", "L": "Gem"}
for a, b, e in GEMS:
    small = e < .18; sticker(m, "Torso", torso, c, (on([(r[0], r[3]) for r in ROWS], a), Y(a), Z(b)), (1, 0, .25), ["..G..", ".GLG.", "GLEEG", ".GEG.", "..G.."] if small else KITE, KIT, e * 1.3 if small else e)
    if not 380 < a < 500: continue
    top = max(q[2] + 1 for q in torso if abs((q[1] + .5) * c - Y(a)) < 2.5 * e and q[0] in (-1, 0)) * c             # and one more along the middle of the back
    wide = ["....G....", "..GGLGG..", "GGGLEEGGG", "..GGEGG..", "....G...."]; q = e * .95
    m.grid("Torso", {(i, j, 0): KIT[ch] for j, row in enumerate(wide) for i, ch in enumerate(row) if ch != "."}, (q, q, .14), Matrix.Translation((-4.5 * q, Y(a) - 2.5 * q, top - .02)))
m.grid("Torso", torso, s)
def thorn(part, x, poly, color="Gold", b=.42, n=2):
    """A flat spike that stands along the body, on both sides."""
    cells = {(i, j, k): color for j in range(-60, 60) for k in range(60) for i in range(n) if in_polygon(((j + .5) * b, (k + .5) * b), poly)}
    for f in (Matrix.Translation((x, 0, 0)), MIRROR @ Matrix.Translation((x, 0, 0))): m.grid(part, cells, (b, b, b), f)
for a, b, h, x in ((378, 522, 34, 1.0), (420, 534, 30, .8), (460, 547, 26, .5), (492, 557, 22, .1)):
    thorn("Torso", x, P((a - 8, b + 10), (a + 4, b - h * .3), (a + 34, b - h), (a + 24, b + 12)))

# ---- dorsal fin
m.part("DorsalFin", (0, Y(320), Z(527)))
m.grid("DorsalFin", upright(P((274, 535), (288, 500), (314, 470), (350, 450), (404, 436), (404, 448), (382, 470), (370, 496), (366, 535)), c, lambda y, z: "Gold" if near((y, z), [P((276, 520), (288, 500), (314, 470), (350, 450), (404, 436))]) < .55 else ("Brass" if int(math.degrees(math.atan2(z - Z(545), y - Y(300))) // 17) % 2 else "GoldDeep")), s)

# ---- head
wide = lambda y: on([(108, .85), (150, 1.2), (190, 1.75), (230, 2.15), (310, 2.1)], px_(y))
def face(x, y, z):
    a, b = px_(y), py_(z)
    if a > 160 and a < 224 and 588 < b < 630: return "Mouth" if a > 176 or b > 604 else "Gold"
    if a < 224 and b > on([(108, 590), (200, 574), (224, 572)], a): return "Gold"
    if a > 224 and b > 590 + max(0, a - 250) * .6: return "CreamDeep" if a > 262 else "Cream"
    if abs(x) < .8 and a < 215: return "BrassDeep" if math.floor(y / c) % 3 == 0 else "Brass"
    return "GreenLight" if b < 535 else "Green"
head = carve(P((112, 570), (150, 561), (166, 545), (200, 530), (262, 515), (308, 519), (308, 645), (262, 640), (224, 632), (224, 625), (178, 625), (178, 592), (112, 605)), wide, face)
m.part("Head", (0, Y(270), Z(580)))
eyes(m, "Head", head, c, at=(1.6, Y(190), Z(563)), out=(.8, .56, .18), size=1.35, skin="Lid", colors={"K": "Lid", "Y": "Eye", "O": "GoldDeep", "I": "Lid"},
     pattern=["K K K . . . . . .", "K Y Y K K K . . .", "K Y Y Y Y K K K .", "K O Y Y I Y Y Y K", ". K O O I O Y K .", ". . K K K K K . ."])
m.grid("Head", head, s)
b = .4
def gold(at, along, up, poly, color="Gold", thick=2, part="Head"):
    f = frame(at, along, up); cells = flat(poly, b, color, thick)
    for q in (f, MIRROR @ f): m.grid(part, cells, (b, b, b), q)
gold((1.15, Y(152), Z(556)), (.36, -1, .3), (0, .3, 1), [(0, -.35), (0, .3), (1.3, .35), (3.0, .35), (3.0, -.2), (1.3, -.2)], lambda u, v: "GoldDeep" if v < 0 else "Gold", 3)      # brow
gold((.95, Y(184), Z(534)), (.3, -1, 0), (.3, 0, 1), [(-.3, -.4), (-.2, .35), (1.0, .65), (1.6, 1.2), (1.75, 2.0), (2.0, 2.9), (2.35, 2.9), (2.5, 1.5), (2.3, .7), (1.8, 0), (.9, -.45)])                         # inner horn
gold((1.8, Y(236), Z(545)), (.62, -.85, 0), (.35, 0, 1), [(-.3, -.5), (-.2, .3), (1.0, .55), (1.5, 1.2), (1.65, 2.0), (1.95, 3.0), (2.3, 3.0), (2.5, 1.5), (2.3, .6), (1.8, -.1), (.9, -.6)])                         # outer horn
SWIRL = [".GGGGG.", "GGDDDGG", "GDGGGDG", "GDGDGDG", "GDGDDDG", "GGDGGGG", ".GGDDD."]                       # the curl on the cheek
curl = {(i, 6 - n, k): {"G": "Gold", "D": "BrassDeep"}[ch] for n, row in enumerate(SWIRL) for i, ch in enumerate(row) if ch != "." for k in range(2)}
f = frame((2.05, Y(222), Z(600)), (0, -1, 0), (-.1, 0, 1)) @ Matrix.Diagonal((1, 1, -1, 1))
for q in (f, MIRROR @ f): m.grid("Head", curl, (.27, .27, .3), q)
def fang(part, x, a, py, up, n=3, b=.28):
    """A stepped tooth on both sides. up: 1 stands on the jaw, -1 hangs from the snout."""
    cells = {(i, j, k * up - (up < 0)): "Tooth" for k in range(n) for i in range(-1, 1 if k < n - 1 else 0) for j in range(-1, 1)}
    for q in (Matrix.Translation((x, Y(a), Z(py))), MIRROR @ Matrix.Translation((x, Y(a), Z(py)))): m.grid(part, cells, (b, b, b), q)
for x, a, py in ((.85, 138, 600), (1.25, 164, 596)): fang("Head", x, a, py, -1)
m.grid("Head", {q: v for q, v in solid(lambda x, y, z: abs(x) < wide(y) - .55 and 122 < px_(y) < 200 and 592 < py_(z) < 640, (-2, Y(200), Z(640)), (2, Y(122), Z(592)), c, "Mouth").items() if q not in head}, s)
jwide = lambda y: on([(84, .7), (105, 1.0), (150, 1.45), (200, 1.95), (252, 2.2)], px_(y))
def jaw_skin(x, y, z):
    a, b = px_(y), py_(z); return "Mouth" if abs(x) < jwide(y) - .5 and b < on([(105, 648), (170, 636), (252, 620)], a) and a > 106 else "CreamDeep" if b > on([(90, 660), (150, 648), (252, 634)], a) else "Cream"
jaw = carve(P((84, 622), (98, 660), (150, 660), (200, 652), (252, 643), (252, 588), (208, 586), (200, 610), (175, 628), (108, 640)), jwide, jaw_skin, 5)
m.part("Jaw", (0, Y(232), Z(606))); m.grid("Jaw", {q: v for q, v in jaw.items() if q not in head}, s)
fang("Jaw", .65, 106, 640, 1); fang("Jaw", 1.25, 136, 636, 1)

# ---- trunk: three pieces, with rings, and gold along the outside of the curl
PATH = [(145, 576, .86), (108, 582, .84), (76, 576, .84), (52, 554, .82), (40, 522, .8), (43, 490, .75), (62, 466, .7), (92, 460, .66), (116, 474, .62), (122, 500, .58), (104, 516, .54)]
Q = [(Vector((Y(a), Z(b))), r) for a, b, r in PATH]
def trunk_skin(x, y, z):
    p = Vector((y, z)); best = (99,); run = 0
    for (u, _), (v, r) in zip(Q, Q[1:]):
        d = v - u; t = min(1, max(0, (p - u).dot(d) / d.length_squared)); n = p - u - d * t
        if n.length < best[0]: best = n.length, run + d.length * t, (d.x * n.y - d.y * n.x) / d.length / r
        run += d.length
    if best[2] > .4: return "GoldDeep" if best[1] / 1.5 % 1 < .34 else "Gold"
    return "BrassDeep" if best[1] / 1.5 % 1 < .34 else "Brass"
for name, i, j in (("Trunk", 0, 3), ("TrunkRise", 3, 6), ("TrunkCurl", 6, 10)):
    pts = [(0, Y(a), Z(b), r) for a, b, r in PATH[i:j + 1]]; m.part(name, pts[0][:3]); m.grid(name, tube(pts, c, trunk_skin), s)

# ---- earrings
e = .28; bead = [(1, "Gold"), (2, "Gold"), (1, "Gold"), (2, "Gem"), (2, "Emerald"), (2, "Emerald"), (1, "Gold"), (2, "Gold"), (1, "GoldDeep")]
both_sides(m, "Earring", (2.8, Y(270), Z(592)), {(i, j, 1 - n): name for n, (w, name) in enumerate(bead) for i in range(-1, 1) for j in range(-w, w)}, (e, e, e), Matrix.Translation((2.8, Y(270), Z(592))))

# ---- legs: thick columns that lean out, with gold swirls and three claws
g = .48
def leg(name, y0, k, x0, bands):
    high = 3.75 * k
    def inside(x, y, z):
        t = z / high; mid = x0 + .75 * (1 - t); return 0 <= t <= 1 and (abs(x - mid) / (1.22 * k * (1 - .15 * t))) ** 3 + (abs(y - y0 + .1 * t) / (1.32 * k * (1.02 - .22 * t ** 3 - .12 * (t < .4)))) ** 3 <= 1
    def skin(x, y, z):
        if x > x0 + .75 * (1 - z / high) + .2 and near((y, z), bands) < .26: return "Gold"
        return "GreenLight" if z > high * .8 else "GreenDeep" if z < 1.0 else "Green"
    cells = solid(inside, (0, y0 - 2, 0), (6, y0 + 2, 4.3), g, skin); claw = {(i, j, k): "Cream" if k or j < 2 else "CreamDeep" for j, h in enumerate((3, 2, 1)) for i in (-1, 0) for k in range(h)}
    for side, flip in (("Right", False), ("Left", True)):
        n = side + name; m.part(n, (x0 * (-1 if flip else 1), y0, 3.3 * k)); m.grid(n, mirrored(cells) if flip else cells, (g, g, g))
        for turn, push in ((-16, 1.0), (28, 1.0), (72, .85)):
            d = Vector((math.sin(math.radians(turn)), math.cos(math.radians(turn)), 0)); at = Vector((x0 + .72, y0 + .02, 0)) + Vector((d.x * 1.0, d.y * 1.05, 0)) * k * push
            q = Matrix((Vector((d.y, -d.x, 0)), d, Vector((0, 0, 1)))).transposed().to_4x4(); q.translation = at - d * .33; m.grid(n, claw, (.4 * k, .44 * k, .38 * k), MIRROR @ q if flip else q)
leg("FrontLeg", Y(334), 1, 2.35, [P((290, 652), (330, 644), (376, 616)), P((290, 618), (330, 608), (376, 590))])
leg("BackLeg", Y(466), .86, 1.75, [P((430, 652), (466, 642), (505, 616))])

# ---- tail fin: two gold-edged halves, green at the root and bright at the tips
EDGE = [P((512, 566), (538, 540), (552, 508), (575, 484), (606, 470), (650, 465)), P((512, 582), (538, 606), (560, 636), (590, 656), (620, 663), (652, 660))]
tail = upright(P((508, 562), (532, 532), (545, 500), (570, 476), (604, 460), (654, 460), (630, 484), (628, 520), (606, 548), (594, 574), (612, 596), (628, 612), (630, 644), (656, 660), (620, 672), (588, 664), (554, 644), (530, 612), (508, 590)), c,
    lambda y, z: "Gold" if near((y, z), EDGE) < .36 else "Emerald" if px_(y) - abs(py_(z) - 574) * .25 > 580 else "EmeraldDeep" if px_(y) - abs(py_(z) - 574) * .25 > 556 else "Green")
m.part("Tail", (0, Y(518), Z(574))); m.grid("Tail", tail, s)
HOOK = [".GGGG...", "GG..GG..", "G....G..", "G..GGG..", "GG......", ".GGGG...", "....GGGG"]
sticker(m, "Tail", tail, c, (c, Y(566), Z(540)), (1, 0, 0), HOOK, {"G": "Gold"}, .3); sticker(m, "Tail", tail, c, (c, Y(566), Z(608)), (1, 0, 0), HOOK[::-1], {"G": "Gold"}, .3)
