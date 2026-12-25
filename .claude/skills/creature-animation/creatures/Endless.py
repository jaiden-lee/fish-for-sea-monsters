"""Endless, a dark leviathan with a white skull mask, a spiked gold ring, three pairs of wing fins and a comet tail. Sheet 08-Unknown-5000m/70-72.png, row 3."""


def KIND(r):
    """A Serpent that flies. The body bends in a long S, the three pairs of wings beat one after another from front to back with their tips
    trailing, and five streams of the comet tail follow late. The ring is one stiff piece that rides on the neck."""
    X, Y, Z, limb, hinge, pair = r["X"], r["Y"], r["Z"], r["limb"], r["hinge"], r["pair"]; fins = []
    for i, (parent, big) in enumerate((("Spine1", 1), ("Spine3", .95), ("Spine4", .9))):
        fins += pair(limb, f"Wing{i + 1}", parent, X, [(Y, -15 * big, -8 * big, 0), (X, 5, 2, 1.4), (Z, 4, 2, .8)], bones=3, lag=.75, delay=i * 1.15)
    stream = lambda n, late, side=0: limb(n, "Tail", -Y, [(Z, 6, 6, late), (X, 4, 5, late + 1.2)], bones=4, lag=.85)
    return dict(spine=["Head", "Body"] + [f"Spine{i}" for i in range(1, 6)] + ["Tail", "TailTip"], wave=1.2, turn=(4, 14, 28), lobes=None, seconds=2.8, bob=.25, roll=4,
        fins=[dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Head", moves=[(X, 3, .8), (Z, 2, 2)])]),
              hinge("Jaw", "Face", Y, [(X, 5, 1, r["feather"])]), hinge("Ring", "Spine1", Z, [(Y, 2, 1)]), *fins,
              stream("Stream", .4), stream("StreamTop", .8), stream("StreamLow", 1.2), stream("RightStream", .7), stream("LeftStream", 1.1)])


m = StudModel("Endless", [("Dark", "2F2148", True), ("DarkLight", "453265", True), ("Night", "201633", True), ("Violet", "5527AC", True), ("Bright", "7D3AD8", True), ("Orchid", "A94BEC", True), ("Pink", "CF6EFB", True), ("PinkLight", "EBA8FF", True),
    ("Cream", "FFE3CC", True), ("Gold", "F6BC36", True), ("GoldDeep", "CF8D22", True), ("GoldLight", "FFE07A", False), ("Bone", "F6F0F2", True), ("BoneDeep", "D6C8D1", True), ("Black", "0D0912", False), ("Glint", "D9B8FF", False)], OUT)
c = .8; s = (c, c, c); S = 13.6
Y = lambda px: (330 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (1000 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
px_ = lambda y: 330 - y * S
py_ = lambda z: 1000 - z * S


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


def star(part, at, out, up, long, wide, flip=(False,), deep=.8):
    """A gold four-point star set into the skin: crossed boxes that step down to the points, with a light heart."""
    n = Vector(out).normalized(); u = Vector(up); u = (u - n * u.dot(n)).normalized(); f = Matrix((u.cross(n), u, n)).transposed().to_4x4(); f.translation = Vector(at)
    for i, (x, y, name) in enumerate(((.16, 1, "Gold"), (1, .16, "Gold"), (.36, .6, "Gold"), (.66, .3, "Gold"), (.22, .22, "GoldLight"))):
        g = f @ Matrix.Translation((-wide * x / 2, -long * y / 2, .1 - deep))
        for left in flip: m.grid(part, {(0, 0, 0): name}, (wide * x, long * y, deep + i * .025), MIRROR @ g if left else g)


# ---- body: long and dark, with a violet belly and pink chevrons on the chest
ROWS = [(118, 852, 896, 24), (150, 846, 904, 29), (200, 842, 908, 33), (250, 840, 910, 34), (300, 843, 907, 32), (350, 847, 906, 30), (400, 851, 904, 27), (440, 857, 902, 23), (475, 863, 898, 18), (505, 869, 892, 12)]
TOP, LOW = [(q[0], q[1]) for q in ROWS], [(q[0], q[2]) for q in ROWS]
def skin(x, y, z):
    a, b = px_(y), py_(z); low = on(LOW, a)
    if b > low - 13 - 6 * math.sin(a / 21): 
        if abs(x) < 1.8 and a < 300: return "Pink" if (math.floor(y / c) - math.floor(abs(x) / c)) % 4 == 0 else "Violet"
        return "Orchid" if abs(x) < 1 else "Bright"
    if a > 455: return "Violet"
    return "DarkLight" if b < on(TOP, a) + 17 else "Night" if b > low - 24 else "Dark"
torso = hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in ROWS], c, skin, power=2.5)
m.part("Torso", (0, 0, Z(874))); m.grid("Torso", torso, s)
high = {}
for i, j, k in torso:
    if i == 0: high[j] = max(high.get(j, -99), k)
m.grid("Torso", {(i, j, 6 * (k + 1)): "Gold" for j, k in high.items() if 205 < px_(j * c) < 480 for i in (-1, 0)}, (.24, c, c / 6))      # gold line down the back
for a, long in ((285, 4.4), (375, 4.)): star("Torso", (0, Y(a), (high[math.floor(Y(a) / c)] + 1) * c), (0, 0, 1), (0, 1, 0), long, 2.9)
for a, long in ((288, 3.2), (388, 2.8)):
    wide = max(i + 1 for i, j, k in torso if j == math.floor(Y(a) / c)) * c; star("Torso", (wide, Y(a), Z(873)), (1, 0, 0), (0, 0, 1), 3.0, long, (False, True), .3)

# ---- violet spikes that sweep back from the skull and the neck
BLADE = [(-.12, -.5), (.25, -.62), (.6, -.3), (1, .1), (.55, .42), (.2, .5), (-.12, .4)]
def blade(part, at, along, up, long, wide, e=.68, name=("Violet", "Bright")):
    f = frame(at, along, up) @ Matrix.Translation((0, 0, -.45)); cells = flat([(u * long, v * wide) for u, v in BLADE], e, lambda u, v: name[1] if v > wide * .12 else name[0], 1)
    for g in (f, MIRROR @ f) if at[0] else (f,): m.grid(part, cells, (e, e, .9), g)
for at, along, up, long, wide in (((0, Y(168), Z(854)), (0, -1, .5), (0, .5, 1), 5.2, 2.6), ((1.5, Y(150), Z(862)), (.55, -1, .32), (-.4, 0, 1), 5.4, 2.4), ((1.6, Y(150), Z(884)), (.62, -1, -.28), (.3, 0, 1), 5.2, 2.3), ((.9, Y(160), Z(900)), (.2, -1, -.55), (.6, -.4, 1), 4.6, 2.2)): blade("Torso", at, along, up, long, wide)
for at, along, up, long, wide in (((1.1, Y(455), Z(872)), (.4, -1, .3), (-.5, 0, 1), 4.4, 1.9), ((1.1, Y(455), Z(888)), (.4, -1, -.3), (.5, 0, 1), 4.4, 1.9)): blade("Torso", at, along, up, long, wide)

# ---- skull mask
h = .6; hs = (h, h, h)
hwide = lambda y: on([(30, 5), (42, 10), (58, 18), (78, 29), (98, 35), (126, 30)], px_(y)) / S
def bone(x, y, z):
    a, b = px_(y), py_(z)
    return "BoneDeep" if b > 886 - (a - 60) * .05 and a > 44 or a > 116 else "Bone"
head = carve(P((30, 912), (33, 890), (44, 873), (62, 858), (82, 843), (104, 836), (128, 846), (128, 890), (108, 898), (92, 890), (84, 902), (74, 892), (64, 906), (56, 894), (44, 898), (36, 912)), hwide, h, bone, 2.4)
m.part("Head", (0, Y(128), Z(872)))
eyes(m, "Head", head, h, at=(1.7, Y(72), Z(870)), out=(.8, .52, .3), size=2.1, skin="BoneDeep", colors={"K": "Black", "G": "Glint"},
     pattern=["K K K . . . . . . .", "K K K K K K . . . .", ". K K K K K K K . .", ". K K K G G K K K K", ". . K K G G K K K .", ". . . K K K K . . ."])
for n in (-2, -1):                                                               # the eye plates need two layers, not four
    cells, e, f = m.parts["Head"][1][n]; m.parts["Head"][1][n] = ({(i, j, k): cells[i, j, 0 if k == 0 else -1] for i, j, z in cells if z == 0 for k in (-1, 0)}, Vector((e.x, e.y, .2)), f @ Matrix.Translation((0, 0, -.1)))
m.grid("Head", head, hs)
for at, along, up, long, wide in (((1.1, Y(90), Z(844)), (.42, -1, .62), (-.3, .5, 1), 4.8, 1.9), ((2.0, Y(102), Z(856)), (.55, -1, .22), (-.3, 0, 1), 5.4, 2.), ((2.1, Y(104), Z(874)), (.6, -1, -.06), (0, 0, 1), 4.8, 1.8), ((1.7, Y(102), Z(888)), (.55, -1, -.34), (.2, 0, 1), 3.6, 1.6)): blade("Head", at, along, up, long, wide, .62, ("BoneDeep", "Bone"))
blade("Head", (0, Y(84), Z(845)), (0, -1, .42), (0, .4, 1), 4.6, 1.8, .62, ("BoneDeep", "Bone"))
blade("Head", (0, Y(112), Z(848)), (0, -.8, .8), (0, .8, 1), 5.4, 2.6); blade("Head", (1.2, Y(114), Z(852)), (.5, -.9, .62), (-.3, .5, 1), 5.4, 2.4)
jaw = carve(P((52, 892), (50, 904), (54, 926), (66, 910), (78, 922), (88, 908), (102, 918), (116, 902), (124, 884), (100, 882)), lambda y: on([(50, 9), (80, 17), (120, 20)], px_(y)) / S, h, lambda x, y, z: "Violet" if py_(z) > 904 else "Dark", 5)
m.part("Jaw", (0, Y(116), Z(890))); m.grid("Jaw", {q: v for q, v in jaw.items() if q not in head}, hs)

# ---- the ring: a gold hoop with eight spikes. The two side spikes run right into the body
mid = Vector((0, Y(196), Z(868))); R = 5.9; tilt = Matrix.Translation(mid) @ Matrix.Rotation(math.radians(16), 4, "X"); m.part("Ring", mid); N = 24; e = 2 * R * math.tan(math.pi / N) / 2 + .03
for i in range(N):
    turn = 360 * i / N; g = tilt @ Matrix.Rotation(math.radians(turn), 4, "Y") @ Matrix.Translation((R, 0, 0)); low = 20 < turn < 160
    m.grid("Ring", {(0, 0, k): "GoldDeep" if low else "Gold" for k in (-1, 0)}, (.9, 1.0, e), g @ Matrix.Translation((-.45, -.5, 0)))
for turn, out, into in ((-90, 4.0, 1.6), (-45, 2.6, 1.3), (0, 3.0, 4.6), (45, 2.4, 1.3), (90, 3.4, 1.4), (135, 2.4, 1.3), (180, 3.0, 4.6), (225, 2.6, 1.3)):
    g = tilt @ Matrix.Rotation(math.radians(turn), 4, "Y") @ Matrix.Translation((R, 0, 0))
    for a, b, w in ((-.62, .62, 1.75), (.5, out * .5, 1.2), (out * .5 - .1, out * .78, .8), (out * .78 - .1, out, .42), (-into * .6, -.4, 1.05), (-into, -into * .6 + .1, .6)):
        m.grid("Ring", {(0, 0, 0): "Gold" if w > 1.3 or a > 0 else "GoldDeep"}, (b - a, min(1.2, w + .15), w), g @ Matrix.Translation((a, -min(1.2, w + .15) / 2, -w / 2)))

# ---- wings: a dark arm in front, glowing skin behind it, and a gold star at the wrist
ARM = [(-.6, 1.2), (.4, -.4), (2.2, -.4), (3.6, -1.3), (5.2, -.7), (7.2, .9), (9.2, 3.0), (11.2, 6.2), (12.2, 9.4)]
SKIN = [(10.6, 7.4), (9.6, 7.0), (8.0, 7.6), (7.6, 5.8), (6.2, 5.2), (4.6, 5.8), (4.4, 4.4), (3.2, 3.6), (1.4, 4.4), (-.6, 3.6)]
RIBS = [[(3.6, .2), (8.0, 7.6)], [(3.4, .4), (4.6, 5.8)], [(4.6, 0), (9, 3.8), (12.2, 9.4)], [(2.6, .4), (1.4, 4.4)]]
def wing(name, at, along, up, k):
    w = .78; outline = [(a * k, b * k) for a, b in ARM + SKIN]; edge = [(a * k, b * k) for a, b in ARM]; cells = {}
    for i in range(-2, 26):
        for j in range(-5, 20):
            p = ((i + .5) * w, (j + .5) * w)
            if not in_polygon(p, outline): continue
            d = near(p, edge); far = math.hypot(p[0], p[1]) / k; arm = d < on([(0, 1.9), (4, 1.7), (9, 1.0), (13, .6)], far) * k
            if arm: name_ = "Violet" if d < .55 and far > 4.5 else "Dark" if far < 8 else "Violet"
            elif min(near(p, [(a * k, b * k) for a, b in q]) for q in RIBS) < .34: name_ = "Orchid" if far > 5.5 else "Bright"
            else: name_ = "PinkLight" if far > 8 else "Pink" if far > 4.8 else "Orchid" if far > 3.2 else "Bright"
            for z in (-1, 0, 1) if arm and far < 9 and d > .4 else (0, 1) if arm else (0,): cells[i, j, z] = name_
    f = frame(at, along, up); both_sides(m, name, at, cells, (w, w, .5), f)
    for side, mirror in (("Right", False), ("Left", True)):                      # the star sits on both faces of the arm
        for face in (1, -1):
            q = f @ Matrix.Translation((3.5 * k, .5 * k, 1.0 if face > 0 else -.5)); at_, n, u = q.translation, (q.to_3x3() @ Vector((0, 0, face))), (q.to_3x3() @ Vector((.35, 1, 0))); star(side + name, at_, n, u, 3.0 * k, 1.5 * k, (mirror,), .4)
wing("Wing1", (1.6, Y(238), Z(858)), (1, -.1, .78), (0, -1, -.4), 1.2)
wing("Wing2", (1.6, Y(326), Z(870)), (1, -.1, .16), (0, -1, -.35), 1.15)
wing("Wing3", (1.4, Y(410), Z(882)), (1, -.1, -.55), (0, -1, .35), 1.06)

# ---- comet tail: a violet heart and four streams that fade to pink and cream
def glow(far, light): return ("Violet", "Bright", "Orchid", "Pink", "PinkLight", "Cream")[min(5, max(0, int(far * 5.2 + light)))]
def stream(name, at, along, up, poly, thick, light, stars=()):
    w = .62; long = max(q[0] for q in poly); cells = {}; on_ = {(i, j) for i in range(-3, 34) for j in range(-12, 12) if in_polygon(((i + .5) * w, (j + .5) * w), poly)}
    for i, j in on_:
        u = max(0, i) * w / long; t = thick if u < .55 and (i, j + 1) in on_ and (i, j - 1) in on_ else max(1, thick - 1); bow = 0
        for k in range(-(t // 2), t - t // 2): cells[i, j, k] = "Bone" if (i, j) in stars else glow(u, light + (.7 if (i, j + 1) not in on_ else 0))
    f = frame(at, along, up)
    if at[0]: both_sides(m, name, at, cells, (w, w, w), f)
    else: m.part(name, at); m.grid(name, cells, (w, w, w), f @ Matrix.Translation((0, 0, 0 if thick % 2 == 0 else -w / 2)))
m.part("Tail", (0, Y(478), Z(880))); m.grid("Tail", hull([(Y(470), Z(900), Z(862), 1.3), (Y(520), Z(896), Z(866), 1.0), (Y(548), Z(888), Z(874), .5)], c, lambda x, y, z: "Violet" if px_(y) < 505 else "Bright", 2.4), s)
stream("Stream", (0, Y(500), Z(881)), (0, -1, 0), (0, 0, 1), [(-1, -1), (-1, 1), (1.5, 1.7), (3.5, 1.5), (5.5, .7), (7.5, .4), (9.5, 1.3), (11.5, 1.6), (14, .6), (11.8, .5), (10, -.5), (8, -1.4), (5.5, -1.3), (3.5, -1.2), (1.5, -1.7)], 3, 0, {(4, 0), (7, 1), (10, 0), (6, -1)})
stream("StreamTop", (0, Y(486), Z(868)), (0, -1, .14), (0, 0, 1), [(-1, -1), (-1, .8), (1.5, 1.9), (4, 3), (6.5, 2.9), (8.5, 2), (11.5, 1), (8.4, 1), (6.4, 1.6), (4.4, 1.4), (2.5, .2), (1, -.6)], 2, 1.2)
stream("StreamLow", (0, Y(486), Z(894)), (0, -1, -.12), (0, 0, 1), [(-1, 1), (-1, -.8), (1.5, -1.9), (4, -2.6), (6.5, -2.2), (8.5, -1), (11.8, .8), (8.4, .2), (6.4, -.6), (4.4, -1), (2.5, -.2), (1, .6)], 2, 1.)
stream("Stream", (.8, Y(490), Z(880)), (.42, -1, .05), (.9, .3, .45), [(-1, -.9), (-1, .8), (1.5, 1.5), (3.8, 2.4), (6, 2.2), (8, 1.2), (11, 1.2), (8.4, 0), (6, .4), (4, .2), (2, -.7)], 2, .6)

tidy(m)                                                                          # before everything is scaled to its final size, so it still finds shared blocks
G = .94
for name, (at, grids) in m.parts.items(): m.parts[name] = (at * G, [(cells, scale, Matrix.Diagonal((G, G, G, 1)) @ f) for cells, scale, f in grids])
