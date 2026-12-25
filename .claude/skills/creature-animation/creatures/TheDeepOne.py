"""The Deep One, a huge round indigo toad with coral antlers and stars on its back. Sheet 08-Unknown-5000m/70-72.png, row 1."""


def KIND(r):
    """A slow, heavy walk. Diagonal legs move together and each foot lifts while it reaches forward. The jaw breathes and the throat below it
    swells a little later. The antlers are one stiff piece with the head."""
    X, Y, Z, limb, hinge = r["X"], r["Y"], r["Z"], r["limb"], r["hinge"]; lift = lambda x: max(0, math.cos(x)) ** 2      # up only while the leg swings forward
    def leg(name, m, late, reach):
        f = limb(name, "Body", -Z, [], bones=2)
        f["bones"][0]["moves"] = [(X, reach, late), (Y, -8 * m, late, lift)]
        f["bones"][1]["moves"] = [(X, -reach * .55, late), (X, -10, late + .25, lift), (Y, 4 * m, late, lift)]              # the foot stays level, then its toes hang as it lifts
        return f
    breath = lambda x: math.sin(x + .4 * math.sin(x))
    return dict(spine=["Head", "Body"], wave=0, turn=(2, 1.5, 1.5), head=[(X, 2, .9), (Y, 1, 2)], lobes=None, seconds=3.2, bob=.12, roll=2.2, rise=(.45, .6, lambda x: .5 + .5 * math.sin(2 * x)),
        fins=[leg("RightFrontLeg", 1, 0, 14), leg("LeftBackLeg", -1, .3, 12), leg("LeftFrontLeg", -1, math.pi, 14), leg("RightBackLeg", 1, math.pi + .3, 12),
              hinge("Antlers", "Head", Y, [(X, 0, 0)]), hinge("Jaw", "Head", Y, [(X, 3.5, .6, breath)]),
              limb("Throat", "Jaw", -Z, [(X, 5, 4, 1.6)], bones=2, lag=.5)])


m = StudModel("TheDeepOne", [("Indigo", "4B2F90", True), ("IndigoDeep", "38246E", True), ("Violet", "6440AC", True), ("Spine", "8A49C8", True), ("Lilac", "CB9CE0", True), ("LilacDeep", "AE80C8", True),
    ("Coral", "FF6B70", True), ("CoralLight", "FF8E8C", True), ("Mint", "45E6CC", False), ("Cream", "FCEDCB", False), ("Mouth", "560F3C", False), ("Lid", "120C22", False)], OUT)
c = 3.2; NOSE, LOW = 15.8, 1.; NAMES = {"i": "Indigo", "d": "IndigoDeep", "v": "Violet", "s": "Spine", "l": "Lilac", "k": "LilacDeep", "m": "Mouth", "c": "Coral", "o": "CoralLight"}
def lone(part, place, size, color, turn=None, both=True):
    """One block with its middle at `place`, on both sides."""
    f = Matrix.Translation(place) @ (turn or Matrix.Identity(4)) @ Matrix.Translation([-v / 2 for v in size])
    for g in (f, MIRROR @ f) if both else (f,): m.grid(part, {(0, 0, 0): color}, size, g)
turn = lambda degrees, axis: Matrix.Rotation(math.radians(degrees), 4, axis)

# ---- one big round body, from the spines on the back down to the lilac belly. The front half has no floor: the bowl of the throat closes it
m.part("Head", (0, 2.9, 9.4)); m.part("Jaw", (0, 2.9, 9)); m.part("Throat", (0, 9.2, 6.8)); m.part("Antlers", (0, 6.1, 13.8))
body = slices([("035000", "sviiii"), ("035300", "siimii"), ("055300", "siimii"), ("055550", "siiikk"), ("055550", "siiikk"), ("155550", "siiikk"), ("035550", "ssiikk"), ("013530", "ssiidk"), ("001300", "sssiii")], NAMES)
for b in ((0, -4, 4), (0, -5, 4), (1, -4, 4), (-1, -4, 4), (0, -3, 4)): body[b] = "Cream"                      # the big star on the back
for i in (-2, 2): body[i, -1, 3] = body[i, -2, 3] = "Mint"
m.grid("Head", body, (c, c, c), at_middle(c, NOSE, LOW))
m.grid("Throat", slices([("50", "l"), ("55", "lk"), ("55", "lk")], NAMES), (c, c, c), at_middle(c, NOSE - .1, LOW - .05))

# ---- angry eyes under heavy brows, and teeth
lone("Head", (1.72 * c, NOSE, LOW + 3.45 * c), (.9, .4, 2.6), "Lid"); lone("Head", (2.5 * c, NOSE - 3, LOW + 3.45 * c), (.4, .9, 2.6), "Lid")
lone("Head", (1.72 * c, NOSE - 1.7, LOW + 4.1 * c), (6.6, 5.2, 1.7), "Violet", turn(-20, "Y"))
for x, y in ((2.1, .9), (7.1, .9), (7.2, 6)): lone("Head", (x, NOSE - y, LOW + 2.65 * c), (1.6, 1.5, 2.4), "Cream")
for x, y in ((4.6, 1), (7.1, 3.4)): lone("Jaw", (x, NOSE - y, LOW + 2.3 * c), (1.6, 1.5, 2.4), "Cream")
lone("Head", (2.5 * c, NOSE - 5.3 * c, LOW + 3.6 * c), (.4, 2.6, 2.6), "Cream", turn(45, "X"))                   # a star on each side

# ---- coral antlers
a = 2.3; antler = drawn_flat(["..o.o", "o.c.c", "ccccc"], NAMES)
f = frame((3.2, 5.8, 15.9), (.86, -.5, .1), (0, -.12, 1)) @ Matrix.Translation((0, a, -a / 2))
for g in (f, MIRROR @ f): m.grid("Antlers", antler, (a, a, a), g)

# ---- legs: a big thigh over a flat foot with claws
def leg(name, hip, front):
    w = (4.2, 3.1, 3.0); cells = {(0, j, k): "Violet" if k == 2 else "Indigo" for j, k in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (0, 2), (1, 2))}
    both_sides(m, name, hip, cells, w, Matrix.Translation((7.4, front - 9.3, 0)))
    for x in (8.4, 10.6):
        for side, g in (("Right", 1), ("Left", -1)): m.grid(side + name, {(0, 0, 0): "Cream"}, (1.3, 2.2, 1.3), Matrix.Translation((x * g - .65, front - .4, 0)))
leg("FrontLeg", (7.2, 2.7, 7.6), 6.6); leg("BackLeg", (6.4, -8.4, 8), -4.4)
