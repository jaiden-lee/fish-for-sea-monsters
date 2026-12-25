"""Tongs, a dark lava crab with shaggy white arms and burning claws. Sheet 06-Volcanic-Trench-1500m/49-51.png, row 2."""
KIND = "Crab"
m = StudModel("Tongs", [("Night", "4C3B4F", True), ("NightLight", "6A5670", True), ("NightDeep", "382A3A", True), ("Fur", "F0DED2", True), ("FurDeep", "C9AFA1", True), ("Lava", "FFA210", False), ("Ember", "FE7010", False),
    ("Flame", "E23C12", True), ("Fire", "FF7A12", True), ("Tip", "FFC90B", True), ("Ink", "1E1018", False), ("EyeGlow", "FFD81E", False)], OUT)
c = 1.5; NOSE, LOW = 6.2, .1; NAMES = {"n": "Night", "l": "NightLight", "d": "NightDeep", "e": "EyeGlow", "f": "Fur", "g": "FurDeep"}
m.part("Head", (0, 2.8, 2)); m.part("Torso", (0, 0, 0))

# shell, head and belly in one grid. Layers: ridge, dome, rim, belly
body = slices([("0133", "llnd"), ("0353", "llnd"), ("1573", "llnd"), ("0573", "lnnd"), ("0573", "lnnd"), ("0573", "lnnd"), ("1353", "lnnd"), ("0130", "lnnd"), ("0010", "l")], NAMES)
for j in (-4, -7): body.update({(i, j, 1): "NightLight" for i in ((-4, 4) if j == -4 else (-3, 3))})      # points along the rim
for i, j in ((2, 3), (1, 4), (0, 5), (1, 6), (2, 6), (2, 2)):                                       # a web of lava on the dome
    for q in (i, -i): body[q, -j, 2] = "Lava"
body.update({(i, -1, 1): "EyeGlow" for i in (-1, 1)})
m.grid("Torso", body, (c, c, c), at_middle(c, NOSE, LOW))


def pair_of(part, cells, scale, f, left=None):
    """The same blocks on both sides."""
    m.grid(part, cells, scale, f); m.grid(left or part, cells, scale, MIRROR @ f)
# eyes: a slit on each glowing block, under one slanted brow. Two plates hang over the mouth
pair_of("Head", {(0, 0, 0): "Ink"}, (.45, .45, 1.1), Matrix.Translation((1.5 * c - .75, NOSE - .3, LOW + c + .1)))
pair_of("Head", {(0, 0, 0): "Night", (1, 0, 0): "NightLight"}, (1.5, 1.2, .65), frame((.05, NOSE - .35, LOW + 2 * c - .55), (1, -.12, .42), (0, 1, .1)) @ Matrix.Translation((0, -.6, 0)))
pair_of("Head", {(0, 0, 0): "NightLight"}, (1.1, .8, 1.9), Matrix.Translation((.25, NOSE - .4, LOW - .75)))

# legs with a glowing joint
for n, (x, y, turn) in enumerate(((1.9, 1.1, 8), (1.9, -1.9, -14), (1.6, -4.1, -46)), 1):
    f = Matrix.Translation((x, y, 1.3)) @ Matrix.Rotation(math.radians(turn), 4, "Z"); m.part(f"RightLeg{n}", (x, y, .5)); m.part(f"LeftLeg{n}", (-x, y, .5))
    pair_of(f"RightLeg{n}", {(0, 0, 0): "Night", (1, 0, 0): "NightLight", (1, 0, -1): "Ember", (1, 0, -2): "Night", (1, 0, -3): "NightDeep"}, (2.2, 1.3, 1.4), f @ Matrix.Translation((.1, -.65, -.9)), f"LeftLeg{n}")

# arms: three tiers of thick fur, each wider than the one before, then a hooked claw and a loose pincer
ROOT, WRIST = Vector((2.7, 2.66, 1.17)), Vector((5.1, 6.9, -1.8)); ARM = frame(ROOT, WRIST - ROOT, (0, .3, 1)); CLAW = frame(WRIST + Vector((.1, -.2, -.1)), (-.05, .84, -.55), (-.85, 0, .5))
for side, k in (("Right", 1), ("Left", -1)): m.part(side + "Claw", (ROOT.x * k, ROOT.y, ROOT.z))
for n, (at, w, long) in enumerate(((-.6, 2.5, 2.2), (1.3, 3.35, 2.1), (3.2, 4.2, 2.3))):
    pair_of("RightClaw", {(0, i, j): "Fur" if (i + j + n) % 2 else "FurDeep" for i in (0, 1) for j in (0, 1)}, (long, w / 2, w / 2), ARM @ Matrix.Translation((at, -w / 2, -w / 2)), "LeftClaw")
e = 1.45; HAND = CLAW @ Matrix.Translation((.3, -1.9, -.75)); hot = {"r": "Flame", "o": "Fire", "y": "Tip"}
draw = lambda rows: {(i, -r, 0): hot[ch] for r, row in enumerate(rows) for i, ch in enumerate(row) if ch != "."}
pair_of("RightClaw", {(i, j + 1, 0): v for (i, j, _), v in draw(["r..yy", "rrooy"]).items()}, (e, e, e), HAND, "LeftClaw")
for side, M in (("Right", Matrix.Identity(4)), ("Left", MIRROR)): m.part(side + "Pincer", M @ CLAW @ Vector((.9, 1.0, 0)))
pair_of("RightPincer", {(0, 0, 0): "Flame", (1, 0, 0): "Fire", (2, 0, 0): "Tip"}, (1.4, 1.2, 1.2), CLAW @ Matrix.Rotation(math.radians(14), 4, "Z") @ Matrix.Translation((.5, 1.1, -.6)), "LeftPincer")
