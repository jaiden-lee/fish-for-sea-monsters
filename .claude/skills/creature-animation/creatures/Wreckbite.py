"""Wreckbite, a ghost shark that wears a pirate wreck. Sheet 09-Secret-and-Forgotten/76-78-Secret.png, row 2."""
S = 78
Y = lambda px: (900 - px) / S            # pixels of the side view at triple size, to studs
Z = lambda py: (520 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
RIBS = [(505, "Body"), (605, "Body"), (717, "Body"), (829, "Spine1"), (941, "Spine1"), (1053, "Spine2")]     # the first two are bone, the rest wood
RAKE = Vector((0, -math.sin(math.radians(11)), math.cos(math.radians(11))))  # the mast leans back a little
YARD = Matrix.Rotation(math.radians(55), 3, RAKE) @ Vector((1, 0, 0))        # the yard is turned, so the sail shows from the side, the front and 3/4
ROLL = YARD * math.cos(math.radians(15)) - RAKE * math.sin(math.radians(15))    # the yard's back end is higher, as in the art


def KIND(r):
    """A shark swim with a stiff wooden middle and a strong tail. Once per loop the sail rolls up and the mast folds down along the back.
    Then it swings up, the sail drops open and billows, and the skull takes one huge bite."""
    X, Y, Z, path, hinge, limb, pair, ripple, feather = (r[k] for k in ("X", "Y", "Z", "path", "hinge", "limb", "pair", "ripple", "feather")); B = 5
    mast = path(B, (.5, 0), (.75, -.07), (1.55, 1.03), (1.8, .97), (2.3, 1), (2.5, 1.05), (3.05, -.13), (3.4, .06), (3.75, -.02), (4.05, 0))
    turn = path(B, (.6, 0), (1.4, 1), (2.45, 1), (3.1, 0))
    furl = path(B, (.3, 0), (1.15, 1), (2.65, 1), (3.3, 0))
    belly = path(B, (0, .35), (.3, .35), (1.0, 0), (2.7, 0), (3.2, .1), (3.55, 1.6), (4.1, .7), (4.5, .9))
    lift = path(B, (2.5, 0), (2.8, -.35), (3.4, 1), (3.55, 1), (3.75, -.45), (4.2, .1), (4.6, 0))
    jaw = path(B, (0, .3), (.7, 0), (1.4, .35), (2.0, .1), (2.75, .55), (3.4, -1.35), (3.55, -1.4), (3.74, 1), (3.95, .8), (4.4, .1))
    flare = path(B, (2.7, 0), (3.45, 1), (3.7, 1), (4.3, 0))
    ribs = [f for i, (_, bone) in enumerate(RIBS) for f in pair(hinge, f"Rib{i + 1}", bone, -Z, [(Y, -7, i * .8, feather), (Y, -11, i * .5, flare)])]
    sail = dict(part="Sail", shape="limb", facing=-Z, wave=math.sin, bones=[dict(name=f"Sail{j + 1}", parent=f"Sail{j}" if j else "Yard", moves=[
        (ROLL, (30, 62, 72, 74, 74)[j], 0, furl), (ROLL, (17, 4, -9, -13, -13)[j], .25 * j, belly), (ROLL, (1, 2, 4, 5, 6)[j], 1.0 * j)]) for j in range(5)])
    return dict(spine=["Head", "Body", "Spine1", "Spine2", "Tail", "TailTip"], beats=B, wave=.95, turn=(5, 6, 36), lobes=(.55, .8), seconds=1.45, bob=.16, roll=3,
        rise=(.8, 0, path(B, (2.5, .5), (2.9, .1), (3.5, 1), (3.8, .35), (4.5, .5))),
        fins=[dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Head", moves=[(X, 21, 0, lift), (X, 1.5, .8)])]),
              hinge("Jaw", "Face", Y, [(X, 17, 0, jaw)]), *ribs,
              hinge("Mast", "Spine1", Z, [(X, 67, 0, mast), (Y, 1.5, .5)]), hinge("Yard", "Mast", Z, [(RAKE, -55, 0, turn), (RAKE, 3, 1.2)]), sail,
              limb("Tatter", "Sail1", -YARD, [(RAKE, 9, 9, 0), (YARD, 4, 4, .8)], bones=3, lag=1.1, delay=.6),
              ripple("DorsalFin", "Body", Z, (5, 13, 22)), ripple("BellyFin", "Spine2", -Z, (10, 20), delay=1.7), *r["paddles"]("Fin", "Body", row=17, twist=22, lift=8, bend=(12, 20)),
              *pair(limb, "Pelvic", "Body", -Z, [(X, 9, 7, .5), (Y, -6, -4, 1.2)], bones=2), *pair(limb, "RearPelvic", "Spine2", -Z, [(X, 8, 7, 1.6), (Y, -6, -5, 2.2)], bones=2)])


m = StudModel("Wreckbite", [("Bone", "F3E8DC", True), ("BoneDeep", "D3C1B2", True), ("Wood", "93602F", True), ("WoodDeep", "6A4122", True), ("WoodLight", "B47C44", True), ("Cyan", "26F0DE", True), ("Teal", "12BDB4", True), ("TealDeep", "077A80", True),
    ("Ghost", "B4FFF3", True), ("Sail", "EFE2CC", True), ("SailDeep", "D2BFA5", True), ("Iron", "6E7C84", True), ("Dark", "06424C", False), ("Glow", "35FFF0", False), ("White", "F2FFFD", False), ("Emblem", "55331F", False)], OUT)
c = .5; s = (c, c, c)
def on(table, v):                         # read a value between two entries of a table
    return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])
def carve(poly, wide, c, color, power=3.5):
    """A shape cut out along its side view. wide: (y) -> half width. Its top and bottom edges are rounded off."""
    ys, zs = [p[0] for p in poly], [p[1] for p in poly]; w = max(wide(y) for y in ys) + 1
    def span(y):
        hits = [a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0]) for a, b in zip(poly, poly[1:] + poly[:1]) if (a[0] > y) != (b[0] > y)]
        return (min(hits), max(hits)) if hits else (0, 0)
    def inside(x, y, z):
        if not in_polygon((y, z), poly): return False
        a, b = span(y); h = max(.01, (b - a) / 2); return abs(x) <= wide(y) * max(0, 1 - abs((z - a) / h - 1) ** power) ** (1 / power) + .02
    return solid(inside, (-w, min(ys), min(zs)), (w, max(ys), max(zs)), c, color)

# ---- the ghost inside: dark water with bright flames between the ribs
TOP = [(440, 372), (520, 366), (650, 372), (800, 392), (950, 432), (1100, 470), (1250, 462), (1420, 452)]
LOW = [(440, 650), (520, 690), (620, 722), (750, 722), (900, 700), (1050, 655), (1200, 605), (1320, 560), (1420, 520)]
WIDE = [(440, 1.6), (520, 2.2), (620, 2.6), (750, 2.8), (900, 2.75), (1050, 2.35), (1200, 1.7), (1300, 1.05), (1420, .6)]
def egg(px, x, z, more=0.):
    top, low, w = Z(on(TOP, px)) + more * .4, Z(on(LOW, px)) - more, on(WIDE, px) + more; h = (top - low) / 2
    return (abs(x) / w) ** 2.4 + (abs(z - low - h) / h) ** 2.4 <= 1
def gap(px): return min(abs(px - a) for a, _ in RIBS)
def ghost(x, y, z):
    px, py = 900 - y * S, 520 - z * S
    if z > Z(on(TOP, px)) - .9 and abs(x) < on(WIDE, px) - .3 and 540 < px < 980: return "Ghost" if gap(px) > 34 and abs(x) > .9 else "TealDeep"
    if px > 1180: return "Teal" if py < 520 else "TealDeep"
    flame = on([(620, 0), (680, 60), (780, 92), (900, 80), (1010, 48), (1100, 0)], px); mid = on([(620, 590), (800, 560), (1100, 545)], px)
    if abs(py - mid) < flame * .62: return "Ghost"
    if abs(py - mid) < flame: return "Cyan"
    return "Teal" if py > on([(440, 610), (620, 680), (900, 660), (1200, 570)], px) else "TealDeep"
torso = solid(lambda x, y, z: egg(900 - y * S, x, z), (-3.4, Y(1440), -4), (3.4, Y(440), 3), c, ghost)

# ---- wood that stays put: rails, keel, stern, cabin, mast foot
RAIL = [(470, 404), (560, 392), (700, 398), (820, 416), (960, 458), (1100, 498), (1330, 490)]
def wood(x, y, z):
    px, py = 900 - y * S, 520 - z * S; a = abs(x); w = on(WIDE, px); d = z - Z(on(RAIL, px))
    if 500 < px < 1330 and -.5 < d < .5 and w - .5 < a < w + .95: return "WoodLight" if d > 0 else "Wood"
    if 1100 < px < 1330 and a < w + .5 and -.5 < d < .5: return "Wood"                              # the back deck
    if 930 < px < 1110 and z > Z(on(TOP, px)) - .4 and d < .5 and a < w: return "WoodLight" if math.floor(a / c) % 2 else "Wood"
    if 700 < px < 1140 and a < .55 and -1.05 < z - Z(on(LOW, px)) < -.05: return "WoodDeep"          # the keel
    if 1105 < px < 1300 and egg(px, x, z, .55) and d < 0 and py < 625: return "WoodDeep" if math.floor(z / c) % 3 == 0 else "Wood"
    return None
for b, v in solid(lambda *p: True, (-4.5, Y(1340), -4), (4.5, Y(480), 3), c, wood).items(): torso[b] = v
def box(x0, x1, y0, y1, z0, z1, color):    # block numbers; both sides of the middle
    for i in range(x0, x1):
        for j in range(y0, y1):
            for k in range(z0, z1): torso[i, j, k] = torso[-1 - i, j, k] = color(i, j, k) if callable(color) else color
bj, bk = math.floor(Y(1300) / c), math.floor(Z(490) / c) + 1                                       # the cabin's back edge, and the deck it stands on
box(0, 3, bj, bj + 6, bk, bk + 3, lambda i, j, k: "WoodDeep" if j in (bj, bj + 5) else "Wood")
box(0, 4, bj - 1, bj + 7, bk + 3, bk + 4, lambda i, j, k: "WoodDeep" if i == 3 else "WoodLight" if (j - bj) % 2 else "Wood")
for j in (bj - 1, bj + 6): box(3, 4, j, j + 1, bk + 4, bk + 6, "WoodDeep")
WINDOW = []
for sx in (1, -1):                          # glowing windows on both sides and at the back
    for j in (bj + 1, bj + 3):
        m_cells = {(0, q, k): "Glow" if 0 < q < 3 and 0 < k < 4 else "WoodDeep" for q in range(4) for k in range(5)}
        x = 3 * c if sx > 0 else -3 * c - .14
        WINDOW.append((m_cells, (.14, .25, .25), Matrix.Translation((x, j * c, bk * c + .15))))
WINDOW += [({(q, 0, k): "Glow" if 0 < q < 3 and 0 < k < 4 else "WoodDeep" for q in range(4) for k in range(5)}, (.25, .14, .25), Matrix.Translation((x, bj * c - .14, bk * c + .15))) for x in (-1.15, .15)]

# ---- the skull
UP = P((45, 402), (52, 462), (100, 482), (200, 488), (290, 508), (350, 536), (400, 512), (470, 500), (436, 446), (470, 392), (520, 352), (470, 322), (300, 342))
SKULL = [(45, .55), (100, 1.05), (200, 1.6), (290, 2.1), (380, 2.4), (520, 2.5)]
def bone(x, y, z):
    px, py = 900 - y * S, 520 - z * S; a = abs(x)
    if px > 400 and a < 1.5 and py > 372: return "TealDeep"
    if px > 440 and 1.0 < a < 1.6 and z > 1.2: return "TealDeep"                                     # notches between the crest's points
    if py > on([(45, 440), (200, 462), (350, 505), (400, 480), (520, 470)], px): return "BoneDeep"
    return "Bone"
head = carve(UP, lambda y: on(SKULL, 900 - y * S), c, bone, power=2.6)
throat = solid(lambda x, y, z: (abs(x) / 1.75) ** 3 + (abs(z - Z(545)) / 1.05) ** 3 <= 1, (-2, Y(500), -3), (2, Y(330), 2), c, lambda x, y, z: "Dark" if 900 - y * S < 440 else "TealDeep")
for b, v in throat.items(): head.setdefault(b, v)
DOWN = P((126, 722), (150, 808), (215, 762), (330, 696), (420, 655), (500, 700), (482, 612), (530, 512), (482, 470), (430, 560), (380, 612), (290, 652), (200, 698))
JAW = [(128, .5), (200, 1.15), (330, 1.9), (430, 2.35), (530, 2.6)]
jaw = carve(DOWN, lambda y: on(JAW, 900 - y * S), c, lambda x, y, z: "BoneDeep" if 520 - z * S > on([(128, 760), (220, 735), (330, 674), (420, 635), (530, 640)], 900 - y * S) else "Bone", power=5)
for b in list(jaw):                         # hollow behind the lip, and open between the two cheek bones
    px = 900 - (b[1] + .5) * c * S; a = abs((b[0] + .5) * c); w = on(JAW, px)
    if px > 400 and a < w - .75: del jaw[b]
    elif 190 < px <= 400 and a < w - .6: jaw[b] = "Dark"
m.part("Head", (0, Y(440), Z(470))); m.part("Jaw", (0, Y(485), Z(530)))
SOCKET = ["D D . . . . . . . .", "D D D D . . . . . .", "D D D D D D . . . .", "D D D G G G D D . .", "D D G W W W G D D .", "D D G W W W G D D D", ". D D G G G D D D .", ". . D D D D D . . ."]
eyes(m, "Head", head, c, at=(1.9, Y(285), Z(425)), out=(.95, .27, .12), size=1.75, pattern=SOCKET, colors={"D": "Dark", "G": "Glow", "W": "White"}, skin="Dark")
def tooth(part, at, wide, long, up, color, steps=4):
    for i in range(steps): w = wide * (1 - i / steps) / 2; m.grid(part, {(0, 0, 0): color}, (2 * w, 2 * w, long / steps + (.25 if i == 0 else 0)), Matrix.Translation((at[0] - w, at[1] - w, at[2] + (i * long / steps - (.25 if i == 0 else 0) if up > 0 else -(i + 1) * long / steps))))
def teeth(part, table, up, color):
    for px, py, x, wide, long in table:
        for sx in ((-1, 1) if x else (1,)): tooth(part, (sx * x, Y(px), Z(py)), wide, long, up, color)
teeth("Head", [(80, 466, .4, .75, 1.0), (146, 480, 1.05, .9, 1.35), (228, 486, 1.55, .9, 1.1), (296, 504, 1.9, .7, .7)], -1, "Ghost")
teeth("Jaw", [(150, 736, .4, .75, 1.0), (204, 712, .95, .9, 1.25), (280, 672, 1.45, .85, 1.0)], 1, "Cyan")
m.grid("Head", head, s); m.grid("Jaw", jaw, s)
m.part("Torso", (0, 0, 0))
for q in WINDOW: m.grid("Torso", *q)

# ---- back bones down the middle, the mast's iron foot, planks and a cannon port
for n in range(6):
    j = math.floor(Y(545 + 58 * n) / c); k = max(b[2] for b in torso if b[1] == j and b[0] == 0)
    for i, w in ((j, 2), (j - 1, 1)):
        for q in range(-w, w): torso[q, i, k + 1] = "Bone" if w == 2 else "BoneDeep"
FOOT = (Y(915), Z(400)); fj, fk = math.floor(FOOT[0] / c), math.floor(FOOT[1] / c)
box(0, 2, fj - 1, fj + 2, fk - 2, fk + 1, "Iron")
for px, py, long in ((560, 372, 4), (735, 372, 3)):       # loose planks along the rail
    j, k = math.floor(Y(px) / c), math.floor(Z(py) / c)
    for q in range(long): x = round(on(WIDE, px + q * 39) / c); box(x, x + 1, j - q, j - q + 1, k, k + 1, "WoodDeep")
m.grid("Torso", torso, s)
for sx in (1, -1):
    ring_ = {(0, q, k): "Dark" if 0 < q < 4 and 0 < k < 4 else "Iron" for q in range(5) for k in range(5) if not (q in (0, 4) and k in (0, 4))}
    pj, pk = math.floor(Y(1215) / c), math.floor(Z(560) / c); px_ = (max(b[0] for b in torso if b[1] in (pj, pj + 1, pj + 2) and b[2] in (pk, pk + 1)) + 1) * c - .3
    m.grid("Torso", ring_, (.45, .28, .28), Matrix.Translation(((px_ if sx > 0 else -px_ - .45), pj * c, pk * c - .3)))

# ---- ribs: each hangs from the rail and creaks open on its own
e = .36
for n, (px, _) in enumerate(RIBS):
    w = on(WIDE, px); top = Z(on(RAIL, px)) - .1; j0 = round(Y(px) / e); low = Z(on(LOW, px))
    def rib(x, y, z): return x > .5 and low - .4 < z < top and egg(px, x, z, .62) and not egg(px, x, z, .02)
    cells = {(i, j0 + q, k): ("Bone" if k * e > low + 1.4 else "BoneDeep") if n < 2 else "WoodLight" if k * e > Z(500) else "Wood" for (i, _, k) in solid(rib, (0, 0, low - 1), (w + 1, e * .9, top), e, "Wood") for q in (-1, 0)}
    if n > 1:                                # a bolt on each wooden rib
        k = round(Z((560, 545, 535, 560)[n - 2]) / e); i = max(b[0] for b in cells if b[2] == k); bolt = {(i + 1, j0 + q, k + t): "Iron" if n % 2 else "Cyan" for q in (-1, 0) for t in (0, 1)}; cells.update(bolt)
    m.part(f"RightRib{n + 1}", (w, j0 * e, top)); m.grid(f"RightRib{n + 1}", cells, (e, e, e)); m.part(f"LeftRib{n + 1}", (-w, j0 * e, top)); m.grid(f"LeftRib{n + 1}", mirrored(cells), (e, e, e))

# ---- mast, yard and sail
BASE = Vector((0, *FOOT)); f = Matrix((Vector((1, 0, 0)), RAKE.cross(Vector((1, 0, 0))), RAKE)).transposed().to_4x4(); f.translation = BASE
m.part("Mast", BASE); m.grid("Mast", {(i, j, k): "WoodDeep" if k % 5 == 0 else "Wood" for i in (-1, 0) for j in (-1, 0) for k in range(-1, 13)}, (.42, .42, .5), f)
m.grid("Mast", {(i, j, 0): "WoodDeep" for i in (-1, 0) for j in (-1, 0)}, (.62, .62, .5), f @ Matrix.Translation((0, 0, 6.5)))
HIGH = BASE + RAKE * 5.2; NORMAL = RAKE.cross(YARD)
g_ = Matrix((YARD, NORMAL, YARD.cross(NORMAL))).transposed().to_4x4(); g_.translation = HIGH + NORMAL * .45    # sail space: x along the yard (front end first), y toward the viewer, z up
tilt = Matrix.Rotation(math.radians(15), 4, "Y")                                                          # the back end is higher, as in the art
m.part("Yard", HIGH); m.grid("Yard", {(i, j, k): "WoodDeep" if i in (-8, 7) else "WoodLight" for i in range(-8, 8) for j in (-1, 0) for k in (0, 1)}, (.47, .24, .24), g_ @ tilt)
CLOTH = ["XXXXXXXXXXXXX", "XXXXXXXXXXXXX", "XXXXXXXXXXXXX", "XXXXXXXXXXXXX", "XXXXXXXXXXXXX", "XXXXXXXXXXXXX", "XXXXXXXXXXXXX", "XXXXXXXXXXXXX", "XXXXXXXXX.XXX", "XX.XXXXXX..XX", "X...XX.XX...X"]      # front edge on the right
cloth = {(i - 6, 0, -1 - n): "SailDeep" if n == 0 or n > 8 else "Sail" for n, row in enumerate(CLOTH) for i, ch in enumerate(row) if ch == "X"}
q = .44; lay = g_ @ tilt @ Matrix.Translation((-.22, -.12, 0))
m.part("Sail", HIGH + NORMAL * .45); m.grid("Sail", cloth, (q, .24, q), lay)
SKULLX = ["....XXXXXX....", "...XXXXXXXX...", "..XXXXXXXXXX..", "..XX..XX..XX..", "..XX..XX..XX..", "..XXXXXXXXXX..", "...XXX..XXX...", "X...XXXXXX...X", "XX..X.XX.X..XX", ".XXX......XXX.", "...XXX..XXX...", ".....XXXX.....", "...XXX..XXX...", ".XXX......XXX.", "XXX........XXX", ".X..........X."]
drawing = {(i - 7, 0, -n): "Emblem" for n, row in enumerate(SKULLX) for i, ch in enumerate(row) if ch == "X"}
for y in (.24, -.05): m.grid("Sail", drawing, (.25, .05, .25), lay @ Matrix.Translation((.22, y, -.6)))
TORN = ["XXXX......", "XXXXXX....", "XX..XXXX..", "XX..XXXXXX", "XXXXXX....", "XXXX.XXX..", ".XX....XXX", "..X......."]
torn = {(-7 - i, 0, -2 - n): "SailDeep" for n, row in enumerate(TORN) for i, ch in enumerate(row) if ch == "X"}
m.part("Tatter", lay @ Vector((-6 * q, .12, -4.5 * q))); m.grid("Tatter", torn, (q, .24, q), lay)

# ---- ragged ghost fins: a bright torn edge around a darker middle
def edged(cells):
    """Colors a flat fin by how far each block is from its edge."""
    a, b = (0, 1) if max(v[2] for v in cells) - min(v[2] for v in cells) < 3 else (1, 2); on_ = {(v[a], v[b]) for v in cells}; deep = {}
    ring_ = on_
    while ring_:
        inner = {(i, j) for i, j in ring_ if all((i + u, j + w) in ring_ for u, w in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
        for t in ring_ - inner: deep[t] = deep.get(t, 0)
        for t in inner: deep[t] = deep.get(t, 0) + 1
        ring_ = inner
    return {v: ("Cyan", "Teal", "TealDeep")[min(2, deep[v[a], v[b]])] for v in cells}
def fin(name, pivot, *polys):
    cells = {}
    for poly in polys: cells.update(upright(poly, c, "Cyan", half=1))
    m.part(name, pivot); m.grid(name, {b: v for b, v in edged(cells).items() if b not in torso}, s)
fin("Tail", (0, Y(1330), Z(495)), P((1310, 432), (1400, 415), (1440, 300), (1540, 195), (1790, 90), (1760, 180), (1690, 250), (1700, 330), (1625, 360), (1640, 430), (1580, 480), (1650, 500), (1630, 570), (1700, 600), (1690, 680), (1760, 790), (1600, 730), (1480, 640), (1410, 550), (1310, 560)),
    P((1310, 445), (1385, 362), (1365, 450)), P((1290, 540), (1395, 600), (1365, 530)))
fin("DorsalFin", (0, Y(600), Z(380)), P((470, 380), (505, 270), (580, 180), (680, 125), (800, 100), (745, 190), (770, 250), (715, 290), (765, 335), (730, 395)))
fin("BellyFin", (0, Y(960), Z(680)), P((900, 670), (930, 740), (1035, 790), (1010, 720), (1020, 650)))
side = edged(flat([(0, -.7), (0, .8), (1.4, 1.25), (3.0, 1.0), (4.6, .3), (6.4, -.9), (4.9, -.95), (4.4, -.75), (3.9, -1.35), (2.9, -1.15), (2.4, -1.5), (1.2, -1.15)], .45, "Cyan"))
both_sides(m, "Fin", (2.0, Y(600), Z(660)), side, (.45, .45, .28), frame((1.9, Y(600), Z(655)), (.62, -.66, -.42), (.15, .5, 1)))
low = edged(flat([(0, -.6), (0, .7), (1.2, .7), (2.7, .1), (1.7, -.4), (1.6, -.8), (.8, -.7)], .45, "Cyan"))
both_sides(m, "Pelvic", (1.2, Y(450), Z(660)), low, (.45, .45, .28), frame((1.1, Y(450), Z(655)), (.35, -.45, -.8), (.2, 1, -.4)))
both_sides(m, "RearPelvic", (1.3, Y(1100), Z(625)), low, (.45, .45, .28), frame((1.2, Y(1100), Z(620)), (.45, -.72, -.5), (.2, .5, -.8)))
