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


m = StudModel("BrassMakara", [("Green", "1F6354", True), ("GreenLight", "2E7D69", True), ("Brass", "BC8A32", True), ("BrassDeep", "96691F", True), ("Gold", "F5B530", True), ("Emerald", "0ACF95", True), ("EmeraldDeep", "0A9C76", True),
    ("Cream", "F8DCA6", True), ("CreamDeep", "DBB580", True), ("Mouth", "5E1418", False), ("Ink", "0C2E29", False), ("Eye", "FFD21E", False), ("Tooth", "FFFDF2", False)], OUT)
c = 1.3; NAMES = {"g": "Green", "l": "GreenLight", "b": "Brass", "d": "BrassDeep", "o": "Gold", "e": "Emerald", "f": "EmeraldDeep", "c": "Cream", "h": "CreamDeep", "m": "Mouth", "y": "Eye"}
def pair_of(part, cells, scale, f, left=None):
    """The same blocks on both sides."""
    m.grid(part, cells, scale, f); m.grid(left or part, cells, scale, MIRROR @ f)
def block(part, name, size, at): pair_of(part, {(0, 0, 0): name}, size, Matrix.Translation(Vector(at) - Vector(size) / 2))

# ---- body: gold armor with emeralds over a green back, and a cream belly
m.part("Torso", (0, 0, 2.5))
body = slices([("0333", "glgc"), ("0333", "ggfh"), ("1333", "bogc"), ("1333", "oegh"), ("1333", "bogc"), ("1333", "oegh"), ("1333", "bogc"), ("0131", "oegc"), ("0010", "g")], NAMES)
m.grid("Torso", body, (c, c, c), at_middle(c, 3.6, 1.2))
m.part("DorsalFin", (0, .34, 5.5)); m.grid("DorsalFin", drawn(["..oo", ".obo", "obb."], NAMES), (c, c, c), at_middle(c, 1.9, 9.0))

# ---- head: a crocodile snout with a gold lip, slit eyes under gold brows, horns that sweep back
m.part("Head", (0, 2.03, 3.73)); NOSE, LOW = 8.0, 2.35
head = slices([("010", "bbm"), ("033", "bom"), ("333", "lom"), ("333", "goc"), ("333", "ggc")], NAMES)
for j in (-1, -2, -3): head[0, j, 1] = "Brass"
for i in (-1, 1): head[i, -3, 2] = "Eye"
m.grid("Head", head, (c, c, c), at_middle(c, NOSE, LOW))
EYE = (1.5 * c, NOSE - 2 * c, LOW + 2.5 * c); block("Head", "Ink", (.4, .4, .95), (EYE[0] - .1, EYE[1] - .1, EYE[2] - .08))
pair_of("Head", {(0, 0, 0): "Gold"}, (1.75, 1.5, .55), frame((.4, EYE[1] - .55, EYE[2] + .42), (1, -.1, .42), (0, 1, 0)) @ Matrix.Translation((0, -.75, 0)))
pair_of("Head", {(0, 0, 0): "Gold", (1, 0, 0): "Gold", (1, 1, 0): "Gold", (1, 2, 0): "Gold"}, (1.0, 1.15, .9), frame((1.5, 3.6, 4.9), (.9, -.35, 0), (.1, -.35, 1)) @ Matrix.Translation((0, -.5, -.45)))
block("Head", "Tooth", (.6, .6, 1.25), (1.85, 6.1, 3.0))
m.part("Jaw", (0, 3.32, 2.85)); jaw = slices([("1", "c"), ("3", "c"), ("3", "c"), ("3", "h")], NAMES); m.grid("Jaw", jaw, (c * 1.05, c, 1.05), at_middle(c * 1.05, NOSE - .3, 1.05))
block("Jaw", "Tooth", (.55, .55, 1.1), (1.8, 5.1, 2.5)); block("Jaw", "Tooth", (.55, .55, 1.0), (.5, 7.35, 2.4))

# ---- trunk: three pieces that make one big curl, in brass rings
t = 1.25
for name, at, cells in (("Trunk", (0, 6.27, 3.86), {(0, 0): "b", (1, 0): "d", (2, 0): "b"}), ("TrunkRise", (0, 9.42, 4.6), {(2, 1): "d", (2, 2): "b", (2, 3): "d"}), ("TrunkCurl", (0, 9.08, 7.6), {(2, 4): "b", (1, 4): "d", (0, 4): "b", (0, 3): "o"})):
    m.part(name, at); m.grid(name, {(0, j, k): NAMES[v] for (j, k), v in cells.items()}, (t, t, t), Matrix.Translation((-t / 2, 6.55, 3.75)))

# ---- earrings, legs with a gold band and two claws
both_sides(m, "Earring", (2.4, 2.03, 3.3), {(0, 0, 0): "Gold", (0, 0, -1): "Emerald"}, (.7, .9, .9), Matrix.Translation((1.98, 1.7, 2.6)))
for name, x, y, w in (("FrontLeg", 2.95, -.14, 2.1), ("BackLeg", 2.7, -4.6, 1.85)):
    for side, k in (("Right", 1), ("Left", -1)): m.part(side + name, (2.0 * k, y, 3.2))
    pair_of("Right" + name, {(0, 0, 0): "Green", (0, 0, 1): "Gold", (0, 0, 2): "GreenLight"}, (w, w + .1, 1.15), Matrix.Translation((x - w / 2, y - w / 2, 0)), "Left" + name)
    for a in (-.5, .5): pair_of("Right" + name, {(0, 0, 0): "Cream"}, (.8, .9, .75), Matrix.Translation((x + a - .4, y + w / 2 - .1, .02)), "Left" + name)

# ---- tail fin: gold along its edges, emerald at the tips
m.part("Tail", (0, -6.4, 3.93)); m.grid("Tail", drawn(["...oo", ".ofe.", "offe.", "gfe..", "offe.", ".ofe.", "...oo"], NAMES), (c, c, 1.12), at_middle(c, -6.3, 3.95 + 3.5 * 1.12))
