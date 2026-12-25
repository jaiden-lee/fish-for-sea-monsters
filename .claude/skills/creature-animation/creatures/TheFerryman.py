"""The Ferryman, a ghostly white whale with a lighthouse and a graveyard on its back. Sheet 09-Secret-and-Forgotten/79-81-Secret.png, row 2."""
BEATS = 4
CHAINS = {"Chain": ("Spine1", (5.1, -3.9, 4.6), [(.25, -.35, -.9), (.12, -.4, -.9), (0, -.45, -.9), (0, -.55, -.83), (0, -.85, -.5), (0, -1, 0), (0, -.86, .5), (0, -.7, .7)]),      # its parent bone, where it starts, and the way each link points
          "ChinChain": ("Jaw", (3.6, 15.2, -2.2), [(.3, .1, -.95), (.1, -.2, -.97), (0, -.6, -.8)]),
          "BackChain": ("Spine2", (2.4, -10.6, 3.6), [(.5, -.3, .8), (.4, -.75, .5), (.2, -.98, .1)])}


def KIND(r):
    """It swims like a real whale: slow, heavy tail beats up and down, with long side fins. The lighthouse beam sweeps around once per loop and
    lingers in front, and that is when the huge mouth slowly opens. The chains swing late, link by link."""
    X, Y, Z, path, hinge, limb = r["X"], r["Y"], r["Z"], r["path"], r["hinge"], r["limb"]
    def sweep(x): t = x / math.tau / BEATS % 1; return t + .45 * math.sin(math.tau * t) / math.tau
    sweep.steady = True
    gape = path(BEATS, (.9, 0), (1.25, -.06), (2.0, 1), (2.45, .94), (3.3, 0))
    fins = [hinge("Skull", "Head", Y, [(X, 11, 0, gape), (Z, 1.5, .5)]), hinge("Jaw", "Skull", Y, [(X, -40, 0, gape), (X, 1.2, .8)]), hinge("Island", "Spine1", Z, []), hinge("Lamp", "Island", Z, [(Z, 360, 0, sweep)]),
            *r["pair"](limb, "Fin", "Body", X, [(Y, 9, 6, .3), (X, 7, 2, 1.7), (Z, 5, 3, 1)], bones=4, lag=.6),
            *r["pair"](limb, "Fluke", "TailTip", -Y, [(X, 5, 7, 3.6), (Y, 4, 5, 3.9)], bones=3, lag=.6), *r["pair"](limb, "Wisp", "Spine2", -Y, [(Z, 9, 9, 1.5), (X, 6, 8, 2.4)], bones=2, lag=.9)]
    for name, (parent, _, links) in CHAINS.items():
        for side, k, late in (("Right", 1, 0), ("Left", -1, .7)):
            for j, d in enumerate(links):
                n = f"{side}{name}{j + 1}"; fins.append(hinge(n, f"{side}{name}{j}" if j else parent, Vector((d[0] * k, d[1], d[2])), [(X, 5 if j else 8, 1 + late + .55 * j), (Y, -(3 if j else 5) * k, 2 + late + .5 * j), (Z, 3 * k, .5 + .6 * j)]))
    return dict(spine=["Head", "Body", "Spine1", "Spine2", "Tail", "TailTip"], axis=X, wave=.75, turn=(2, 3, 17), lobes=None, seconds=2.2, beats=BEATS, bob=.7, roll=1.5, fins=fins)


m = StudModel("TheFerryman", [("Bone", "F4EFF1", True), ("BoneDeep", "D9D3E3", True), ("Lilac", "B5AECB", True), ("Slate", "6F6B8C", True), ("Mist", "BDEAF3", True), ("Cyan", "3FE0F2", True), ("CyanDeep", "18B4D6", True), ("Rock", "3A3947", True),
    ("RockDeep", "26252F", True), ("RockLight", "555366", True), ("Glow", "35EAF7", False), ("Light", "D6FDFF", False), ("Ink", "14152B", False), ("Maw", "173A5C", False), ("White", "FFFFFF", False)], OUT)
c = 1.; s = (c, c, c); S = 13.4
Y = lambda px: (340 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (575 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
def on(table, v): return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])

# ---- body: (pixel, top, bottom, half width in studs)
ROWS = [(74, 519, 556, 1.1), (88, 514, 584, 2.2), (110, 510, 609, 3.4), (140, 509, 629, 4.7), (180, 506, 645, 5.9), (215, 505, 652, 6.5), (260, 509, 652, 6.7), (310, 514, 643, 6.4), (360, 517, 628, 5.7), (410, 520, 607, 4.7), (450, 521, 586, 3.6), (490, 519, 562, 2.5), (530, 513, 542, 1.6), (556, 510, 535, 1.4)]
TOP, LOW, WIDE = ([(q[0], q[n]) for q in ROWS] for n in (1, 2, 3)); LIP = [(74, 541), (110, 538), (150, 543), (182, 556), (205, 572), (232, 584)]; NECK = 226; TAIL = 492
px = lambda y: 340 - y * S; py = lambda z: 575 - z * S
HOLLOWS = [(352, 554, 2.2, 1.5, "Glow"), (292, 556, 1.6, 1.0, ""), (330, 592, 1.5, 1.0, ""), (440, 550, 1.8, 1.3, "Glow"), (396, 582, 2.1, 1.3, "Glow"), (300, 530, 1.5, .7, "")]
def skin(x, y, z):
    a, b = px(y), py(z); mid = (on(TOP, a) + on(LOW, a)) / 2; h = (on(LOW, a) - on(TOP, a)) / 2; v = (b - mid) / h
    if a < NECK: return "Bone" if v < .1 else "BoneDeep"
    return "Mist" if v > .62 and a < 480 else "Cyan" if v > .3 and 425 < a < 470 else "Lilac" if v > .28 else "BoneDeep" if v > -.2 else "Bone"
body = hull([(Y(a), Z(b), Z(t), w) for a, t, b, w in ROWS], c, skin, power=2.25)
at = lambda b: px((b[1] + .5) * c); high = lambda b: py((b[2] + .5) * c)
jaw = {b: v for b, v in body.items() if at(b) < NECK - 8 and high(b) > on(LIP, at(b))}
skull = {b: v for b, v in body.items() if at(b) < NECK and b not in jaw}
# below the lip the hide is dark: that is what shows between the folds of the throat, further down
PLEATS = [(q[0], q[1] - 9) for q in LIP] + [(262, 598), (300, 616), (340, 624)]
for b in list(body):
    a = at(b)
    if a < 330 and high(b) > on(LIP if a < NECK else PLEATS, a): body[b] = "Slate" if a < NECK and (b[0], b[1], b[2] + 1) not in jaw else "Lilac"
jaw = {b: body[b] for b in jaw}
torso = {b: v for b, v in body.items() if NECK <= at(b) < TAIL or at(b) < NECK and b not in jaw and b not in skull}; tail = {b: v for b, v in body.items() if at(b) >= TAIL}
# the upper lip hangs over the jaw
lip = hull([(Y(a) + (.8 if a < 80 else 0), Z(b), Z(t), w + .9) for a, t, b, w in ROWS if a <= 260], c, "Bone", power=2.25)
for b in lip:
    if at(b) < NECK - 4 and b not in body and on(LIP, at(b)) - 17 < high(b) <= on(LIP, at(b)): skull[b] = "Bone" if high(b) < on(LIP, at(b)) - 8 else "BoneDeep"
for cells, d in ((skull, -1), (jaw, 1)):                   # the dark inside of the mouth
    has = set(cells)
    for i, j, k in has:
        if (i, j, k + d) not in has and at((i, j, k)) < NECK - 6 and all(q in has for q in ((i + 1, j, k), (i - 1, j, k), (i, j + 1, k), (i, j - 1, k), (i, j, k - d))) and abs(on(LIP, at((i, j, k))) - high((i, j, k))) < 2 * S:
            cells[i, j, k] = "Glow" if d == 1 and abs(i + .5) < 1.2 and at((i, j, k)) > 120 else "Maw"
crest = upright(P((84, 526), (120, 508), (170, 499), (212, 502), (240, 516), (200, 520), (120, 522)), c, "Bone"); skull.update({b: v for b, v in crest.items() if b not in skull and at(b) < NECK})

m.part("Head", (0, Y(NECK), Z(556))); m.grid("Head", solid(lambda x, y, z: True, (-3, Y(NECK + 16), Z(600)), (3, Y(NECK - 14), Z(552)), c, "Maw"), s)
m.part("Skull", (0, Y(NECK), Z(556))); m.part("Jaw", (0, Y(NECK - 14), Z(570))); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, Y(TAIL), Z(540)))
EYEBALL = ["D D D D D . . . . . . .", "D G G D D D D D . . . .", "D G L L G G G D D D . .", "D G L W W L G G G G D D", ". D G L L L G G G G D .", ". . D D G G G D D D . .", ". . . . D D D . . . . ."]
EYE_AT, EYE_OUT = Vector((6.2, Y(184), Z(541))), Vector((.88, .47, .05)).normalized()
eyes(m, "Skull", skull, c, at=EYE_AT, out=EYE_OUT, size=2.5, pattern=EYEBALL, colors={"D": "Ink", "G": "Glow", "L": "Light", "W": "White"}, skin="Ink")
m.grid("Skull", skull, s)
for g in (Matrix.Identity(4), MIRROR):                     # heavy brows, and the baleen that shows when the mouth opens
    m.grid("Skull", {(i, j, k): "Bone" if j else "BoneDeep" for i in range(5) for j in (0, 1) for k in (-1, 0, 1)}, (.95, .48, .8), g @ frame(EYE_AT + Vector((-1.0, 2.3, .25)), (.47, -.88, .17), (0, 0, 1)))
    m.grid("Skull", {(0, 0, 0): "BoneDeep"}, (3.9, 2.0, 1.6), g @ frame(EYE_AT + Vector((-1.35, 1.65, -1.0)), (.47, -.88, 0), (0, 0, 1)))       # fills in behind the eye
    for a in range(116, 206, 14): m.grid("Skull", {(0, 0, 0): "Mist"}, (.7, .6, 2.6), g @ Matrix.Translation((on(WIDE, a) - 1.9, Y(a), Z(on(LIP, a)) - 1.9)))
m.grid("Jaw", jaw, s)
def under(a, t):
    """A point on the skin, from the middle of the belly (0) up to the lip (1), and the way out of the body there."""
    w = on(WIDE, a); h = (on(LOW, a) - on(TOP, a)) / 2; lip = max(-.95, min(.95, (on(PLEATS, a) + 9 - on(TOP, a) - h) / h)); q = t * math.acos(math.copysign(abs(lip) ** 1.125, lip))
    u, v = math.sin(q) ** (2 / 2.25), math.copysign(abs(math.cos(q)) ** (2 / 2.25), math.cos(q))
    return Vector((w * u, Y(a), Z(on(LOW, a) - h) - h / S * v)), Vector((u / w, 0, -v / (h / S))).normalized()
STEPS = [80, 94, 114, 138, 162, 186, 210, 234, 258, 282, 306, 326]
for turn in (0, .2, .4, .6, .8):                            # long folds from the chin to the belly
    for a, b in zip(STEPS, STEPS[1:]):
        p, n = under(a, turn); p2, _ = under(b, turn); mid = (a + b) / 2
        wide = (under(mid, turn + .1)[0] - under(mid, max(0, turn - .1))[0]).length * (.64 if turn else 1.28); d = p2 - p
        for g in ((Matrix.Identity(4), MIRROR) if turn else (Matrix.Identity(4),)):
            m.grid("Jaw" if mid < NECK - 8 else "Torso", {(0, 0, 0): "Mist" if turn < .5 else "BoneDeep" if turn < .7 else "Bone"}, (d.length + .3, wide, 1.4), g @ frame(p, d, n.cross(d)) @ Matrix.Translation((-.15, -wide / 2, -.7)))


# ---- hollows in its hide, drawn in thin plates that follow the steps of the body
def mark(part, cells, test):
    q = c / 2; high = {}; out = {}
    for i, j, k in cells: high[j, k] = max(high.get((j, k), -99), i)
    for (j, k), v in high.items():
        for u in (0, 1):
            for w in (0, 1):
                name = test((2 * j + u + .5) * q, (2 * k + w + .5) * q)
                if name and v > 1: out[(v + 1) * 5, 2 * j + u, 2 * k + w] = name; out[-(v + 1) * 5 - 1, 2 * j + u, 2 * k + w] = name
    m.grid(part, out, (c / 5, q, q))
def hollow(y, z):
    for a, b, l, h, core in HOLLOWS:
        u, v = y - Y(a), z - Z(b); r = math.hypot(u / l, v / h)
        if r < 1: return core if core and r < .62 else "Slate"
mark("Torso", torso, hollow); m.grid("Torso", torso, s); m.grid("Tail", tail, s)

# ---- fins, flukes and wisps: bone at the root, ragged ghost light at the tips
def ghost(long, start=.42):
    return lambda a, b: "Bone" if a < long * start * .7 - b * .5 else "BoneDeep" if a < long * start - b * .5 else "Mist" if a < long * (start + .24) - b * .6 else "Cyan"
FIN = [(-1, -1.5), (-1, 1.5), (3, 2.3), (7, 2.5), (10.5, 1.9), (13.5, .4), (17, -2.6), (13.4, -1.9), (14.4, -4.2), (11, -2.6), (11.2, -4.9), (8, -2.6), (7.6, -3.9), (4.5, -2.0)]
def fin_color(a, b):
    r = abs(a - 7 + b * .4) / 1.7 + abs(b - .3) / 1.0
    return "CyanDeep" if r < .55 else "Slate" if r < 1.05 else ghost(16)(a, b)
q = .8; both_sides(m, "Fin", (4.9, Y(262), Z(596)), flat(FIN, q, fin_color), (q, q, .7), frame((4.9, Y(262), Z(596)), (.56, -.62, -.50), (.12, .62, -.72)))
FLUKE = [(-1, -1.0), (-1, 1.4), (2.5, 2.4), (6, 2.6), (9.5, 1.6), (13, -.8), (10, -.6), (10.6, -2.8), (7.6, -1.6), (7.4, -4.0), (4.8, -2.2), (3.8, -3.4), (2, -1.8)]
both_sides(m, "Fluke", (.7, Y(536), Z(523)), flat(FLUKE, q, ghost(12, .3)), (q, q, .8), frame((.7, Y(536), Z(523)), (.62, -.76, .2), (.76, .62, 0)))
both_sides(m, "Wisp", (3.1, Y(446), Z(564)), flat([(-.8, -.8), (-.8, .8), (1.8, 1.2), (4.6, .2), (3, -.2), (3.4, -1.6), (1.4, -1)], .7, lambda a, b: "Mist" if a < 1 else "Cyan"), (.7, .7, .6), frame((3.1, Y(446), Z(564)), (.35, -.8, -.45), (.1, .5, -.85)))

# ---- the island: rocks, graves, fence posts and the lighthouse
LX, LY = 0, Y(376); GROUND = Z(505)
def rocks(x, y, z):
    a = px(y); u = (a - 370) / 112; edge = 1 - abs(u) ** 2.2
    if edge <= 0: return False
    bump = ((math.floor(x / c) * 5 + math.floor(y / c) * 3) % 7) / 7; wide = 4.6 * edge ** .6 + .8 * bump
    return abs(x) < wide and z < Z(on(TOP, a)) - .16 * x * x + 1.9 * edge ** .7 + 1.0 * bump * edge - .4 and z < GROUND + .5 and z > Z(on(TOP, a)) - .2 * x * x - .9
rock = solid(rocks, (-7, Y(490), Z(560)), (7, Y(250), GROUND + 1), c, lambda x, y, z: ("RockLight", "Rock", "RockDeep", "Rock")[(math.floor(abs(x) / c) * 3 + math.floor(y / c) * 5 + math.floor(z / c) * 7) % 4])
m.part("Island", (0, LY, GROUND - 1)); m.grid("Island", rock, s)
def box(part, x, y, z, w, d, h, name, turn=0): m.grid(part, {(0, 0, 0): name}, (w, d, h), Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation((-w / 2, -d / 2, 0)))
def slab(part, half, low, tall, name, e=.62, dy=0, corner=0):  # an eight-sided layer made of blocks
    n = round(half / e); k = round(tall / e)
    m.grid(part, {(i, j, z): name for i in range(-n, n) for j in range(-n, n) for z in range(k) if abs(i + .5) + abs(j + .5) < 2 * n - corner}, (e, e, tall / k), Matrix.Translation((0, LY + dy, low)))
G = GROUND
slab("Island", 2.5, G - .6, 1.3, "RockDeep", corner=1); slab("Island", 1.86, G + .7, 1.86, "Rock", corner=1); slab("Island", 1.55, G + 2.5, 1.86, "Rock", .775 / 1.25, corner=1)
slab("Island", 2.48, G + 4.3, .62, "RockDeep", corner=1)                                                   # the gallery
LAMP = G + 4.9; TALL = 2.6
for i in (-1, 1):
    for j in (-1, 1): box("Island", i * 1.45, LY + j * 1.45, LAMP, .5, .5, TALL, "RockDeep")
slab("Island", 2.48, LAMP + TALL, .62, "RockDeep", corner=1); slab("Island", 1.86, LAMP + TALL + .6, .62, "Rock", corner=1); slab("Island", 1.24, LAMP + TALL + 1.2, .62, "RockDeep"); slab("Island", .62, LAMP + TALL + 1.8, .8, "Rock")
box("Island", 0, LY, LAMP + TALL + 2.5, .45, .45, 1.4, "RockLight"); box("Island", 0, LY, LAMP + TALL + 3.0, 1.1, 1.1, .45, "RockLight")
for turn in range(4):                                       # a lit window on every side
    f = Matrix.Translation((0, LY, G + 1.1)) @ Matrix.Rotation(math.pi / 2 * turn, 4, "Z") @ Matrix.Translation((0, 1.86, 0))
    m.grid("Island", {(i, 0, k): "Glow" for i in (-1, 0) for k in range(4)}, (.45, .2, .5), f); m.grid("Island", {(0, 0, 0): "Glow"}, (.45, .2, .4), f @ Matrix.Translation((-.225, 0, 2.0)))
    m.grid("Island", {(0, 0, 0): "Ink"}, (.18, .28, 2.0), f @ Matrix.Translation((-.09, 0, 0)))
for x in (-3.6, 3.6):
    for y, t in ((4.6, 2.2), (0, 2.8), (-4.6, 2.2)):                                            # iron posts with spikes, and the rails between them
        low = G - 1.8; box("Island", x, LY + y, low, .8, .8, t + 1.8, "RockDeep"); box("Island", x, LY + y, low + t + 1.8, 1.3, 1.3, .5, "RockLight"); box("Island", x, LY + y, low + t + 2.3, .8, .8, .7, "Rock"); box("Island", x, LY + y, low + t + 3.0, .4, .4, .8, "RockLight")
    for z in (.5, 1.5): box("Island", x, LY, G + z, .35, 9.2, .35, "RockLight")
for x, y in ((-1.5, 5.6), (1.7, 7.2), (-1.0, -5.6), (1.5, -7.0)):                                             # gravestones
    low = Z(on(TOP, px(LY + y))) + .2; box("Island", x, LY + y, low, 1.5, .7, 2.6, "RockLight"); box("Island", x, LY + y, low + 2.6, .9, .7, .5, "RockLight")

# ---- the lamp and its beam: solid steps that get wider, white in the middle
m.part("Lamp", (0, LY, LAMP + TALL / 2)); MIDDLE = LAMP + TALL / 2
box("Lamp", 0, LY, LAMP - .1, 1.6, 1.6, TALL + .2, "Light"); box("Lamp", 0, LY, LAMP + .4, 2.1, 2.1, TALL - .8, "Glow")
def ray(x, a, b, wide, tall, name, way): m.grid("Lamp", {(0, 0, 0): name}, (wide, b - a, tall), Matrix.Translation((x - wide / 2, LY + (a if way > 0 else -b), MIDDLE - tall / 2)))
def beam(way, steps, long):
    """It fans out in steps and ends in three rays of light."""
    for a, b, wide in steps: tall = .8 + wide * .24; ray(0, a, b, wide, tall, "Glow", way); ray(0, a, b - .4, wide * .5, tall + .35, "Light", way)
    _, a, wide = steps[-1]; tall = 1.1 + wide * .24
    for x, reach, w, name in ((0, long, wide * .5, "Light"), (wide * .58, long * .6, wide * .36, "Glow"), (-wide * .58, long * .6, wide * .36, "Glow")): ray(x, a - .5, a + reach, w, tall + .5 if x == 0 else tall, name, way)
beam(-1, [(.9, 3.0, 1.4), (3.0, 5.4, 2.7), (5.4, 8.6, 4.2)], 3.8); beam(1, [(.9, 3.2, 1.5)], 1.2)

# ---- chains: every link is its own piece, turned a quarter from the one before
LINK = 2.0; w = .42
RING = {(i, j, 0): "RockLight" if j == 1 else "Rock" for i in range(6) for j in range(3) if not (j == 1 and 0 < i < 5)}
for name, (_, start, links) in CHAINS.items():
    for side, g in (("Right", Matrix.Identity(4)), ("Left", MIRROR)):
        p = Vector(start)
        for j, d in enumerate(links):
            d = Vector(d).normalized(); up = Vector((1, 0, 0)) if j % 2 else Vector((0, -d.z, d.y)); part = f"{side}{name}{j + 1}"; m.part(part, (g @ Matrix.Translation(p)).translation)
            m.grid(part, RING, (w, w, w), g @ frame(p, d, up) @ Matrix.Translation((-w, -1.5 * w, -w / 2))); p = p + d * (LINK - w)
