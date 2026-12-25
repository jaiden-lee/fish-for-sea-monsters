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


# ---- body: a dome with cream spots on a cream foot. One grid
c = 1.; m.part("Torso", (0, -.5, 1.5))
torso = slices([("3555", "mmpc"), ("3555", "mmpc"), ("3555", "mmpc"), ("3555", "mmpc"), ("0355", "mmpc"), ("0033", "mmcc")], {"m": "Magenta", "p": "Pink", "c": "Cream"})
for spot in ((2, -2, 2), (-2, -2, 2), (1, -4, 3), (-1, -4, 3), (2, -5, 2), (-2, -5, 2)): torso[spot] = "Cream"
m.grid("Torso", torso, (c, c, c), at_middle(c, 1.9))
m.part("Head", (0, 2.2, 1.8)); m.grid("Head", {(-1, 0, 0): "Cream", (1, 0, 0): "Cream"}, (.95, 1.3, .85), Matrix.Translation((-.475, 2.95, 0)))

# ---- skirt: a pink hem with a wavy cream edge
e = 1.; hem = drawn_flat([".cc..c", "cppccp"], {"c": "Cream", "p": "Pink"})
both_sides(m, "Frill", (1.35, -.9, 1.8), hem, (e, .8, .55), frame((2.3, 2.1, 1.75), (0, -1, 0), (.62, 0, -.8)))

# ---- face
h = .95; m.part("Face", (0, 2.1, 1.9))
m.grid("Face", {(i, j, k): "Face" for i in range(-2, 2) for j in range(3) for k in range(3) if (i in (-2, 1)) + (j != 1) + (k != 1) < 3}, (h, h, h), Matrix.Translation((0, 1.65, .85)))
front = 1.65 + 3 * h
def plate(rows, x, z, size, name):
    w = len(rows[0]); m.grid("Face", {(i, 0, -r): name for r, row in enumerate(rows) for i, ch in enumerate(row) if ch == "x"}, (size[0], .16, size[1]), Matrix.Translation((x - w * size[0] / 2, front - .06, z)))
for x in (-1.12, 1.12): plate([".x.", "x.x"], x, 2.76, (.36, .28), "Ink")
plate(["x.x", "xxx"], 0, 2.1, (.3, .18), "Ink")
for g in (Matrix.Identity(4), MIRROR):                                     # cheek stars: two square plates, one turned
    for turn, thick in ((0, .3), (45, .36)):
        f = Matrix.Translation((2 * h, 2.9, 1.72)) @ Matrix.Rotation(math.radians(turn), 4, "X"); m.grid("Face", {(0, 0, 0): "Gold"}, (thick, .92, .92), g @ f @ Matrix.Translation((-thick / 2, -.46, -.46)))

# ---- ears: cream inside, magenta around
e = .62; EAR = Vector((.22, -.5, .92))
both_sides(m, "Ear", (.72, 2.7, 3.75), drawn_flat(["mmm", "ffm", "mmm"], {"m": "Magenta", "f": "Face"}), (1.12, e, .42), frame((.72, 2.75, 3.4), EAR, Vector((.72, .6, .4)).cross(EAR)) @ Matrix.Translation((0, -e / 2, -.2)))

# ---- coral antlers. Each branch is its own part, so it can fold along the stem
def branch(name, parent, a, b, to, order, n, wide=.6, share=.8):
    """to: the direction it folds to."""
    cells, scale, f = bar(a, b, wide, n, ["CoralDeep" if name == "Antler" and i == 0 else "Coral" if name == "Antler" or i < n - 1 else "CoralLight" for i in range(n)])
    m.part("Right" + name, a); m.grid("Right" + name, cells, scale, f); m.part("Left" + name, (-a[0], *a[1:])); m.grid("Left" + name, cells, scale, MIRROR @ f)
    d = (Vector(b) - Vector(a)).normalized(); to = Vector(to).normalized(); BRANCHES.append((name, parent, d.cross(to).normalized(), math.degrees(d.angle(to)) * share, order))
stem = (.45, -.75, .6); tip = (.35, -.35, .9)
branch("Antler", "Body", (.75, .5, 3.6), (2.3, -1.2, 5.3), (0, -.5, .9), 0, 3, .72, .75)
branch("BranchA", "Antler", (1.35, -.1, 4.35), (2.75, 1.0, 5.9), stem, .6, 2)
branch("BranchD", "Antler", (2.05, -.9, 5.0), (3.9, -1.7, 5.2), tip, 1.6, 2)
branch("AntlerTop", "Antler", (2.2, -1.1, 5.2), (3.2, -2.0, 7.2), stem, 2, 3, .66, .6)
branch("BranchC", "AntlerTop", (2.45, -1.35, 5.75), (2.0, -.7, 7.2), tip, 2.6, 2)

# ---- gills: a fan of feathers
ROOT = Vector((0, -2.75, 2.7)); GATHER = Vector((0, -.72, .7)).normalized()
def plume(name, turn, rise, order, sides=True, long=3.):
    a, b = math.radians(turn), math.radians(rise); d = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))); at = ROOT + d * .1
    axis = d.cross(GATHER).normalized(); fold = math.degrees(d.angle(GATHER)) * .72; cells, scale, f = bar(at, at + d * long, .9, 2, ("Lilac", "Feather"), .5)
    if sides:
        both_sides(m, name, at, cells, scale, f); FEATHERS.append(("Right" + name, axis, fold, order)); FEATHERS.append(("Left" + name, Vector((axis.x, -axis.y, -axis.z)), fold, order + .3))
    else: m.part(name, at); m.grid(name, cells, scale, f); FEATHERS.append((name, axis, fold, order))
plume("PlumeTop", 0, 62, 0, False, 3.3); plume("Plume1", 38, 40, .4); plume("Plume2", 72, 28, 1.2, long=2.7)
