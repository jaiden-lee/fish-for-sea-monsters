"""Tide Emperor, a pearl white sea dragon with gold antlers and a flowing turquoise mane. Sheet 08-Unknown-5000m/70-72.png, row 2."""


def KIND(r):
    """The long body bends in an S that grows toward the tail, and the crest rides on it. Diagonal legs paddle together. The face stays stiff. The
    long whiskers and the tail plume are chains that start late and trail in slow waves."""
    X, Y, Z, limb, hinge = r["X"], r["Y"], r["Z"], r["limb"], r["hinge"]
    leg = lambda name, parent, m, late: limb(name, parent, -Z, [(X, 14, -3, late), (Y, -5 * m, -2 * m, late + 1.3)], bones=2, lag=.5)
    whisker = lambda side, m, d: limb(side + "Whisker", "Face", X * m, [(Y, 5 * m, 5 * m, 1 + d), (Z, 6 * m, 4 * m, 2 + d)], bones=4, lag=.8)
    return dict(spine=["Head", "Body", "Spine1", "Spine2", "Spine3", "Spine4", "Tail", "TailTip"], wave=1.15, turn=(4, 15, 30), lobes=None, seconds=2.4, bob=.2, roll=3,
        fins=[dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Head", moves=[(X, 3, .8), (Z, 2, 2)])]),
              hinge("Jaw", "Face", Y, [(X, 6, 1, r["feather"])]), limb("Plume", "Tail", -Y, [(Z, 5, 4, .7), (X, 3, 3, 1.6)], bones=3, lag=.85),
              whisker("Right", 1, 0), whisker("Left", -1, .35),
              leg("RightFrontLeg", "Body", 1, 0), leg("LeftBackLeg", "Spine3", -1, .3), leg("LeftFrontLeg", "Body", -1, math.pi), leg("RightBackLeg", "Spine3", 1, math.pi + .3)])


m = StudModel("TideEmperor", [("Pearl", "F8EDE2", True), ("PearlDeep", "DFCCBF", True), ("Gold", "FBC03A", True), ("Aqua", "17C2C2", True), ("AquaLight", "4DEBDD", True), ("Teal", "0A8A9E", True),
    ("Cream", "F9DFA6", True), ("White", "FFFFFF", False), ("Mouth", "5E1230", False), ("Lid", "2A1712", False), ("Eye", "FFE01E", False)], OUT)
NAMES = {"p": "Pearl", "q": "PearlDeep", "g": "Gold", "a": "Aqua", "l": "AquaLight", "t": "Teal", "m": "Mouth", "c": "Cream", "e": "Eye"}
def lone(part, place, size, color, turn=None):
    """One block with its middle at `place`, on both sides."""
    f = Matrix.Translation(place) @ (turn or Matrix.Identity(4)) @ Matrix.Translation([-v / 2 for v in size])
    for g in (f, MIRROR @ f): m.grid(part, {(0, 0, 0): color}, size, g)
turn = lambda degrees, axis: Matrix.Rotation(math.radians(degrees), 4, axis)

# ---- body and crest in one grid. Per slice from the neck back: lowest layer, highest layer, half width, crest colors from the back up
c = 2.; FRONT = 9.6
m.part("Torso", (0, 0, 6)); m.part("Tail", (0, -11.5, 6))
SLICES = [(3, 5, 1, "tal"), (1, 4, 1, "tal"), (1, 3, 1, "ta"), (1, 3, 1, "ta"), (2, 4, 1, "a"), (3, 5, 1, "a"), (3, 5, 1, "a"), (2, 4, 1, "a"), (1, 3, 1, "ta"), (1, 3, 1, "a"), (1, 2, 1, "a"), (1, 1, 0, "t")]
body = {}
for j, (low, high, wide, crest) in enumerate(SLICES):
    for i in range(-wide, wide + 1):
        for k in range(low, high + 1): body[i, -1 - j, k] = "Gold" if k == high and i and j in (3, 6, 9) else "PearlDeep" if k == low else "Pearl"    # gold scales beside the crest
    for n, ch in enumerate(crest): body[0, -1 - j, high + 1 + n] = NAMES[ch]
end = {b: body.pop(b) for b in list(body) if b[1] == -len(SLICES)}
m.grid("Torso", body, (c, c, c), at_middle(c, FRONT)); m.grid("Tail", end, (c, c, c), at_middle(c, FRONT))

# ---- the plume: one big stepped fan that sweeps up from the tail
END = FRONT - len(SLICES) * c
plume = drawn(["...ll", "..lll", ".laal", ".taa.", "taa..", "tt..."], NAMES)
plume.update({(i, -j, -k): "Aqua" for i in (-1, 1) for j, k in ((3, 4), (3, 3))})
m.part("Plume", (0, END, 6)); m.grid("Plume", plume, (c, c, c), at_middle(c, END + .3, 14.03))

# ---- the head: muzzle, open mouth, gold eyes under angry gold brows, and the mane behind the cheeks
h = 2.; NOSE = 19; HLOW = 8.1
m.part("Head", (0, 8.9, 9)); m.part("Jaw", (0, 12, 8.6))
skull = slices([("010", "ppp"), ("030", "ppp"), ("353", "ppm"), ("353", "ppm"), ("555", "aaa")], NAMES)
for i in (-2, 2): skull[i, -3, 1] = "Eye"
m.grid("Head", skull, (h, h, h), at_middle(h, NOSE, HLOW))
lone("Head", (1.95 * h, NOSE - 2 * h, HLOW + 1.4 * h), (.7, .4, 1.5), "Lid")
lone("Head", (1.8 * h, NOSE - 2.6 * h, HLOW + 2.2 * h), (3.6, 3.4, 1.1), "Gold", turn(-24, "Y"))
lone("Head", (1.75, NOSE - h - .45, HLOW + h - .8), (1.1, 1.1, 1.8), "White")
q = Matrix.Translation((0, 12, 8.6)) @ turn(-14, "X")
m.grid("Jaw", {(0, 0, 0): "Pearl"}, (3.8, 6.2, 1.5), q @ Matrix.Translation((-1.9, -1, -1.5)))

def picture(part, at, along, up, rows, e, thick):
    """A flat drawing of blocks that grows out of `at`, on both sides. Its bottom left block sits on `at`."""
    cells = {(i, len(rows) - 1 - r, 0): NAMES[ch] for r, row in enumerate(rows) for i, ch in enumerate(row) if ch != "."}
    f = frame(at, along, up) @ Matrix.Translation((-.6, -e / 2, -e * thick / 2))
    if part == "Head":
        for g in (f, MIRROR @ f): m.grid(part, cells, (e, e, e * thick), g)
    else: both_sides(m, part, at, cells, (e, e, e * thick), f)
picture("Head", (2, 12.4, HLOW + 3 * h + .2), (.45, -1, .25), (.3, 0, 1), ["...g", ".g.g", "gggg"], 1.7, .85)            # antlers
picture("Whisker", (2.5, 16.4, HLOW + 1.15 * h), (1, .6, -.3), (0, 0, -1), ["...cc", "cccc."], 1.6, .7)

# ---- four short legs with golden claws
def leg(name, hip, back):
    w = 2.4; both_sides(m, name, hip, {(0, 0, 0): "Pearl"}, (w, 2.8, 3.7), Matrix.Translation((2.3, back, .6)))
    for side, x in (("Right", 1), ("Left", -1)): m.grid(side + name, {(0, 0, 0): "Gold"}, (2.9, 3.6, 1.4), Matrix.Translation((3.5 * x - 1.45, back + .4, 0)))
leg("FrontLeg", (2.6, 5, 5), 3.8); leg("BackLeg", (2.6, -7.2, 5), -8.6)
