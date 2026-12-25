"""Reef Royal, a smiling bunny sea slug with coral antlers. Sheet 09-Secret-and-Forgotten/73-75-Secret.png, row 1."""
BRANCHES, FEATHERS = [], []      # filled while modeling: what folds, around which axis and when


def KIND(r):
    """A slug that gathers itself into a bud, then blooms: antler branches open from base to tip, the ears perk up and the gills fan out."""
    X, Y, Z, limb, hinge, ripple, path = (r[k] for k in ("X", "Y", "Z", "limb", "hinge", "ripple", "path")); beat = math.tau
    bud = lambda out=1.9, over=-.14: path(4, (.45, 0), (.62, -.07), (1.35, 1), (out, 1), (out + .42, over), (out + .8, .04), (out + 1.1, 0))
    nod = path(4, (.4, 0), (1.35, 1), (1.85, 1), (2.2, -.55), (2.7, .1), (3.0, 0))
    fins = [hinge("Face", "Head", Y, [(X, -7, 0, nod), (Y, 3, .3), (X, 2, 1.2)], [(Z, -.14, 0, nod)])]      # first, because the ears hang on it
    for side, m, late in (("Right", 1, 0), ("Left", -1, .35)):
        fins.append(ripple(side + "Frill", "Body", X * m, (9, 12, 14, 14, 13, 12), lag=.75, delay=late))
        # ears: they droop back while the bud closes, then perk up. The left one is too heavy and flops over late
        droop = path(4, (.4, 0), (1.4, 1), (1.85, 1), (2.15, -.35), (2.5, .08), (2.8, 0))
        flop = path(4, (2.45, 0), (2.62, -.1), (2.95, 1), (3.12, .8), (3.3, .92), (3.75, -.12), (4.1, 0))
        ear = limb(side + "Ear", "Face", Z, [(X, 3, 4, .5 + late), (Y, 2.5 * m, 3 * m, late)], bones=3, lag=.6)
        for j, b in enumerate(ear["bones"]):
            b["moves"].append((X, 15, .22 * j + late * .4, droop))
            if m < 0: b["moves"] += [(X, -(6, 34, 38)[j], .3 * j, flop), (Y, -(8, 14, 12)[j], .3 * j, flop)]
        fins.append(ear)
        for name, parent, axis, degrees, order in BRANCHES:
            turn = Vector((axis.x, axis.y * m, axis.z * m)); sway = Vector((0, 1, 0)) * m
            fins.append(hinge(side + name, side + parent if parent != "Body" else parent, Z, [(turn, degrees, .19 * beat * order + late * .5, bud()), (sway, 2, .5 * order + late), (X, 1.6, .5 * order + 1 + late)]))
    for name, axis, degrees, order in FEATHERS:
        fins.append(hinge(name, "Spine1", Z, [(axis, degrees, .5 * order, bud(2.25, -.2)), (axis, 4, 1.1 * order), (Z, 3, .8 * order + 1)]))
    return dict(spine=["Head", "Body", "Spine1", "Spine2"], axis=X, wave=.8, turn=(1.5, 2, 7), lobes=None, seconds=1.8, beats=4, bob=.08, roll=1.5, fins=fins)


m = StudModel("ReefRoyal", [("Face", "FFECD2", True), ("Cream", "FFE0BA", True), ("CreamDeep", "EFBF98", True), ("Magenta", "B0107A", True), ("MagentaDeep", "8A0862", True), ("Pink", "F4519B", True), ("PinkDeep", "D02A80", True),
    ("Coral", "F53F3B", True), ("CoralDeep", "D22A30", True), ("CoralLight", "FF6B5C", True), ("Feather", "FBF4FC", True), ("Lilac", "E6D3EE", True), ("LilacDeep", "BFA0D2", True),
    ("Gold", "FFC629", True), ("GoldDeep", "EFA10F", True), ("Ink", "14183A", False)], OUT)
c = .28; s = (c, c, c); S = 88
Y = lambda px: (410 - px) / S            # pixels of the enlarged side view to studs
Z = lambda py: (550 - py) / S
def on(table, v):
    if v <= table[0][0]: return table[0][1]
    return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if v <= e), table[-1][1])


def sweep(path, e, color):
    """Square steps along a path of (x, y, z, blocks thick). color: a function of how far along it is, 0 to 1."""
    cells = {}; pts = [(Vector(p[:3]), p[3]) for p in path]; total = sum((b[0] - a[0]).length for a, b in zip(pts, pts[1:])); done = 0
    for (a, na), (b, nb) in zip(pts, pts[1:]):
        long = (b - a).length; steps = max(2, int(long / e * 4))
        for t in range(steps + 1):
            t /= steps; n = max(1, round(na + (nb - na) * t)); lo = [round(v / e - n / 2) for v in a.lerp(b, t)]
            for i in range(n):
                for j in range(n):
                    for k in range(n): cells[lo[0] + i, lo[1] + j, lo[2] + k] = color((done + long * t) / total)
        done += long
    return cells

# ---- the rim of the skirt: one long, calm wave from the back round to the head. It sets the waves of everything below it too
WAVES = 3.5; EDGE = []
for q in range(161):
    a = math.radians(158) * q / 160; EDGE.append((3.5 * math.sin(a) ** .85 if a else 0, -.95 - (3.75 if a < math.pi / 2 else 3.35) * math.cos(a)))
ARC = [0]
for p, q in zip(EDGE, EDGE[1:]): ARC.append(ARC[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
WAVE = [math.cos(l / ARC[-1] * math.tau * WAVES) for l in ARC]
def wave(y): return on([(e[1], w) for e, w in zip(EDGE, WAVE)], y)

# ---- mantle: a round dome, highest behind the ears
TOP = [(-4.2, 1.3), (-3.8, 1.95), (-3.2, 2.5), (-2.3, 3.05), (-1.3, 3.55), (-.3, 3.95), (.6, 4.2), (1.4, 4.2), (2.1, 3.8), (2.6, 3.0), (2.9, 2.2)]
WIDE = [(-4.2, .6), (-3.8, 1.35), (-3.2, 1.9), (-2.3, 2.35), (-1.2, 2.6), (.2, 2.6), (1.2, 2.4), (2.1, 1.95), (2.9, 1.2)]
LOW = 1.1
def dome(x, y, z):
    h, w = on(TOP, y) - LOW, on(WIDE, y); return z > LOW - .3 and (abs(x) / w) ** 2.1 + (max(0, z - LOW) / h) ** 2.1 <= 1
torso = solid(dome, (-2.7, -4.2, .8), (2.7, 2.9, 4.2), c, lambda x, y, z: "Magenta" if z > 1.6 else "PinkDeep")

# ---- foot: a cream sole with a soft wave along its top, under a plain pink band
FOOT = [(-4.1, .7), (-3.8, 1.35), (-3.0, 2.1), (-1.5, 2.55), (.5, 2.5), (1.8, 2.0), (2.5, 1.5), (2.9, .9)]
def foot(x, y, z): return -4.1 < y < 2.9 and 0 <= z < 1.5 and abs(x) < on(FOOT, y) - (c if z > .56 + .28 * wave(y) else 0)
def sole(x, y, z): return "PinkDeep" if z > .56 + .28 * wave(y) else "Cream"
base = solid(foot, (-2.8, -4.3, 0), (2.8, 3.3, 1.6), c, sole)
torso = {**base, **torso}
knob = ball((0, -2.5, 2.95), (.5, .55, .5), c, lambda x, y, z: "Cream" if z > 3.0 else "Magenta")
torso = {**knob, **torso, **{b: v for b, v in knob.items() if v == "Cream"}}
m.part("Torso", (0, -.5, 1.5))
DISC = [". S S .", "S S S S", "S S S S", ". S S ."]
def flatten(part):
    """Plates from eyes() are four thin layers. One deep block per pixel looks the same and has far fewer triangles."""
    m.parts[part] = (m.parts[part][0], [({b: v for b, v in q.items() if b[2] == 0}, Vector((scale.x, scale.y, .4)), f @ Matrix.Translation((0, 0, -.3))) for q, scale, f in m.parts[part][1]])
for y, z, size in ((1.65, 2.75, .7), (.55, 3.2, 1.1), (-.55, 2.45, .8), (-1.6, 2.95, 1.0), (-2.85, 2.2, .75)):      # raised round spots
    h, w = on(TOP, y) - LOW, on(WIDE, y); v = (z - LOW) / h; x = w * (1 - v ** 2.1) ** (1 / 2.1)
    eyes(m, "Torso", torso, c, at=(x, y, z), out=(x / w / w, .2 * (y > 1) - .22 * (y < -1), v / h), size=size, pattern=DISC, colors={"S": "Cream"})
flatten("Torso"); m.grid("Torso", torso, s)
paws = ball((.74, 3.75, .46), (.52, .72, .47), .24, "Cream")
m.part("Head", (0, 2.2, 1.8)); m.grid("Head", {**paws, **mirrored(paws)}, (.24, .24, .24)); m.grid("Head", ball((0, 2.9, .9), (1.0, .75, .6), c, "PinkDeep"), s)

# ---- skirt: a pink sheet with one thick cream edge
def skirt():
    cells, tops = {}, {}
    for t in range(0, 61):
        t /= 60
        for (x, y), w in zip(EDGE, WAVE):
            reach = .68 + .32 * t; i, j = math.floor(x * reach / c), math.floor((-.95 + (y + .95) * reach) / c)
            if i >= 0 and ((i, j) not in tops or tops[i, j][1] < t): tops[i, j] = (2.02 - .5 * t ** 1.4 + .36 * w * t ** 1.2, t)
    around = lambda q: ((q[0] + 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1), (q[0] - 1, q[1]))
    rim = {q for q, (z, t) in tops.items() if t > .5 and any(o not in tops and o[0] >= 0 for o in [*around(q), (q[0] + 1, q[1] + 1), (q[0] + 1, q[1] - 1)])}
    for q in rim:                                                      # the edge gets its height from the smooth wave, so its steps are even
        x, y = (q[0] + .5) * c, (q[1] + .5) * c; n = min(range(161), key=lambda n: (EDGE[n][0] - x) ** 2 + (EDGE[n][1] - y) ** 2); tops[q] = (1.52 + .36 * WAVE[n], 1)
    for (i, j), (z, t) in tops.items():
        k = round(z / c); near = [round(tops[q][0] / c) for q in around((i, j)) if q in tops and ((i, j) not in rim or q in rim)]
        for q in range(min([k - 2] + [v - 1 for v in near if v < k]), k): cells[i, j, q] = "Cream" if (i, j) in rim else "Pink"
    return cells
frill = skirt()
m.part("RightFrill", (1.35, -.9, 1.8)); m.grid("RightFrill", frill, s); m.part("LeftFrill", (-1.35, -.9, 1.8)); m.grid("LeftFrill", mirrored(frill), s)

# ---- face
HY, HZ = 3.0, 2.42; e = .24; E3 = (e, e, e)
head = ball((0, HY, HZ), (1.8, 1.62, 1.56), e, "Face", power=2.0)
m.part("Face", (0, 2.1, 1.9))
STAR = [". . . . G . . . .", ". . . . G . . . .", ". . . G G G . . .", "G G G G G G G G G", ". G G G G G G G .", ". . G G G G G . .", ". . G G G G G . .", ". G G D . D G G .", ". D . . . . . D ."]
HAPPY = [". . I I I I I I . .", ". I I I I I I I I .", "I I I . . . . I I I", "I I . . . . . . I I", "I . . . . . . . . I"]
eyes(m, "Face", head, e, at=(1.6, 3.0, 2.0), out=(.9, .42, 0), size=1.08, pattern=STAR, colors={"G": "Gold", "D": "GoldDeep"})
eyes(m, "Face", head, e, at=(.8, 4.2, 2.68), out=(.48, .87, .1), size=.44, pattern=HAPPY)
flatten("Face")
mouth(m, "Face", head, e, z=2.12, pattern=["X.......X", "XX.....XX", ".XXXXXXX.", "...XXX..."], size=.09)
m.grid("Face", head, E3)

# ---- ears: cream inside, magenta behind
LEAF = [(a * 1.56, b * 1.5) for a, b in [(0, -.26), (0, .26), (.5, .46), (1.1, .6), (1.6, .56), (2.05, .34), (2.35, 0), (2.05, -.34), (1.6, -.56), (1.1, -.6), (.5, -.46)]]
def ear():
    out = flat(LEAF, e, "Magenta", 1); on_ = {(i, j) for i, j, _ in out}; cells = {}
    for i, j in on_:
        inner = all((i + a, j + b) in on_ for a, b in ((1, 0), (0, 1), (0, -1))); cells[i, j, 0] = "Face" if inner else "Magenta"; cells[i, j, -1] = "Magenta"
        if inner: cells[i, j, -2] = "MagentaDeep" if abs(j + .5) < 1 else "Magenta"
    return cells
EAR = Vector((.22, -.5, .92))
both_sides(m, "Ear", (.72, 2.7, 3.75), ear(), (e, e, .17), frame((.7, 2.75, 3.6), EAR, Vector((.72, .6, .4)).cross(EAR)))

# ---- coral antlers. Each branch is its own part, so it can fold along the stem
red = lambda t: "CoralDeep" if t < .12 else "Coral" if t < .86 else "CoralLight"
def branch(name, parent, points, to, order, share=.8, degrees=None):
    """points: (x, y, z, blocks). to: the direction it folds to."""
    cells = sweep(points, h, (lambda t: "Coral") if name in ("Antler",) else red); at = points[0][:3]
    m.part("Right" + name, at); m.grid("Right" + name, cells, (h, h, h)); m.part("Left" + name, (-at[0], *at[1:])); m.grid("Left" + name, mirrored(cells), (h, h, h))
    d = (Vector(points[-1][:3]) - Vector(at)).normalized(); to = Vector(to).normalized(); BRANCHES.append((name, parent, d.cross(to).normalized(), degrees or math.degrees(d.angle(to)) * share, order))
h = .24
T = [(.6, .9, 3.8), (.95, .5, 4.7), (1.5, -.2, 4.95), (2.2, -1.2, 5.3), (2.95, -1.8, 6.1), (3.4, -2.0, 7.3)]
stem = (.45, -.75, .6); tip = (.35, -.35, .9)
branch("Antler", "Body", [(*T[0], 3), (*T[1], 3), (*T[2], 2), (*T[3], 2)], (.0, -.5, .9), 0, .75)
branch("BranchA", "Antler", [(1.05, .55, 4.75, 2), (1.9, .8, 5.40, 2), (2.7, 1.3, 6.10, 2)], stem, .6)
branch("BranchF", "BranchA", [(1.8, .75, 5.30, 2), (1.45, .5, 6.50, 2)], (.8, .1, .5), 1.4)
branch("BranchB", "Antler", [(1.5, -.2, 4.95, 2), (1.1, -1.1, 4.60, 2), (.75, -1.8, 4.70, 2)], stem, 1)
branch("BranchD", "Antler", [(2.1, -1.0, 5.25, 2), (3.0, -1.4, 5.05, 2), (3.9, -1.6, 5.30, 2)], tip, 1.6)
branch("AntlerTop", "Antler", [(*T[3], 2), (*T[4], 2), (*T[5], 2)], stem, 2, .6)
branch("BranchC", "AntlerTop", [(2.4, -1.4, 5.50, 2), (2.2, -1.2, 6.70, 2)], tip, 2.6)
branch("BranchE", "AntlerTop", [(2.9, -1.8, 6.05, 2), (3.1, -2.9, 6.70, 2)], tip, 3.2)

# ---- gills: a fan of feathers
g = .26; ROOT = Vector((0, -2.65, 3.1)); GATHER = Vector((0, -.72, .7)).normalized()
def feather(long, wide):
    poly = [(0, -.14), (0, .14), (long * .3, wide * .36), (long * .6, wide * .5), (long * .84, wide * .3), (long, 0), (long * .84, -wide * .3), (long * .6, -wide * .5), (long * .3, -wide * .36)]
    return flat(poly, g, lambda a, b: "LilacDeep" if a < .5 else "Lilac" if b < 0 else "Feather", 1)
def plume(name, turn, rise, long, wide, order, sides=True):
    a, b = math.radians(turn), math.radians(rise); d = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)))
    n = Vector((.75, 0, .66)) if sides else Vector((0, .4, 1)) if rise > 60 else Vector((0, 0, 1)); at = ROOT + d * .1; f = frame(at, d, n.cross(d))
    axis = d.cross(GATHER).normalized(); fold = math.degrees(d.angle(GATHER)) * .72; cells = feather(long, wide)
    if sides:
        both_sides(m, name, at, cells, (g, g, .26), f)
        FEATHERS.append(("Right" + name, axis, fold, order)); FEATHERS.append(("Left" + name, Vector((axis.x, -axis.y, -axis.z)), fold, order + .3))
    else: m.part(name, at); m.grid(name, cells, (g, g, .26), f); FEATHERS.append((name, axis, fold, order))
plume("PlumeTop", 0, 72, 2.9, 1.4, 0, False); plume("PlumeBack", 0, 30, 3.0, 1.4, 1.2, False)
plume("Plume1", 22, 58, 2.9, 1.35, .4); plume("Plume2", 24, 38, 3.0, 1.35, .8); plume("Plume3", 28, 18, 2.9, 1.35, 1.2); plume("Plume4", 70, 40, 2.7, 1.3, 1.6); plume("Plume5", 62, 14, 2.6, 1.3, 2)
