"""Last Cast, the rarest catch of all: a black dragon with a skull mask, an eclipse behind its horns and a fish hook on its chain tail.
Sheet 09-Secret-and-Forgotten/85-87-Forgotten.png, row 3."""
# ---- the cast: plain numbers, so its shape can be tried without Blender
BEATS = 4
# which way each piece points, from the shoulders to the hook, in degrees: 0 is straight back, 90 is up, 180 is forward over the back, 270 hangs down again
SPINE = 7
RESTING = [0] * SPINE + [50, 62, 72, 78, 74, 62, 44, 20, -6, -30, -50, -64, -75, -83, -88, -90]
WOUND = [2, 4, 9, 20, 40, 62, 82, 86, 82, 74, 62, 46, 28, 10, -8, -26, -42, -56, -67, -76, -82, -86, -88]
THROWN = [6, 17, 32, 56, 88, 112, 130, 138, 143, 148, 152, 157, 162, 167, 172, 177, 183, 189, 197, 211, 234, 258, 270]
N = len(RESTING)
def ease(t): t = min(1, max(0, t)); return t * t * t * (t * (6 * t - 15) + 10)
def stops(t, *s):
    """Eases from stop to stop: (beat, value). Before the first and after the last it holds still."""
    if t <= s[0][0]: return s[0][1]
    for (a, v), (b, w) in zip(s, s[1:]):
        if t <= b: return v + (w - v) * ease((t - a) / (b - a))
    return s[-1][1]
def lift(k, t):
    """How far piece k has turned up from its rest, in degrees. Every piece starts a little later than the one before it."""
    if k < 0: return 0
    f = k / (N - 1); w, c = WOUND[k] - RESTING[k], THROWN[k] - RESTING[k]; t = t % BEATS
    if t < .4: t += BEATS
    out = stops(t, (.95 + .15 * f, 0), (1.8 + .15 * f, w), (1.88 + .2 * f, w), (2.36 + .36 * f, c), (3.2 + .1 * f, c), (4.1 + .28 * f, 0))
    since = t - (2.36 + .36 * f)                                       # after the throw the chain swings on, less and less
    if since > 0: out += 8 * f * math.sin(since * 9) * math.exp(-since * 3.2) * ease(since * 5) * (1 - ease((t - 3.6) / .6))
    return out + (1 + 3 * f) * math.sin(math.tau * t - 1.2 - .42 * k)
def sway(k, t):
    """The slow serpent wave from side to side. It calms down during the throw."""
    if k < 0: return 0
    return (2.5 + 15 * (k / (N - 1)) ** .8) * math.sin(math.tau * t - .52 * min(k, 7) - .3 * max(0, k - 7)) * (1 - .8 * stops(t % BEATS, (.9, 0), (1.7, 1), (3.0, 1), (3.9, 0)))
def pay(k, t):
    """The line pays out during the throw: how far piece k slides away from the one before it, 0 to 1. The reel pulls it back in."""
    f = k / (N - 1); return stops(t % BEATS, (2.1 + .1 * f, 0), (2.5 + .25 * f, 1), (3.2, 1), (3.8, 0))
# ---- end of the cast


def KIND(r):
    """A slow serpent whose tail is a fishing rod. Once per loop it winds its tail up over its back and throws the hook over its own head, roars with
    its wings wide open while the hook dangles, and reels it back in. The corona never stops turning."""
    X, Y, Z, hinge, limb = r["X"], r["Y"], r["Z"], r["hinge"], r["limb"]
    def when(f): g = lambda x: f(x / math.tau % BEATS); g.steady = True; return g
    def follow(k): return [(X, 1, 0, when(lambda t: lift(k - 1, t))), (Z, 1, 0, when(lambda t: sway(k, t) - sway(k - 1, t))), (X, -1, 0, when(lambda t: lift(k, t)))]
    def chain(part, parent, facing, names, moves): return dict(part=part, shape="limb", facing=facing, wave=math.sin, bones=[dict(name=n, parent=names[j - 1] if j else parent, moves=moves(j)) for j, n in enumerate(names)])
    act = lambda late, *s: when(lambda t: stops((t - late) % BEATS, *s))
    lunge = act(0, (.95, 0), (1.85, -1), (1.95, -1), (2.45, 1), (3.2, .85), (3.95, 0))
    fins = [hinge("Heart", "Body", Y, [(X, 5, 0, lunge)], [(Y, 2.2, 0, lunge), (Z, .8, 0, lunge)]),
            chain("Torso", "Heart", -Y, [f"Spine{i + 1}" for i in range(SPINE)], follow),
            chain("Neck", "Heart", Y, ["Neck1", "Neck2"], lambda j: [(Z, 3, .5 - .4 * j), (X, 2, .9 - .3 * j), (X, 1, 0, act(.05, (.9, 0), (1.8, 8 - 3 * j), (1.95, 8 - 3 * j), (2.4, 7), (3.2, 6), (3.9, 0)))]),
            dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Neck2", moves=[(Z, -4, .1), (X, 2.5, 0), (Y, 2, 1.3), (X, 1, 0, act(.05, (.9, 0), (1.8, -20), (1.95, -20), (2.45, 3), (3.2, 2), (3.9, 0)))])]),
            hinge("Jaw", "Face", Y, [(X, 3, 1), (X, 1, 0, act(.05, (.9, 0), (1.7, 17), (1.95, 17), (2.4, -20), (3.2, -18), (3.7, 0))), (X, 1, 0, when(lambda t: 1.6 * math.sin(math.tau * 5 * t) * stops(t, (2.4, 0), (2.6, 1), (3.1, 1), (3.4, 0))))]),
            hinge("Halo", "Neck1", Z, [(X, 2, 1.4), (Y, 2.5, .6), (X, 1, 0, act(.1, (1, 0), (1.85, -4), (2.0, -4), (2.5, 5), (3.2, 4), (3.95, 0)))]),
            hinge("Corona", "Halo", Y, [(HALO_N, 360, 0, r["spin"](BEATS, 1))])]
    beat = lambda t: math.sin(t + .35 * math.sin(t))
    for name, parent, size, late in (("Wing1", "Heart", 1, 0), ("Wing2", "Spine4", .9, .7), ("Low1", "Heart", .7, 1.7), ("Low2", "Spine4", .7, 2.5)):
        for side, m in (("Right", 1), ("Left", -1)):
            q = lambda v: Vector((v[0], v[1] * m, v[2] * m)); n = WINGS[name][3]; up = -1 if name[0] == "W" else 1; bones = 3 if name[0] == "W" else 2
            def moves(j, name=name, size=size, late=late, q=q, n=n, up=up, parent=parent):
                lag = late + .7 * j; hold = late * .05 + .09 * j
                flap = when(lambda t: (11 - 2 * j if name[0] == "W" else 13 + 6 * j) * size * beat(math.tau * t - lag) * (1 - .8 * stops(t, (1.1, 0), (1.8, 1), (3.0, 1), (3.9, 0))))
                fold = act(hold, (1.0, 0), (1.8, 1), (1.95, 1), (2.4, -.3), (2.65, -.1), (3.2, -.16), (3.95, 0)); hoist = act(hold, (1.0, 0), (1.8, 1), (1.95, 1), (2.4, .3), (2.62, .8), (3.2, .7), (3.95, 0))
                level = [(X, 1, 0, when(lambda t: (1 if name == "Wing2" else .45) * lift(3, t)))] if parent != "Heart" and j == 0 else []      # the rear wings stay level while the tail rises
                return level + [(q((0, up, 0)), 1, 0, flap), (q(n), 3, lag + 1.3), (q(n), -((11, 10, 9) if name == "Wing2" else (15, 12, 10))[j] * size, 0, fold), (q((0, up, 0)), ((3, 4, 4) if name == "Wing2" else (7, 7, 7))[j] * size, 0, hoist)]
            fins.append(chain(side + name, parent, Vector((m, 0, 0)), [f"{side}{name}{'ABC'[j]}" for j in range(bones)], moves))
    for i, (part, parent) in enumerate(LOOPS):
        late = 1.6 + .3 * i; fins.append(hinge(part, parent, -Z, [(Y, 11, late), (Y, 3, 2 * late, lambda x: math.sin(2 * x)), (X, 1, 0, act(.12 + .02 * i, (1, 0), (1.9, -6), (2.0, -6), (2.5, 8), (2.8, -4), (3.1, 2), (3.6, 0)))]))
    for k in range(SPINE, N):
        a = math.radians(RESTING[k - 1]); out = [(Vector((0, -math.cos(a), math.sin(a))), .85 * G, 0, when(lambda t, k=k: pay(k, t)))] if k > SPINE else []
        fins.append(hinge(LINKS[k - SPINE], LINKS[k - SPINE - 1] if k > SPINE else f"Spine{SPINE}", -Y, follow(k), out))
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=2.1, beats=BEATS, bob=.5, roll=3, fins=fins)


m = StudModel("LastCast", [("Black", "262230", True), ("BlackLight", "3F384C", True), ("Plum", "5E3D5A", True), ("Red", "F2222F", True), ("RedDeep", "B9142A", True), ("RedDark", "7A1027", True), ("RedLight", "FF6A5E", True), ("Bone", "FBF1E3", True),
    ("BoneDeep", "CDB29C", True), ("Gold", "FFC234", True), ("GoldDeep", "C98412", True), ("Ink", "0B0810", False), ("Eye", "FF2B2B", False), ("Sun", "FFE788", False), ("Flame", "FF9A1C", True), ("Mouth", "6B0F20", False)], OUT)
S = 36
Y = lambda px: (800 - px) / S            # pixels of the side view (three times its size on the sheet) to studs
Z = lambda py: (540 - py) / S
def on(table, v): return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])
BOTH = (Matrix.Identity(4), MIRROR); ONE = BOTH[:1]


def thorn(part, a, b, up, wide, thick, color, steps=4, sides=BOTH, tip=.2, root=0.):
    """A stepped spike from a to b, made of square boxes. color: a name, or (0 to 1) -> name. root: how much narrower its foot is."""
    a, b = Vector(a), Vector(b); L = (b - a).length; f = frame(a, b - a, up)
    for i in range(steps):
        t = i / steps; k = 1 - (1 - tip) * t; k *= 1 - root * (i == 0); w, h = wide * k, thick * (1 - .6 * t); x0 = L * t - (.12 * L / steps if i else 0)
        name = color(t) if callable(color) else color
        for g in sides: m.grid(part, {(0, 0, 0): name}, (L * (i + 1) / steps - x0, w, h), g @ f @ Matrix.Translation((x0, -w / 2, -h / 2)))


def link(part, a, b, face, wide=1.25, thick=.42, over=.27, sides=ONE):
    """One chain link from a to b, with a hole. face: the way its flat side looks."""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); L = (b - a).length + 2 * over; f = frame(a - d * over, d, Vector(face).cross(d)); q = wide * .29
    for x, y, u, v, name in ((0, wide / 2 - q, L, q, "Gold"), (0, -wide / 2, L, q, "GoldDeep"), (0, q - wide / 2, q, wide - 2 * q, "Gold"), (L - q, q - wide / 2, q, wide - 2 * q, "Gold")):
        for g in sides: m.grid(part, {(0, 0, 0): name}, (u, v, thick), g @ f @ Matrix.Translation((x, y, -thick / 2)))


def walk(line, step):
    """Points at even steps along a line."""
    line = [Vector(p) for p in line]; out = [line[0]]; left = step
    for a, b in zip(line, line[1:]):
        d = (b - a).length; at = left
        while at <= d + 1e-6: out.append(a.lerp(b, at / d)); at += step
        left = at - d
    return out


# ---- body: overlapping plates that flare toward the back, each with a gold rim. (pixel, top, bottom, half width in studs)
c = .9; s = (c, c, c)
ROWS = [(250, 476, 596, 1.9), (360, 468, 618, 2.3), (480, 456, 650, 2.8), (600, 448, 660, 3.0), (720, 446, 652, 3.0), (840, 450, 634, 2.75), (960, 456, 626, 2.5), (1080, 470, 622, 2.25), (1200, 484, 612, 1.9), (1320, 488, 592, 1.5), (1400, 484, 570, 1.2), (1470, 476, 540, .95)]
at_ = lambda y, n: on([(r[0], r[n]) for r in ROWS], 800 - y * S)
top, low, side_ = (lambda y: Z(at_(y, 1))), (lambda y: Z(at_(y, 2))), (lambda y: at_(y, 3))
RIMS = [14.4, 10.8, 7.0, 2.8, -1.8, -6.6, -11.2, -15.2, -18.6]
def plate(x, y):
    e = y - 1.0 * math.floor(abs(x) / 1.8 + .01) + .9; i = next((i for i, q in enumerate(RIMS) if e > q), len(RIMS) - 1); a, b = RIMS[i - 1] if i else 18, RIMS[i]
    return e - b, (a - e) / (a - b)                                # studs to its back rim, and how far back in the plate (0 to 1)
def in_body(x, y, z):
    grow = -.4 + .85 * min(1, max(0, plate(x, y)[1])); a, b = low(y) - grow, top(y) + grow; return (abs(x) / (side_(y) + grow)) ** 2.5 + (abs(z - (a + b) / 2) / ((b - a) / 2)) ** 2.5 <= 1
def skin(x, y, z):
    left, t = plate(x, y)
    return "Plum" if left < c * .98 else "BlackLight" if left < c * 1.98 else "Black"
SHOULDER = 5.0
body = solid(in_body, (-4.5, -18.6, -5), (4.5, 15, 4), c, skin)
for part, y0, keep in (("Torso", SHOULDER, lambda y: y < SHOULDER), ("Neck", SHOULDER, lambda y: y > SHOULDER)):
    m.part(part, (0, y0, -.3)); m.grid(part, {b: v for b, v in body.items() if keep((b[1] + .5) * c)}, s)
    rows = {}
    for i, j, k in m.parts[part][1][0][0]:                                       # thin gold rims that follow the steps of the plates
        if plate((i + .5) * c, (j + .5) * c)[0] < c * .98 and any(b not in body for b in ((i + 1, j, k), (i - 1, j, k), (i, j, k + 1), (i, j, k - 1))): rows.setdefault(j, {})[i, 0, k] = "Gold"
    for j, cells in rows.items():
        if j * c > 12.4: continue                                                 # under the mane
        y = j * c; mid = (low(y) + top(y)) / 2; m.grid(part, cells, (c, .36, c), Matrix.Translation((0, y - .1, mid)) @ Matrix.Diagonal((1.05, 1, 1.05, 1)) @ Matrix.Translation((0, 0, -mid)))
# hooked blades along the back
for y, long in ((1.6, 3.6), (-2.6, 3.8), (-7, 3.4), (-10.8, 3.0), (-14.2, 2.4)):
    foot = Vector((0, y, top(y) - .3)); thorn("Torso", foot, foot + Vector((0, -.86, .62)) * long, (0, 1, 1), long * .56, 1.0, lambda t: "BlackLight" if t < .5 else "Plum", 4, ONE)

# ---- skull mask
h = .6; hs = (h, h, h); H = 1.22
Yh = lambda px: Y(400) + 2.6 + (400 - px) / S * H
Zh = lambda py: Z(500) + (500 - py) / S * H
Q = lambda *pts: [(Yh(a), Zh(b)) for a, b in pts]
pxh, pyh = (lambda y: 400 - (y - Y(400) - 2.6) * S / H), (lambda z: 500 - (z - Z(500)) * S / H)
def carve(poly, wide, c, color, power=3.):
    """A shape cut out along its side view. wide: (y, 0 to 1 from bottom to top) -> half width."""
    ys, zs = [p[0] for p in poly], [p[1] for p in poly]
    def span(y):
        hits = [a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0]) for a, b in zip(poly, poly[1:] + poly[:1]) if (a[0] > y) != (b[0] > y)]
        return (min(hits), max(hits)) if hits else (0, 0)
    def inside(x, y, z):
        if not in_polygon((y, z), poly): return False
        a, b = span(y); q = max(.01, b - a); t = (z - a) / q; return abs(x) <= wide(y, t) * max(0, 1 - max(0, 2 * t - 1) ** power) ** (1 / power) + .02
    return solid(inside, (-5, min(ys), min(zs)), (5, max(ys), max(zs)), c, color)
SKULL = Q((30, 634), (28, 606), (44, 562), (76, 522), (120, 492), (170, 464), (230, 438), (300, 416), (380, 414), (412, 440), (412, 505), (370, 540), (300, 566), (240, 584), (205, 556), (160, 540), (112, 546), (76, 566), (56, 596), (44, 634))
half = lambda y, t: on([(24, .35), (44, .55), (74, .85), (110, 1.25), (150, 1.75), (190, 2.5), (240, 3.0), (320, 3.1), (412, 2.6)], pxh(y)) * (.72 + .28 * min(1, t * 1.7))
def bone(x, y, z):
    a, b = pxh(y), pyh(z)
    if b > 540 + (a - 100) * .06 and a > 90 or a > 392: return "BoneDeep"
    return "Bone"
skull = carve(SKULL, half, h, bone)
m.part("Head", (0, Yh(400), Zh(510)))
eyes(m, "Head", skull, h, at=(2.3, Yh(214), Zh(502)), out=(.80, .56, .2), size=2.0, skin="Ink", colors={"K": "Ink", "R": "Eye", "D": "RedDeep", "G": "Sun"},
     pattern=["K K K K . . . . . .", "K K R K K K K . . .", ". K R R R R K K K .", ". K D R R G G R K K", ". K K D R G G R R K", ". . K K D R R R K K", ". . . K K K K K K ."])
for n in (-2, -1):                                                               # two layers are enough for the eye plates
    cells, e, f = m.parts["Head"][1][n]; m.parts["Head"][1][n] = ({(i, j, k): cells[i, j, 0 if k == 0 else -1] for i, j, z in cells if z == 0 for k in (-1, 0)}, Vector((e.x, e.y, .2)), f @ Matrix.Translation((0, 0, -.1)))
m.grid("Head", skull, hs)
m.grid("Head", {(0, 0, 0): "Mouth"}, (3.4, Yh(235) - Yh(390), Zh(530) - Zh(606)), Matrix.Translation((-1.7, Yh(390), Zh(606))))
for g in BOTH: m.grid("Head", {(0, 0, 0): "Ink"}, (.3, 1.3, .55), g @ Matrix.Translation((.62, Yh(98), Zh(526))))       # nostrils
# the crown: a tall middle spike and three that sweep back on each side
pale = lambda t: "BoneDeep" if t < .2 else "Bone"
thorn("Head", (0, Yh(270), Zh(440)), (0, Yh(352), Zh(318)), (0, 1, 1), 2.0, 1.5, pale, 4, ONE)
for a, b, w in (((1.5, Yh(240), Zh(448)), (3.1, Yh(345), Zh(352)), 1.5), ((2.7, Yh(300), Zh(470)), (4.9, Yh(430), Zh(410)), 1.6), ((2.8, Yh(320), Zh(520)), (4.9, Yh(455), Zh(505)), 1.5), ((2.4, Yh(300), Zh(550)), (3.9, Yh(400), Zh(580)), 1.2)):
    thorn("Head", a, b, (-.3, 0, 1), w, 1.1, pale, 4)
for g in BOTH: m.grid("Head", {(i, 0, k): "Bone" for i in range(5) for k in (0, 1)}, (.72, .62, .42), g @ frame((1.35, Yh(152), Zh(484)), (.56, -.8, .3), (.6, .6, 0)))       # angry brows
def fang(part, x, px, py, long, w, up=-1): thorn(part, (x, Yh(px), Zh(py)), (x, Yh(px) + .15, Zh(py) + long * up), (0, 1, 0), w, w, "Bone", 2, tip=.3)
for x, px, long, w in ((.9, 98, 1.7, .8), (1.4, 138, 1.3, .75), (1.85, 178, 1.6, .8)): fang("Head", x, px, 550, long, w)
# gold star on the forehead
n = Vector((0, .5, 1)).normalized(); f = frame((0, Yh(196), Zh(452)), (0, 1, -.5), (1, 0, 0)); f = f if f.to_3x3() @ Vector((0, 0, 1)) @ n > 0 else frame((0, Yh(196), Zh(452)), (0, 1, -.5), (-1, 0, 0))
for a, b, name, z in ((3.3, .5, "Gold", .30), (.5, 2.3, "Gold", .33), (1.9, 1.0, "Gold", .36), (1.0, 1.5, "Gold", .39), (.62, .62, "Sun", .46)): m.grid("Head", {(0, 0, 0): name}, (a, b, 1.0), f @ Matrix.Translation((-a / 2, -b / 2, z - 1.0)))

# ---- black lower jaw with a hooked chin
JAW = Q((300, 560), (286, 606), (246, 634), (200, 652), (160, 684), (128, 742), (108, 760), (100, 706), (116, 662), (150, 634), (190, 606), (232, 580))
jaw = carve(JAW, lambda y, t: on([(100, .5), (130, .85), (170, 1.35), (230, 1.9), (300, 2.2)], pxh(y)), h, lambda x, y, z: "Mouth" if abs(x) < on([(130, .3), (170, .8), (230, 1.3)], pxh(y)) and in_polygon((y, z), Q((300, 556), (232, 576), (190, 602), (150, 630), (160, 650), (200, 628), (246, 606), (300, 590))) else "Plum" if pyh(z) > 700 else "Black", 6)
m.part("Jaw", (0, Yh(290), Zh(572))); m.grid("Jaw", jaw, hs)
for x, px, py, long in ((.6, 122, 664, 1.7), (1.15, 170, 622, 1.2)): fang("Jaw", x, px, py, long, .7, 1)
thorn("Jaw", (1.6, Yh(240), Zh(620)), (2.3, Yh(300), Zh(690)), (1, 0, 0), 1.2, .8, "Plum", 3)

# ---- horns: out, back, then curling up and forward. Gold cuffs hold them
HORN = [(2.2, 13.8, 3.6, 2.3), (4.8, 12.8, 4.2, 2.5), (7.8, 11.8, 5.2, 2.6), (10.2, 11.2, 7.1, 2.5), (11.1, 11.2, 9.6, 2.2), (10.5, 12.0, 11.8, 1.8), (9.0, 13.6, 13.0, 1.4), (7.2, 15.4, 12.9, 1.0), (6.0, 16.8, 12.0, .75)]
def horn():
    pts = [Vector(p[:3]) for p in HORN]; line = []
    for i in range(len(pts) - 1):                                               # a smooth curve through the points
        a, b, d, e = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for q in range(4): t = q / 4; line.append((.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3), HORN[i][3] + (HORN[i + 1][3] - HORN[i][3]) * t))
    return line + [(pts[-1], HORN[-1][3])]
def ribbed(x, y, z):
    p = Vector((x, y, z)); d, i = min(((p - q).length, i) for i, (q, _) in enumerate(RIB)); return "RedDark" if i % 5 == 4 or i < 5 else "RedLight" if i > 26 else "RedDeep" if i < 14 or z < RIB[i][0].z - .1 else "Red"      # dark at the root, so it stands out from the wings
RIB = horn(); hc = .95; cells = tube([(*p, w / 2) for p, w in RIB], hc, ribbed)
for v in (cells, mirrored(cells)): m.grid("Head", v, (hc, hc, hc))
f = frame((3.7, 13.1, 4.0), (.88, -.4, .25), (0, 0, 1))
for g in BOTH: m.grid("Head", {(0, 0, 0): "GoldDeep", (1, 0, 0): "Gold"}, (.7, 3.3, 3.3), g @ f @ Matrix.Translation((-.7, -1.65, -1.65)))
thorn("Head", (3.5, 13.0, 5.2), (3.7, 12.0, 7.8), (1, -.4, 0), 1.3, .9, "Gold", 3)

# ---- black mane behind the mask
for a, b, w in (((2.0, 13.4, 1.2), (6.0, 11.0, 1.4), 1.9), ((2.0, 13.4, -.6), (5.2, 10.4, -1.6), 1.8), ((1.5, 13.4, -2.0), (3.6, 10.6, -3.8), 1.6)): thorn("Head", a, b, (0, -.3, 1), w, 1.0, lambda t: "BlackLight" if t < .5 else "Plum", 4)

# ---- eclipse: a black moon in a turning corona, on a gold mount that stands on the neck
LEAN = math.radians(20); HALO = Vector((0, 6.4, 9.8)); HALO_N = Vector((0, math.cos(LEAN), math.sin(LEAN))); q = .7
f = frame(HALO, (-1, 0, 0), (0, -math.sin(LEAN), math.cos(LEAN)))
m.part("Halo", (0, 6.2, 2.4)); m.part("Corona", HALO)
m.grid("Halo", {(i, j, k): "Ink" for i in range(-6, 6) for j in range(-6, 6) for k in range(-2, 2) if math.hypot(i + .5, j + .5) * q < (3.55 if k in (-1, 0) else 2.6)}, (q, q, q), f)
m.grid("Corona", {(i, j, 0): "Sun" if math.hypot(i + .5, j + .5) * q < 4.0 else "Flame" for i in range(-7, 7) for j in range(-7, 7) if 2.9 < math.hypot(i + .5, j + .5) * q < 4.65}, (q, q, .8), f @ Matrix.Translation((0, 0, -.4)))
for i in range(16):
    a = math.tau * i / 16; d = f.to_3x3() @ Vector((math.cos(a), math.sin(a), 0)); far = 6.9 if i % 2 == 0 else 5.7
    thorn("Corona", HALO + d * 4.2, HALO + d * far, HALO_N.cross(d), 1.2 if i % 2 == 0 else .9, 1.0, lambda t: "Sun" if t < .3 else "Gold", 3 if i % 2 == 0 else 2, ONE)
back = lambda u, v, w: f @ Vector((-u, v, w))                                    # right, up and forward, seen on the moon
for a, b in ((Vector((0, 3.8, 1.2)), back(0, -4.4, -1.7)), (back(0, -4.6, -1.7), back(0, .4, -1.7))): thorn("Halo", a, b, (1, 0, 0), 1.2, 1.2, "GoldDeep", 1, ONE, 1)
thorn("Halo", back(0, -.6, -1.7), back(4.6, 2.6, -1.7), HALO_N, .8, 1.3, "Gold", 3)
thorn("Halo", (1.0, 4.0, 1.6), (3.1, 5.2, 3.6), (0, 1, 0), 1.3, 1.0, "Gold", 3)
m.part("Heart", (0, SHOULDER, -.3))                                              # a gold clasp on the chest, where the big chain hangs
m.grid("Heart", {(i, j, k): "Red" if (i, j, k) in ((-1, 0, 0), (0, 0, 0)) else "Gold" for i in range(-2, 2) for j in range(-1, 2) for k in (0, 1) if abs(i + .5) + abs(j) < 2.6}, (.62, .8, .5), Matrix.Translation((0, 2.4, low(2.4) - .75)))

# ---- wings: a black arm in front, fingers, and red skin between them that ends in ragged points
LEAD = [(-.6, -.6), (2.4, -.7), (6.4, -1.2), (10.6, -.5), (14.4, 1.2), (17.4, 4.0), (19.4, 8.4)]
TRAIL = [(16.8, 6.0), (14.6, 6.2), (13.8, 11.6), (11.6, 7.0), (9.8, 6.8), (8.6, 11.8), (6.6, 6.8), (4.8, 6.4), (3.4, 10.0), (1.8, 5.0), (-.6, 3.4)]
FINGERS = [[(6.4, -.6), (11.4, 4.0), (13.8, 11.6)], [(6.2, -.6), (8.2, 5.0), (8.6, 11.8)], [(5.8, -.6), (4.6, 3.6), (3.4, 10.0)]]
def away(p, line):
    p = Vector(p); best = 99
    for a, b in zip(line, line[1:]): a, b = Vector(a), Vector(b); d = b - a; best = min(best, (p - a - d * min(1, max(0, (p - a).dot(d) / d.length_squared))).length)
    return best
WINGS = {"Wing1": ((2.2, .8, 1.4), 29, 33, 1.15), "Wing2": ((1.8, -8.0, .2), -9, 22, 1.06), "Low1": ((2.0, -1.0, -2.0), -52, -20, .56), "Low2": ((1.7, -10.4, -1.6), -50, -16, .48)}
for name, (at, tilt, rise, k) in list(WINGS.items()):                               # degrees up toward the tip, degrees up toward the back, size
    a = math.radians(tilt); out = Vector((math.cos(a), 0, math.sin(a))); a = math.radians(rise); rear = Vector((0, -math.cos(a), math.sin(a))); WINGS[name] = (at, tilt, k, rear.cross(out).normalized())
    w = 1.1 if k > 1.1 else 1.05 if k > 1 else .9; scale = lambda line: [(u * k, v * k) for u, v in line]; shape = scale(LEAD + TRAIL); lead = scale(LEAD); fingers = [scale(q) for q in FINGERS]; cells = {}
    for i in range(-2, 30):
        for j in range(-4, 24):
            p = ((i + .5) * w, (j + .5) * w)
            if not in_polygon(p, shape): continue
            u, v = p[0] / k, p[1] / k; arm = away(p, lead) < max(w * .62, on([(0, 1.2), (6, 1.1), (12, .75), (17, .4)], u) * k); d, near_ = min((away(p, q), n) for n, q in enumerate(fingers))
            # which panel: count the fingers between this block and the body
            panel = sum(in_polygon((u, v), [*q, (q[-1][0] + 3, 20), (40, 20), (40, -9), (q[0][0], -9)]) for q in FINGERS)
            if arm: tone = "Plum" if u > 13 else "Black"
            elif d < w * .44 and k > 1 and v < 8: tone = "Black"
            else: tone = "Red" if panel % 2 else "RedDeep"
            for z in (0,) if not arm or u > 13 else (-1, 0, 1) if k > 1 and u < 8 else (0, 1): cells[i, j, z] = tone
    whole, todo = set(), [(3, 1, 0)]                                              # leave out blocks that only touch the rest at a corner
    while todo:
        b = todo.pop()
        if b in cells and b not in whole: whole.add(b); todo += [(b[0] + i, b[1] + j, 0) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    cells = {b: v for b, v in cells.items() if (b[0], b[1], 0) in whole}
    both_sides(m, name, at, cells, (w, w, .56), frame(at, out, rear))
    across = (rear - out * rear.dot(out)).normalized(); claw = Vector(at) + (out * 6.2 - across * 1.2) * k; tip = claw + (out * .7 - across * 2.0) * k
    for side, g in (("Right", BOTH[0]), ("Left", MIRROR)): thorn(side + name, g @ claw, g @ tip, g @ out, 1.0 * k, .9, "BoneDeep", 3, ONE)

# ---- the chain that winds around the tail
line = []
for i in range(161):
    t = i / 160; y = 2.6 - 20.4 * t; a = math.radians(-90 + 360 * 2.5 * t); g = .62; b, d = low(y) - g, top(y) + g
    line.append((math.copysign(abs(math.cos(a)) ** .85, math.cos(a)) * (side_(y) + g), y, (b + d) / 2 + math.copysign(abs(math.sin(a)) ** .85, math.sin(a)) * (d - b) / 2))
pts = walk(line, 1.34)
for i, (a, b) in enumerate(zip(pts, pts[1:])):
    y = (a.y + b.y) / 2; n = Vector(((a.x + b.x) / 2, 0, (a.z + b.z) / 2 - (low(y) + top(y)) / 2))
    if i % 2 == 0: link("Torso", a, b, n)
    else: thorn("Torso", a - (b - a) * .12, b + (b - a) * .12, n.cross(b - a), .42, .8, "GoldDeep", 1, ONE, 1)

# ---- the chains that hang below it. Each piece swings around the line between the two ends
LOOPS = []
def loop(name, y0, y1, deep, count, parents):
    z0, z1 = low(y0) + .2, low(y1) + .2; line = [(0, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - deep * (1 - (2 * t - 1) ** 2) ** .8) for t in (i / 60 for i in range(61))]
    long = sum((Vector(a) - Vector(b)).length for a, b in zip(line, line[1:])); n = round(long / 1.36); pts = walk(line, long / n - 1e-4)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        g = i * count // n; part = f"{name}{g + 1}"
        if part not in m.parts: y = y0 + (y1 - y0) * (g + .5) / count; m.part(part, (0, y, z0 + (z1 - z0) * (g + .5) / count)); LOOPS.append((part, parents[g]))
        link(part, a, b, (1, 0, 0) if i % 2 == 0 else (b - a).cross(Vector((1, 0, 0))))
loop("Loop", 11.4, 3.2, 5.4, 4, ("Neck1", "Heart", "Heart", "Heart")); loop("Sag", 1.6, -4.0, 3.2, 3, ("Spine2",) * 3)

# ---- tail: ten links, a gold lantern, and the hook
LINKS = [f"Link{i + 1}" for i in range(N - SPINE - 1)] + ["Hook"]; P = 1.5
p = Vector((0, -18.0, (top(-18.2) + low(-18.2)) / 2))
for i, name in enumerate(LINKS[:-1]):
    a = math.radians(RESTING[SPINE + i]); d = Vector((0, -math.cos(a), math.sin(a))); m.part(name, p); link(name, p, p + d * P, (1, 0, 0) if i % 2 == 0 else (0, -d.z, d.y), 1.8, .58, .52); p = p + d * P
m.part("Hook", p); TURN = Matrix.Translation(p) @ Matrix.Rotation(math.radians(28), 4, "Z")
for w, a, b, name in ((.7, -.35, .5, "GoldDeep"), (2.1, .4, .95, "Gold"), (1.5, .95, 3.0, "GoldDeep"), (2.1, 3.0, 3.55, "Gold"), (1.3, 3.55, 4.0, "GoldDeep")): m.grid("Hook", {(0, 0, 0): name}, (w, w, b - a), TURN @ Matrix.Translation((-w / 2, -w / 2, -b)))
for turn in range(4):
    g = TURN @ Matrix.Rotation(turn * math.pi / 2, 4, "Z")
    for w, tall, z in ((.95, .5, .08), (.5, 1.2, .08)): m.grid("Hook", {(0, 0, 0): "Eye"}, (w, .3, tall), g @ Matrix.Translation((-w / 2, .75 - .3 + z, -1.98 - tall / 2)))
    for u in (-1, 1): m.grid("Hook", {(0, 0, 0): "Gold"}, (.4, .4, 2.1), g @ Matrix.Translation((.6 - .02 if u > 0 else 99, .58, -3.02))) if u > 0 else None
BEND = [(0, 0, 1.0), (-.35, 2.4, 1.05), (.1, 4.4, 1.2), (1.4, 6.0, 1.35), (3.2, 6.5, 1.4), (5.0, 5.8, 1.3), (6.0, 4.1, 1.1), (6.1, 2.2, .85), (5.3, .3, .55), (4.3, -1.3, .25)]
e = .7; cells = {}
for i in range(-3, 12):
    for j in range(-12, 4):
        u, v = (i + .5) * e, -(j + .5) * e; best = 9
        for (a, b, ra), (a2, b2, rb) in zip(BEND, BEND[1:]):
            d = Vector((a2 - a, b2 - b)); t = min(1, max(0, (Vector((u - a, v - b))).dot(d) / d.length_squared)); best = min(best, (Vector((u - a, v - b)) - d * t).length / (ra + (rb - ra) * t))
        barb = in_polygon((u, v), [(5.9, .9), (5.6, 2.6), (3.3, 3.5), (4.3, 2.2), (4.9, 1.2)])
        if best > 1 and not barb: continue
        for k in (-1, 0, 1) if best < .62 else (0,): cells[k, i, j] = "RedLight" if best < .42 else "Red"
m.grid("Hook", cells, (.72, e, e), TURN @ Matrix.Translation((-.36, 0, -3.8)))

# ---- final size
tidy(m); G = .86
for name, (at, grids) in m.parts.items(): m.parts[name] = (at * G, [(cells, scale, Matrix.Diagonal((G, G, G, 1)) @ f) for cells, scale, f in grids])
