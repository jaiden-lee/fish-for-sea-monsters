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


m = StudModel("ReefRoyal", [("Face", "FFECD2", True), ("Cream", "FFE0BA", True), ("Magenta", "B0107A", True), ("Pink", "F4519B", True), 
    ("Coral", "F53F3B", True), ("CoralDeep", "D22A30", True), ("CoralLight", "FF6B5C", True), ("Feather", "FBF4FC", True), ("Lilac", "E6D3EE", True), 
    ("Gold", "FFC629", False), ("Ink", "14183A", False)], OUT)


def bar(a, b, wide, n, color, deep=None):
    """A row of n blocks from a to b, with its frame. color: one name, or one per block."""
    a, b = Vector(a), Vector(b); d = b - a; side = d.cross(Vector((0, 0, 1)) if abs(d.normalized().z) < .8 else Vector((0, 1, 0)))
    return {(i, 0, 0): color if isinstance(color, str) else color[i] for i in range(n)}, (d.length / n, wide, deep or wide), frame(a, d, side) @ Matrix.Translation((0, -wide / 2, -(deep or wide) / 2))


def petal(at, along, face, wide, long, n, color, thick, tip=None):
    """A pointed leaf: a row of n blocks, and a square turned 45 degrees as its tip. face: the way its flat side looks."""
    a = Vector(along).normalized(); f = frame(at, a, Vector(face).cross(a)); s = wide * math.sqrt(.5); t = thick + .04; long -= wide / 2
    return [({(i, 0, 0): color for i in range(n)}, (long / n, wide, thick), f @ Matrix.Translation((0, -wide / 2, -thick / 2))),
            ({(0, 0, 0): tip or color}, (s, s, t), f @ Matrix.Translation((long, 0, 0)) @ Matrix.Rotation(math.pi / 4, 4, "Z") @ Matrix.Translation((-s / 2, -s / 2, -t / 2)))]


BOTH = (("Right", Matrix.Identity(4)), ("Left", MIRROR))

# ---- body: a round mound with a pink ledge on a cream foot. One grid
c, t = .94, .94; NAMES = {"m": "Magenta", "p": "Pink", "c": "Cream"}; FRONT = 2.5
m.part("Torso", (0, -.5, 1.5))
m.grid("Torso", slices([(w, "mmpc") for w in ("0355", "3577", "3577", "3577", "1555", "0355", "0033")], NAMES), (c, c, t), at_middle(c, FRONT))
m.grid("Torso", {(i, j, 0): "Magenta" for i in range(2) for j in range(3)}, (.95, .95, .5), Matrix.Translation((-.95, -2.0, 4 * t - .04)))      # the top of the mound
m.grid("Torso", {(0, 0, 0): "Cream"}, (.7, .7, .3), Matrix.Translation((-.35, -1.1, 4 * t + .36)))
for x, y, z, s in ((1.42, -1.3, 4 * t, .75), (1.45, -2.9, 3 * t, .7)):      # cream spots: some lie on the steps of the mound, some sit on its sides
    for q in (1, -1): m.grid("Torso", {(0, 0, 0): "Cream"}, (s, s, .3), Matrix.Translation((q * x - s / 2, y - s / 2, z - .14)))
for q in (1, -1): m.grid("Torso", {(0, 0, 0): "Cream"}, (.3, .8, .8), Matrix.Translation((q * 2.5 * c - .15, -.55 - .4, 2.36 - .4)))

# ---- skirt: a wavy cream ruffle over a pink line, all the way around
RIM = [(4, 1), (4, 2), (4, 3), (3, 4), (3, 5), (2, 6), (1, 7), (0, 7)]; WAVE = [0, 1, 2, 1, 0, 1, 2, 1]
skirt = {}; h_ = .42; place = Matrix.Translation((-c / 2, FRONT, .62))
for (i, j), up in zip(RIM, WAVE): skirt.update({(i, -1 - j, up): "Pink", (i, -1 - j, up + 1): "Cream"})
for side, g in BOTH: m.part(side + "Frill", g @ Vector((1.35, -.9, 1.5)))
m.grid("RightFrill", skirt, (c, c, h_), place); m.grid("LeftFrill", {(-i, j, k): v for (i, j, k), v in skirt.items() if i}, (c, c, h_), place)

# ---- face: a round head with little paws
h = .74; m.part("Head", (0, 2.2, 1.8)); m.part("Face", (0, 2.1, 1.9)); top = 4.65; low = .5
m.grid("Head", {(-1, 0, 0): "Cream", (1, 0, 0): "Cream"}, (.95, 1.3, .75), Matrix.Translation((-.475, 2.9, 0)))
m.grid("Face", slices([("03530", "f"), ("35553", "f"), ("35553", "f")], {"f": "Face"}), (h, h, h), at_middle(h, top, low))
def plate(rows, x, z, size, name):
    w = len(rows[0]); m.grid("Face", {(i, 0, -r): name for r, row in enumerate(rows) for i, ch in enumerate(row) if ch == "x"}, (size, .16, size), Matrix.Translation((x - w * size / 2, top - .06, z)))
for x in (-1.1, 1.1): plate([".xxx.", "x...x"], x, low + 3 * h - .23, .24, "Ink")
plate(["x..x", ".xx."], 0, low + 2 * h - .2, .19, "Ink")
for _, g in BOTH:                                                           # cheek stars: five short, thick rays
    n = Vector((.9, .43, 0)); f = frame(Vector((1.86, 3.62, 1.5)), n.cross(Vector((0, 0, 1))), (0, 0, 1))
    for k in range(5): m.grid("Face", {(0, 0, 0): "Gold"}, (.66, .4, .3 + .02 * k), g @ f @ Matrix.Rotation(math.radians(90 + 72 * k), 4, "Z") @ Matrix.Translation((0, -.2, -.15)))

# ---- ears: slim and upright, magenta with cream inside
EAR = Vector((.2, -.42, 1)); AT = Vector((.78, 2.95, 3.6)); LOOK = Vector((.3, 1, .3))
for side, g in BOTH:
    m.part(side + "Ear", g @ AT)
    for at, wide, long, color, thick in ((AT, 1.2, 3.2, "Magenta", .34), (AT + LOOK.normalized() * .2, .8, 2.75, "Face", .26)):
        for cells, scale, f in petal(at, EAR, LOOK, wide, long, 3, color, thick): m.grid(side + "Ear", cells, scale, g @ f)

# ---- coral antlers. Each branch is its own part, so it can fold along the stem
def branch(name, parent, a, b, to, order, n, wide=.52, share=.8):
    """to: the direction it folds to."""
    cells, scale, f = bar(a, b, wide, n, ["CoralDeep" if name == "Antler" and i == 0 else "Coral" if name == "Antler" or i < n - 1 else "CoralLight" for i in range(n)])
    for side, g in BOTH: m.part(side + name, g @ Vector(a)); m.grid(side + name, cells, scale, g @ f)
    d = (Vector(b) - Vector(a)).normalized(); to = Vector(to).normalized(); BRANCHES.append((name, parent, d.cross(to).normalized(), math.degrees(d.angle(to)) * share, order))
stem = (.45, -.75, .6); tip = (.35, -.35, .9)
branch("Antler", "Body", (.95, .6, 3.3), (2.2, -1.0, 4.9), (0, -.5, .9), 0, 3, .66, .7)
branch("BranchA", "Antler", (1.4, .0, 3.95), (1.95, .3, 5.8), stem, .6, 2)
branch("BranchD", "Antler", (1.9, -.65, 4.55), (3.8, -1.4, 5.0), tip, 1.6, 2)
branch("AntlerTop", "Antler", (2.15, -.95, 4.8), (3.0, -2.9, 6.6), stem, 2, 3, .58, .6)
branch("BranchE", "BranchD", (3.0, -1.1, 4.85), (3.6, -.7, 6.0), tip, 2.2, 2, .44)
branch("BranchC", "AntlerTop", (2.45, -1.6, 5.4), (2.0, -1.9, 7.0), tip, 2.6, 2, .48)

# ---- gills: a full, fluffy fan of feathers
ROOT = Vector((0, -2.75, 2.6)); GATHER = Vector((0, -.72, .7)).normalized()
def plume(name, turn, rise, order, sides=True, long=2.9, wide=.86, color="Feather"):
    a, b = math.radians(turn), math.radians(rise); d = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))); at = ROOT + d * .1
    axis = d.cross(GATHER).normalized(); fold = math.degrees(d.angle(GATHER)) * .72; face = GATHER - d * GATHER.dot(d)
    for (side, g), q in zip(BOTH if sides else (("", Matrix.Identity(4)),), (1, -1)):
        m.part(side + name, g @ at); FEATHERS.append((side + name, Vector((axis.x, axis.y * q, axis.z * q)), fold, order + (q < 0) * .3))
        for cells, scale, f in petal(at, d, face, wide, long, 2, color, .34, "Feather"): m.grid(side + name, cells, scale, g @ f)
plume("PlumeTop", 0, 66, 0, False, 3.5, 1.2); plume("Plume1", 42, 50, .4, long=3.4, wide=1.15, color="Lilac")
plume("Plume2", 74, 34, .9, long=3.1, wide=1.05); plume("Plume3", 28, 26, 1.3, long=3.4, wide=1.15)
