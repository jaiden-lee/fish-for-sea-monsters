"""Furnace, a red tortoise with a volcano for a shell. Sheet 06-Volcanic-Trench-1500m/52-54.png, row 1."""


def KIND(r):
    """A slow, heavy walk. Diagonal legs move together, each foot lifts while it reaches forward, and the shell never bends."""
    X, Y, Z, limb, hinge = r["X"], r["Y"], r["Z"], r["limb"], r["hinge"]; lift = lambda x: max(0, math.cos(x)) ** 2      # up only while the leg swings forward
    def leg(name, m, late, reach):
        f = limb(name, "Body", -Z, [], bones=2)
        f["bones"][0]["moves"] = [(X, reach, late), (Y, -9 * m, late, lift)]
        f["bones"][1]["moves"] = [(X, -reach * .55, late), (X, -11, late + .25, lift), (Y, 5 * m, late, lift)]              # the foot stays level, then its toes hang as it lifts
        return f
    return dict(spine=["Head", "Body"], wave=0, turn=(1.5, 1.5, 1.5), lobes=None, seconds=2.6, bob=.06, roll=2, rise=(.2, .6, lambda x: .5 + .5 * math.sin(2 * x)),
        fins=[leg("RightFrontLeg", 1, 0, 15), leg("LeftBackLeg", -1, .25, 13), leg("LeftFrontLeg", -1, math.pi, 15), leg("RightBackLeg", 1, math.pi + .25, 13),
              dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Head", moves=[(X, 4, .9, lambda x: math.sin(2 * x)), (Z, 4, 2.2)])]),
              hinge("Jaw", "Face", Y, [(X, 7, 1.2, r["feather"])]),
              limb("Tail", "Body", -Y, [(Z, 8, 6, .8), (X, 3, 2, 1.6)], bones=3, lag=.7)])


m = StudModel("Furnace", [("Red", "C22A2E", True), ("RedDeep", "9A1E26", True), ("RedLight", "DC4038", True), ("Rock", "4A4350", True), ("RockDeep", "393440", True), ("RockLight", "5C5462", True),
    ("Tan", "F1CB98", True), ("TanDeep", "CFA068", True), ("Lava", "FF7A14", True), ("Hot", "FFC81E", True), ("Ember", "7A2226", True), ("Mouth", "4A1018", False),
    ("Rim", "E2491C", True), ("Lid", "5E141C", False), ("Eye", "FFD21E", False), ("EyeDeep", "FF9A14", False)], OUT)
c = .48; s = (c, c, c); S = 27.3
Y = lambda px: (388 - px) / S            # sheet pixels to studs, side view. 0 is the middle of the shell, on the ground
Z = lambda py: (386 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
px_ = lambda y: 388 - y * S
py_ = lambda z: 386 - z * S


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


# ---- shell: a volcano, worked out column by column. at 1 is the edge of the shell
def polar(x, y):
    a = math.atan2(abs(x), y); return a, ((abs(x) / 5.1) ** 2.5 + (abs(y) / 6.2) ** 2.5) ** .4 / (1 + .04 * math.cos(8 * a))
def rim(a): return 3.85 + 2.3 * max(0, math.cos(a)) ** 6 + .38 * math.cos(8 * a)              # the tan edge zigzags, and lifts over the head
ROCKS = [(math.sin(a) * r * 5.1, math.cos(a) * r * 6.2, h) for r, n, off, h in ((.58, 9, .5, .55), (.84, 11, 0, .7)) for a in (math.tau * (i + off) / n for i in range(n))]
CRACKS = [[(1.6, 0), (3.1, 0), (3.9, 1.1), (4.4, 1.3)], [(3.1, 0), (4.2, -1.1)], [(0, 1.8), (0, 3.6), (.9, 4.3)], [(1.6, 1.9), (2.0, 2.6), (1.9, 3.3), (2.9, 4.2)],
          [(1.6, -2.0), (2.0, -2.8), (3.1, -3.2)], [(2.0, -2.8), (1.7, -4.4)]]
def surface(x, y):
    """Height and color of the top of the shell."""
    a, q = polar(x, y); lava = near((abs(x), y), CRACKS)
    if q < .27: return 7.1, "Hot" if q < .19 else "Lava"
    if q < .39: return (7.5, "Hot") if abs(y) < .5 or abs(x) < .5 and y > 0 else (8.05, "Rim")
    high = on([(.39, 7.5), (.5, 6.9), (.62, 6.2), (.76, 5.5), (.9, 4.6), (1, 4.0)], q); high = max(high, rim(a) + .2)
    d = sorted((math.hypot(abs(x) - u, y - v), h) for u, v, h in ROCKS); lump = d[0][1] * (1 - d[0][0] / 1.5)
    if lava < .33: return high - .25, "Hot" if q < .52 else "Lava"
    if q < .55: return high, "Ember"
    return high + lump, "RockDeep" if d[1][0] - d[0][0] < .3 else "RockLight" if lump > .33 else "Rock"
shell = {}
for i in range(-15, 15):
    for j in range(-17, 17):
        x, y = (i + .5) * c, (j + .5) * c; a, q = polar(x, y)
        if q > 1.08: continue
        r = rim(a)
        if q > .89: low, high, name = r - .5, r + .45, "Tan"
        else: (high, name), low = surface(x, y), min(3.4, r - .4)
        if y > 5.2 and abs(x) < .6 + (6.7 - y): high += .35                       # the point over the head
        for k in range(math.floor(low / c + .5), max(math.floor(high / c + .5), math.floor(low / c + .5) + 2)):
            shell[i, j, k] = "Ember" if name == "Rim" and (k + 1.5) * c < high else "TanDeep" if name == "Tan" and (k + .5) * c < r - .2 else "RedDeep" if name != "Tan" and (k + .5) * c < r and (k + 1.5) * c < high else name

# ---- body under the shell
def skin(x, y, z): return ("TanDeep" if math.floor(y / c) % 4 == 0 else "Tan") if z < 2.7 else "RedDeep"
torso = hull([(Y(262), 1.5, 4.6, 2.5), (Y(300), 1.1, 4.4, 3.2), (Y(400), 1.05, 4.4, 3.4), (Y(480), 1.3, 4.3, 3.2), (Y(528), 2.0, 4.1, 2.3)], c, skin, power=3.2)
m.part("Torso", (0, 0, 2.5)); m.grid("Torso", {**torso, **shell}, s)

# ---- head
WIDE = [(96, .5), (108, .85), (125, 1.25), (150, 1.75), (185, 2.1), (225, 2.1), (300, 1.9)]
wide = lambda y: on(WIDE, px_(y))
def face(x, y, z):
    a, b = px_(y), py_(z)
    if a > 216 and abs(x) > 1 and near((y, z), [P((219, 268), (240, 290), (268, 306))]) < .3: return "Lava"
    if a > 160 and 277 < b < 320 and (a < 186 or a < 216 and abs(x) < wide(y) - .55): return "Mouth"
    if a < 216: return "Tan" if b > 247 + (a - 102) * .36 else "RedLight" if b < 238 and abs(x) < 1.1 else "Red"
    if b > 315 + (a - 216) * .2: return "TanDeep" if math.floor(y / c) % 4 == 0 else "Tan"
    return "RedDeep" if b > 296 else "Red"
head = carve(P((97, 275), (100, 256), (106, 246), (125, 236), (150, 228), (182, 226), (228, 239), (300, 252), (300, 350), (262, 345), (214, 330), (214, 318), (170, 318), (170, 277), (158, 277), (150, 285), (143, 274), (122, 267), (117, 280), (111, 297), (99, 297)), wide, face)
m.part("Head", (0, Y(262), Z(290)))
eyes(m, "Head", head, c, at=(1.5, Y(148), Z(255)), out=(.76, .63, .1), size=1.3, skin="Lid", colors={"K": "Lid", "Y": "Eye", "O": "EyeDeep", "I": "Lid"},
     pattern=["K K K . . . . . .", "K Y Y K K K . . .", "K Y Y Y Y K K K .", "K O Y Y I Y Y Y K", ". K O O I O Y K .", ". . K K K K K . ."])
m.grid("Head", head, s)
b = .31; brow = {(i, j, k): "RedLight" for i in range(7) for j in range(2) for k in range(1 if i < 1 else 2)}
f = frame((1.02, Y(122), Z(243)), (.42, -1, .2), (0, .2, 1))
for q in (f, MIRROR @ f): m.grid("Head", brow, (b, b, b), q)
jwide = lambda y: on([(112, .6), (122, .95), (135, 1.4), (150, 1.55), (185, 2.1), (216, 2.1)], px_(y))
def jaw_skin(x, y, z):
    a, b = px_(y), py_(z); return "Mouth" if abs(x) < jwide(y) - .55 and b < 336 - (a - 130) * .3 and a > 130 else "TanDeep" if b > 346 else "Tan"
jaw = carve(P((113, 316), (120, 342), (140, 360), (170, 356), (200, 341), (218, 316), (218, 280), (188, 280), (188, 306), (172, 320), (160, 316), (150, 330), (132, 330), (122, 312)), jwide, jaw_skin, 5)
jaw = {q: v for q, v in jaw.items() if q not in head}
m.part("Jaw", (0, Y(206), Z(302))); m.grid("Jaw", jaw, s)
# ---- legs: thick columns that lean out, with three claws
def leg(name, y0, k, cracks):
    def inside(x, y, z):
        t = z / (3.85 * k); mid = (4.6 - 1.0 * t) * (.96 + .04 * k); lx = 1.55 * k * (1 - .25 * t * t); ly = 1.6 * k * (1.02 - .3 * t ** 3)
        return 0 <= t <= 1 and (abs(x - mid) / lx) ** 3 + (abs(y - y0 - .15 * (1 - t)) / ly) ** 3 <= 1
    def skin(x, y, z):                                                               # lava runs down the outside and across the front
        side, front = x > 4.75 - 1.0 * z / 4.2, y > y0 + .75
        if side and near((y, z), cracks[:1]) < .24 or front and near((x, z), [[(3.9, 3.7), (4.4, 2.8), (5.2, 2.2)]]) < .24: return "Hot"
        if side and near((y, z), cracks[1:]) < .24: return "Lava"
        return "RedLight" if z > 3.0 * k else "Red"
    cells = solid(inside, (0, y0 - 2, 0), (6.5, y0 + 2, 4.3), c, skin)
    claw = {(i, j, k): "Tan" if k or j < 2 else "TanDeep" for j, h in enumerate((3, 3, 2, 1)) for i in ((-1, 0)) for k in range(h)}
    for side, flip in (("Right", False), ("Left", True)):
        n = side + name; m.part(n, (3.3 * (-1 if flip else 1), y0, 3.7 * k)); m.grid(n, mirrored(cells) if flip else cells, s)
        for turn, push in ((-14, 1.0), (28, 1.02), (72, .85)):
            d = Vector((math.sin(math.radians(turn)), math.cos(math.radians(turn)), 0)); at = Vector((4.55, y0 + .1, 0)) + Vector((d.x * 1.3, d.y * 1.35, 0)) * k * push
            g = Matrix((Vector((d.y, -d.x, 0)), d, Vector((0, 0, 1)))).transposed().to_4x4(); g.translation = at - d * .33
            m.grid(n, claw, (.44 * k, .42 * k, .42 * k), MIRROR @ g if flip else g)
leg("FrontLeg", Y(316), 1, [P((346, 290), (334, 318), (302, 352)), P((334, 318), (350, 340))])
leg("BackLeg", Y(483), .93, [P((466, 300), (490, 322), (518, 350)), P((490, 322), (510, 304))])

# ---- tail: three cones
cells = tube([(0, Y(505), Z(322), 1.3), (0, Y(538), Z(318), 1.1)], c, "Red"); cells.update(tube([(0, Y(540), Z(316), 1.0), (0, Y(562), Z(312), .75)], c, "RedDeep")); cells.update(tube([(0, Y(564), Z(311), .75), (0, Y(592), Z(303), .3)], c, "Red"))
m.part("Tail", (0, Y(515), Z(320))); m.grid("Tail", cells, s)
