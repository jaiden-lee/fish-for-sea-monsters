"""Sunforge, a volcano mantis shrimp with two hammer fists. Sheet 09-Secret-and-Forgotten/76-78-Secret.png, row 3."""
S = 57
Y = lambda px: (870 - px) / S            # pixels of the side view at triple size, to studs
Z = lambda py: (560 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
# the back plates: front edge, back edge, and the part they ride on
PLATES = [(872, 1035, "Chassis"), (1035, 1195, "Chassis"), (1195, 1345, "Chassis"), (1345, 1475, "Abdomen"), (1475, 1590, "Abdomen")]


def KIND(r):
    """A stiff armored front and a tail end that curls. Legs paddle in a wave, feelers trail and each eye looks around on its own.
    Once per loop comes the forge strike: both fists rise high over the head and hold, then the right one slams down, then the left, and the whole
    front dips on each hit. The hits roll down the back as the plates lift off the lava, one after the other, and the tail fan spreads wide."""
    X, Y, Z, path, hinge, limb, pair, feather = (r[k] for k in ("X", "Y", "Z", "path", "hinge", "limb", "pair", "feather")); B = 5
    HITS = {"Right": 2.72, "Left": 3.24}
    brace = path(B, (.7, 0), (1.9, 1), (2.5, 1), (2.74, -1), (2.96, -.35), (3.26, -1.25), (3.6, .15), (4.1, 0))
    jolt = path(B, (2.74, 0), (2.88, .4), (3.08, .2), (3.24, .25), (3.44, 1), (3.9, .95), (4.5, 0))
    flare = path(B, (.3, 0), (2.4, -.25), (3.4, -.1), (4.0, 1), (4.45, 1), (5.0, .1))
    one = lambda part, name, parent, facing, moves: dict(part=part, shape="hinge", facing=facing, wave=math.sin, bones=[dict(name=name, parent=parent, moves=moves)])
    fins = [one("Torso", "Chassis", "Body", Y, [(X, 6.5, 0, brace), (X, 1.2, 0)]), hinge("Abdomen", "Chassis", -Y, [(X, 4, .9), (X, 5, .5, brace)]), hinge("Tail", "Abdomen", -Y, [(X, 7, 1.7)]),
            one("Head", "Face", "Chassis", Y, [(X, 6, .2, brace), (X, 2, .5), (Z, 2.5, 1)])]
    for side, k in (("Right", 1), ("Left", -1)):
        h = HITS[side]; swing = path(B, (.7, 0), (1.85, .98), (h - .4, 1), (h - .23, 1.06), (h, -.14), (h + .16, -.03), (h + .32, -.09), (h + 1.0, 0)); out = path(B, (.5, 0), (1.35, 1), (h - .14, 1), (h + .12, .1), (h + .5, 0)); idle = 0 if k > 0 else 1.3
        fins += [hinge(side + "Arm", "Chassis", Y, [(Z, -14 * k, 0, out), (X, 92, 0, swing), (X, 3, .3 + idle)]), hinge(side + "Forearm", side + "Arm", Y, [(Z, -27 * k, 0, out), (X, 18, 0, swing), (X, 4, .9 + idle), (Z, 3 * k, idle)], slides=[(Y, 1.1, 0, swing)]),
                 hinge(side + "Fist", side + "Forearm", Y, [(Z, 27 * k, 0, out), (X, -82, 0, swing), (X, 4, 1.6 + idle)], slides=[(Y, .6, 0, swing)])]
        for i in range(3):
            n = f"{side}Leg{i + 1}"; p = (2 - i) * 1.25 + (0 if k > 0 else math.pi); up = lambda x: feather(x + 2.9)
            fins.append(dict(part=n, shape="limb", facing=-Z, wave=math.sin, bones=[dict(name=n + "1", parent="Body", moves=[(X, 15, p), (Y, -13 * k, p, up)]), dict(name=n + "2", parent=n + "1", moves=[(X, 11, p + .7), (Y, 11 * k, p + .3, up)])]))
    fins += [hinge(f"Plate{i + 1}", q[2], -Y, [(X, -30, .8 * i, jolt), (X, -2, .7 * i, feather)], slides=[(Z, .75, .8 * i, jolt)]) for i, q in enumerate(PLATES)]
    look = {"Right": path(B, (.2, 0), (.5, 1), (1.3, 1), (1.6, -.6), (2.4, -.6), (2.7, .2), (3.6, .2), (3.9, -1), (4.6, -1)), "Left": path(B, (.6, 0), (.9, -1), (1.9, -.8), (2.2, .5), (3.0, .5), (3.3, 0), (4.2, .9), (4.7, .9))}
    tip = {"Right": path(B, (.4, 0), (.8, .8), (1.8, -.7), (2.6, 1), (3.4, 0), (4.4, -.6)), "Left": path(B, (.2, .5), (1.2, -.8), (2.0, .6), (2.8, 1), (3.7, -.7), (4.5, .3))}
    fins += [hinge(side + "Eye", "Face", Z, [(Z, 20, 0, look[side]), (X, 12, 0, tip[side])]) for side in ("Right", "Left")]
    fins += [*pair(hinge, "Mandible", "Face", -Z, [(Y, -10, 0, feather), (X, 5, 1)]),
             *[dict(part=side + "Feeler", shape="limb", facing=Z, wave=math.sin, bones=[dict(name=f"{side}Feeler{j + 1}", parent=f"{side}Feeler{j}" if j else "Face", moves=[
                 (X, 3 + 3 * j, .3 + .8 * j + late), (Y, k * (4 + 3 * j), 1.3 + .8 * j + late), (X, -6 - 3 * j, .5 + .5 * j, brace)]) for j in range(4)]) for side, k, late in (("Right", 1, 0), ("Left", -1, .5))],
             *pair(limb, "Whisker", "Face", Y, [(X, 7, 5, .8), (Z, 6, 5, 0)], bones=3, lag=.8),
             *pair(hinge, "FanA", "Tail", -Y, [(Z, 20, .1, flare), (X, 5, 1.8)]), *pair(hinge, "FanB", "Tail", -Y, [(Z, 40, .3, flare), (X, 7, 2.3), (Y, 12, .3, flare)])]
    return dict(spine=["Head", "Body"], beats=B, wave=0, turn=(0, 0, 0), lobes=None, seconds=1.4, bob=.14, roll=2, fins=fins,
        rise=(.8, 0, path(B, (.7, .5), (2.0, 1), (2.5, 1), (2.76, .1), (2.96, .4), (3.28, 0), (3.8, .6), (4.3, .5))))


m = StudModel("Sunforge", [("Night", "2B2138", True), ("Plum", "493459", True), ("PlumLight", "6A4B7C", True), ("Wine", "74223F", True), ("Crimson", "A9203A", True), ("Red", "D8483F", True), ("Salmon", "EE6A50", True), ("Orange", "FF7A18", True),
    ("Yellow", "FFC90F", True), ("Lava", "FFE04A", True), ("Panel", "B02A1C", False), ("Anvil", "FFD61F", False), ("EyeRim", "F0521E", False), ("EyeGlow", "FFCF14", False), ("EyeHot", "FFF8B8", False), ("Ink", "1C1428", False)], OUT)
c = .6; s = (c, c, c)
def on(table, v):                         # read a value between two entries of a table
    return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])
def bar(p, q, sizes, color, c=c):
    """A straight bar of blocks. sizes: how many blocks thick, from start to end."""
    cells = {}; p, q = Vector(p) / c, Vector(q) / c; count = 60
    for t in range(count + 1):
        w = sizes[min(len(sizes) - 1, int(t / count * len(sizes)))]; at = p.lerp(q, t / count); lo = [round(v - w / 2) for v in at]
        for i in range(w):
            for j in range(w):
                for k in range(w): cells.setdefault((lo[0] + i, lo[1] + j, lo[2] + k), color(t / count))
    return cells
def two(name, pivot, cells, size=s):
    m.part("Right" + name, pivot); m.grid("Right" + name, cells, size); m.part("Left" + name, (-pivot[0], *pivot[1:])); m.grid("Left" + name, mirrored(cells), size)

def far(lines, a, b):
    """Distance from a point to the nearest of these lines."""
    best = 99; p = Vector((a, b))
    for l in lines:
        for p0, p1 in zip(l, l[1:]):
            p0 = Vector(p0); d = Vector(p1) - p0; best = min(best, (p - p0 - d * min(1, max(0, (p - p0).dot(d) / (d.length_squared or 1)))).length)
    return best

def paint(part, cells, color, solid_, skip=None):
    """Lays thin half-size plates on every open face of `cells`, so a line stays whole where it climbs over steps. color: (x, y, z) -> name or None. skip: a hidden direction, as (axis, way)."""
    for axis in (0, 1, 2):
        a, b = [q for q in range(3) if q != axis]; out = {}
        for q in cells:
            for way in (1, -1):
                n = list(q); n[axis] += way
                if tuple(n) in solid_ or (axis, way) == skip: continue
                for i in (0, 1):
                    for j in (0, 1):
                        p = [0, 0, 0]; p[a] = (q[a] + .25 + i / 2) * c; p[b] = (q[b] + .25 + j / 2) * c; p[axis] = (q[axis] + (way > 0)) * c
                        name = color(*p)
                        if name: g = [0, 0, 0]; g[a], g[b], g[axis] = 2 * q[a] + i, 2 * q[b] + j, (q[axis] + 1) * 8 if way > 0 else q[axis] * 8 - 1; out[tuple(g)] = name
        half = [c / 2] * 3; half[axis] = c / 8
        while out:                                                                         # join equal neighbors into one box: far fewer triangles
            g = min(out); name = out[g]; at = lambda i, j: tuple(g[q] + (i if q == a else j if q == b else 0) for q in range(3)); best = []
            for first in (0, 1):
                n = [1, 1]
                for d in (first, 1 - first):
                    while n[d] < 10 and all(out.get(at(*((n[0], i) if d == 0 else (i, n[1])))) == name for i in range(n[1 - d])): n[d] += 1
                best.append((n[0] * n[1], *n))
            _, w, h = max(best)
            for i in range(w):
                for j in range(h): del out[at(i, j)]
            if w * h == 1: continue               # a lone speck
            box = list(half); box[a] *= w; box[b] *= h
            m.grid(part, {(0, 0, 0): name}, box, Matrix.Translation([g[q] * half[q] for q in range(3)]))

# ---- core: lava on top, dark plates below the zigzag seam. ARCH is the line of the back, highest just behind the head
ARCH = [(560, 318), (640, 272), (740, 226), (850, 204), (980, 206), (1100, 226), (1220, 262), (1345, 320), (1475, 402), (1590, 492), (1660, 550)]
LOW = [(600, 480), (680, 540), (800, 610), (900, 640), (1100, 645), (1300, 632), (1420, 610), (1520, 600), (1650, 615)]
WIDE = [(560, 1.3), (640, 2.3), (740, 3.1), (850, 3.5), (1050, 3.5), (1200, 3.25), (1345, 2.8), (1475, 2.3), (1590, 1.8), (1660, 1.4)]     # the armor. The core is narrower
SEAM = [(850, 405), (950, 468), (1035, 405), (1115, 472), (1195, 418), (1270, 488), (1345, 440), (1410, 520), (1475, 478), (1532, 562), (1590, 520), (1660, 580)]
CORE = .85
def body(px): top, low = Z(on(ARCH, px)), Z(on(LOW, px)); return top, low, on(WIDE, px)
def core(x, y, z, less=CORE):
    top, low, w = body(870 - y * S); top -= less; w -= less; h = (top - low) / 2
    return (abs(x) / w) ** 2.4 + (abs(z - low - h) / h) ** 2.4 <= 1
def core_skin(x, y, z):
    px = 870 - y * S; d = z - Z(on(SEAM, px))
    if px < 850:                             # the chest, with glowing chevrons down its front
        v = (Z(400) - z) - abs(x) * .9
        return "Yellow" if abs(x) < 1.6 and px < 830 and v > 2 and .5 < v % 2.4 < 1.15 else "Night"
    if d > .5: return "Lava"
    if d > -.3: return "Yellow"
    if d > -.9: return "Orange"
    return "Night" if z < Z(560) or abs(x) < 1 else "Plum"
inner = solid(core, (-4, Y(1660), -2), (4, Y(600), 7), c, core_skin); JOINT = round(Y(1345) / c)
torso = {b: v for b, v in inner.items() if b[1] >= JOINT}; abdomen = {b: v for b, v in inner.items() if b[1] < JOINT}
m.part("Torso", (0, Y(1300), Z(560))); m.part("Abdomen", (0, Y(1345), Z(500)))
e = 2 * c; m.grid("Abdomen", solid(lambda x, y, z: core(x, y, z, CORE + .5) and core(x, y, z - .7, CORE), (-4, JOINT * c, -2), (4, JOINT * c + e, 7), e, "Yellow"), (e, e, e), Matrix.Translation((0, .01, 0)))      # keeps the joint closed when it bends

# ---- armor: a hood over the shoulders, then five big plates. Each one flares toward its back edge and hangs over the next
def armor(px, t): top, low, w = body(px); return top + .1 + .75 * t, low, w + .05 + .6 * t
def under(x, y, z, front, back, less=0.):
    """Is this point inside the plate that runs from front to back?"""
    px = 870 - y * S; top, low, w = armor(px, min(1, max(0, (px - front) / (back - front)))); h = (top - low) / 2; w -= less; h -= less
    return (abs(x) / w) ** 2.4 + (abs(z - low - (top - low) / 2) / h) ** 2.4 <= 1
def turn(x, y, z):
    """How far around the back a point is: 0 on the middle line, 5 near the seam."""
    top, low, w = body(870 - y * S); h = (top - low) / 2; return math.degrees(math.atan2(abs(x) / w, (z - low - h) / h)) / 20
def plate_cells(front, back, following, hood=False):
    j0, j1 = round(Y(back) / c), round(Y(front) / c); low = (lambda px: Z(on([(560, 350), (700, 420), (850, 470), (900, 440)], px))) if hood else (lambda px: Z(on(SEAM, px)) + .3)
    def inside(x, y, z):
        px = 870 - y * S; j = math.floor(y / c)
        if z < low(px) or not under(x, y, z, front, back) or core(x, y, z): return False
        if j >= j0: return True
        if following and under(x, y, z, *following): return False                      # the lip that hangs over the next plate, with small points on it
        q = turn(x, y, z); return j == j0 - 1 or abs(x) < .7 or 2.1 < q < 2.6 or q > 4.0
    def skin(x, y, z):
        j = math.floor(y / c)
        return "PlumLight" if j <= j0 else "Plum"
    return solid(inside, (-5, (j0 - 2) * c + .01, -2), (5, j1 * c - .01, 8), c, skin)
hood = plate_cells(560, 872, PLATES[0][:2], True); plates = [plate_cells(a, b, PLATES[n + 1][:2] if n < 4 else None) for n, (a, b, _) in enumerate(PLATES)]

# ---- lava cracks: one big lightning bolt down each side of the back, with forks up to the middle line and down to the seam.
# (pixel along the side view, how far around the back)
BOLT = [(690, 3.3), (790, 1.6), (850, 2.6), (935, 3.5), (1030, 1.7), (1120, 2.9), (1200, 3.7), (1290, 1.7), (1350, 2.6), (1420, 3.5), (1510, 1.7), (1585, 3.0)]
FORKS = [[(790, 1.6), (750, .8)], [(1030, 1.7), (1075, .9), (1050, 0)], [(1120, 2.9), (1165, 1.5), (1150, 0)], [(1290, 1.7), (1255, .8), (1285, 0)], [(1510, 1.7), (1490, 0)],
         [(935, 3.5), (970, 5)], [(1200, 3.7), (1225, 5.2)], [(1420, 3.5), (1395, 5)]]
BOLT, *FORKS = [[(Y(a), q * .95) for a, q in l] for l in (BOLT, *FORKS)]
def lava(x, y, z): q = turn(x, y, z) * .95; return "Yellow" if far([BOLT], y, q) < .4 else "Orange" if far(FORKS, y, q) < .32 else None
everything = {**inner, **hood}
for q in plates: everything.update(q)
torso.update(hood); m.grid("Torso", torso, s); m.grid("Abdomen", abdomen, s); paint("Torso", hood, lava, everything)
for n, ((a, _, _), cells) in enumerate(zip(PLATES, plates)):
    name = f"Plate{n + 1}"; m.part(name, (0, Y(a), Z(on(ARCH, a)) - .6)); m.grid(name, cells, s); paint(name, cells, lava, everything, skip=(1, 1))

# ---- head: a dark pointed shield with a crest, dark cheeks and small red jaws
def helmet(x, y, z):
    px = 870 - y * S; a = abs(x); top = Z(on([(392, 392), (440, 322), (500, 280), (590, 262), (650, 280)], px)); low = Z(on([(392, 415), (440, 425), (520, 440), (650, 440)], px)); w = on([(392, .35), (440, .85), (500, 1.3), (580, 1.85), (650, 1.9)], px); h = (top - low) / 2
    return 392 <= px <= 650 and (a / w) ** 2 + (abs(z - low - h) / h) ** 2 <= 1
head = solid(helmet, (-2, Y(650), 1), (2, Y(392), 6), c, lambda x, y, z: "Night" if z < Z(375) else "PlumLight" if abs(x) < .6 else "Plum")
m.part("Head", (0, Y(620), Z(385))); m.grid("Head", head, s)
for sx in (1, -1):
    guard = flat([(0, -.7), (0, .9), (.9, .8), (2.4, -.3), (1.2, -.7)], .5, lambda u, v: "Plum" if u < 1.2 else "Wine")
    m.grid("Head", guard, (.5, .5, .4), (MIRROR if sx < 0 else Matrix.Identity(4)) @ frame((1.75, Y(585), Z(385)), (.12, -.12, -1), (0, 1, 0)))
two("Mandible", (.55, Y(465), Z(410)), {**bar((.6, Y(465), Z(410)), (.65, Y(425), Z(455)), (2,), lambda t: "Crimson", .4), **bar((.65, Y(425), Z(455)), (.45, Y(400), Z(505)), (2, 1), lambda t: "Red", .4)}, (.4, .4, .4))

# ---- eyes: big glowing balls that turn on their own
DISC = ["..DDDDD..", ".RRYDDDD.", "RRYYYYDDD", "RYYHHYYDD", "RYYHHYYYR", "RYYYYYYYR", "RRYYYYYRR", ".RRYYYRR.", "..RRRRR.."]
for side, sx in (("Right", 1), ("Left", -1)):
    at = Vector((2.05, Y(515), Z(330))); f = (MIRROR if sx < 0 else Matrix.Identity(4)) @ frame(at, (-.72, .69, 0), (0, 0, 1)); e = .7      # disc space: across, up, out
    m.part(side + "Eye", (sx * at.x, at.y, at.z))
    m.grid(side + "Eye", ball((0, 0, 0), 1.4, e, lambda x, y, z: "Night" if z < .5 else "Wine", power=2.4), (e, e, e), f)
    look_at = f @ Matrix.Translation((-.14, -.14, 1.32))
    for n, row in enumerate(DISC):            # joins equal neighbors, which saves triangles
        i = 0
        while i < 9:
            wide = len(row[i:]) - len(row[i:].lstrip(row[i]))
            if row[i] != ".": m.grid(side + "Eye", {(0, 0, 0): {"R": "EyeRim", "Y": "EyeGlow", "H": "EyeHot", "D": "Ink"}[row[i]]}, (.28 * wide, .28, .24), look_at @ Matrix.Translation((.28 * (i - 4), .28 * (4 - n), 0)))
            i += wide

# ---- feelers: long ones sweep back over the body, short ones reach forward
def feeler(points, colors=("Wine", "Red", "Orange", "Yellow"), e=.52):
    """A thin stepped line, one block thick."""
    cells = {}; q = [Vector(p) for p in points]; count = 60 * (len(q) - 1); last = None
    for n in range(count + 1):
        i = min(n // 60, len(q) - 2); at = [math.floor(v / e) for v in q[i].lerp(q[i + 1], (n - 60 * i) / 60)]; t = n / count; name = colors[0 if t < .2 else 1 if t < .42 else 2 if t < .75 else 3]
        for axis in (2, 0, 1):                # one step at a time, so neighbors always share a face
            if last and last[axis] != at[axis]: last[axis] = at[axis]; cells.setdefault(tuple(last), name)
        last = at; cells.setdefault(tuple(at), name)
    return cells
two("Feeler", (.9, Y(565), Z(305)), feeler([(.9, Y(545), Z(300)), (1.7, Y(590), Z(200)), (2.7, Y(690), Z(120)), (3.8, Y(830), Z(75)), (4.9, Y(970), Z(75)), (5.9, Y(1100), Z(125))]), (.52,) * 3)
two("Whisker", (.75, Y(450), Z(320)), feeler([(.7, Y(465), Z(330)), (1.0, Y(415), Z(255)), (1.5, Y(350), Z(205)), (2.1, Y(290), Z(190)), (2.6, Y(250), Z(225))], colors=("Wine", "Wine", "Crimson", "Orange")), (.52,) * 3)

# ---- arms and hammer fists
SHOULDER, ELBOW, WRIST = (2.2, Y(715), Z(430)), (4.6, Y(765), Z(545)), (4.2, Y(590), Z(655))
upper = bar(SHOULDER, ELBOW, (3,), lambda t: "Crimson" if t < .35 else "Salmon"); fore = bar(ELBOW, WRIST, (3,), lambda t: "Orange" if t < .16 else "Red" if t < .7 else "Crimson")
two("Arm", SHOULDER, {b: v for b, v in upper.items() if b not in fore}); two("Forearm", ELBOW, fore)
OUTWARD = Vector((math.sin(math.radians(26)), math.cos(math.radians(26)), -.12)).normalized(); side_ = OUTWARD.cross(Vector((0, 0, 1))).normalized(); f = Matrix((side_, side_.cross(OUTWARD), OUTWARD)).transposed().to_4x4()
f.translation = Vector(WRIST)
def octagon(u, v, r): return max(abs(u), abs(v)) <= r and abs(u) + abs(v) <= r * 1.42
fist = {}; h = .75; LAYERS = [1.5, 1.7, 2.35, 2.75, 2.75, 2.75, 2.75, 2.2]             # in blocks of .6, drawn 25% bigger
for k, rad in enumerate(LAYERS):
    for i in range(-5, 5):
        for j in range(-5, 5):
            u, v = (i + .5) * .6, (j + .5) * .6
            if not octagon(u, v, rad): continue
            if k < 2: name = "Night"
            elif k == 7: name = "Panel"
            elif k == 6: name = "Yellow" if v < -1.1 else "Orange"
            elif k == 5: name = "Night"
            else: name = "PlumLight" if v > 1.7 else "Plum" if v > -1.7 else "Night"
            fist[i, j, k - 1] = name
for i in range(-2, 2): fist[i, 3, 0] = "Yellow" if i in (-1, 0) else "Night"
ANVIL = ["XXXXXXXXXXXX", "XXXXXXXXXXX.", ".XXXXXXXXX..", "....XXXX....", "....XXXX....", "...XXXXXX...", "..XXXXXXXX.."]
both_sides(m, "Fist", WRIST, fist, (h, h, h), f)
for name, g_ in (("RightFist", f), ("LeftFist", MIRROR @ f)):
    for n, row in enumerate(ANVIL): m.grid(name, {(0, 0, 0): "Anvil"}, (.36 * row.count("X"), .36, .14), g_ @ Matrix.Translation((.36 * (row.index("X") - 6), .36 * (3 - n), 7 * h - .02)))

# ---- walking legs
for n, (hip, knee, ankle, toe) in enumerate((((1.7, 950, 520), (3.3, 975, 600), (3.6, 965, 720), (3.3, 925, 850)), ((1.8, 1090, 525), (3.4, 1135, 605), (3.7, 1150, 725), (3.4, 1130, 855)), ((1.7, 1225, 520), (3.1, 1290, 600), (3.4, 1325, 720), (3.1, 1335, 845)))):
    a, b, d, e = ((x, Y(u), Z(v)) for x, u, v in (hip, knee, ankle, toe))
    leg = {**bar(d, e, (2, 2, 1), lambda t: "Wine" if t < .25 else "Red"), **bar(b, d, (2,), lambda t: "Orange" if t < .2 else "Plum"), **bar(a, b, (2,), lambda t: "Salmon" if t > .25 else "Crimson")}
    two(f"Leg{n + 1}", a, leg)

# ---- tail: a dark root and a fan of five burning blades
def blade(long, wide):
    def color(u, v):
        t = u / long; return "Yellow" if t > .84 or abs(v) > wide * .62 and t > .5 else "Orange" if t > .7 else "Red" if t > .48 else "Crimson" if t > .25 else "Wine"
    return slab([(-.3, -.4 * wide), (-.3, .4 * wide), (long * .55, wide), (long * .82, wide), (long, .25 * wide), (long, -.25 * wide), (long * .82, -wide), (long * .55, -wide)], .6, color)
def slab(poly, c, color):
    """A flat shape, one block thick at its edge and two in the middle."""
    return flat(poly, c, color, thick=2)
DOWN = -.8
m.part("Tail", (0, Y(1560), Z(535)))
root = solid(lambda x, y, z: (abs(x) / 1.7) ** 3 + (abs(z - Z(560) - .2) / .95) ** 3 <= 1, (-2, Y(1650), -2), (2, Y(1540), 2), c, "Plum")
m.grid("Tail", {b: v for b, v in root.items() if b not in inner}, s)
m.grid("Tail", blade(5.4, 1.4), (.6, .6, .36), frame((0, Y(1610), Z(560)), (0, -1, DOWN), (1, 0, 0)))
for name, x, out, long in (("FanA", .8, .5, 5.1), ("FanB", 1.2, 1.15, 4.5)):
    both_sides(m, name, (x, Y(1605), Z(562)), blade(long, 1.2), (.6, .6, .36), frame((x, Y(1605), Z(566 if name == "FanA" else 574)), (out, -1, DOWN - .1), (1, out, 0)))
