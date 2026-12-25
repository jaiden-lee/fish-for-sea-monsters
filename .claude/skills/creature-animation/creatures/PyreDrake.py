"""Pyre Drake, a red sea dragon with a flame sail, dark horns and two clawed arms. Sheet 06-Volcanic-Trench-1500m/52-54.png, row 3."""


def KIND(r):
    """A Serpent with arms. Every ray of the long sail hangs on the piece of spine below it, so the sail bends with the body while a ripple
    runs from front to back. The arms paddle lightly in turn: the shoulder leads and the claws follow."""
    X, Y, Z, limb, hinge = r["X"], r["Y"], r["Z"], r["limb"], r["hinge"]; fins = []
    sail = r["ripple"]("DorsalFin", "Spine1", Z, (3, 7, 10, 13, 15, 16), lag=.75, delay=1.2)
    for bone, parent in zip(sail["bones"], ("Spine1", "Spine2", "Spine3", "Spine5", "Spine6", "Spine7")): bone["parent"] = parent
    for side, m, late in (("Right", 1, 0), ("Left", -1, math.pi)):
        fins += [limb(side + "Arm", "Spine1", -Z, [(X, 9, 3, late), (Y, -5 * m, -2 * m, late + 1.2)], bones=2, lag=.5),
                 limb(side + "Hand", side + "Arm2", Y, [(X, 7, 5, late + 1.3), (Z, 4 * m, 2 * m, late + .8)], bones=2, lag=.6),
                 hinge(side + "Frill", "Face", -Y, [(Z, 9 * m, 1.2 + .3 * (m < 0)), (X, 4, 2)])]
    return dict(spine=["Head", "Body"] + [f"Spine{i}" for i in range(1, 8)] + ["Tail", "TailTip"], wave=1.3, turn=(5, 22, 40), lobes=(.5, .75), seconds=2.2, bob=.14, roll=3,
        fins=[dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Head", moves=[(X, 3, .6), (Z, 2, 2)])]),
              hinge("Jaw", "Face", Y, [(X, 8, 1, r["feather"])]), sail, *fins])


m = StudModel("PyreDrake", [("Red", "C6262E", True), ("RedDeep", "9C1B27", True), ("RedLight", "E23B3A", True), ("Dark", "463C49", True), ("DarkLight", "62566A", True), ("Wine", "64202F", True), ("Tan", "EDC48C", True), ("TanDeep", "CB9C62", True),
    ("Orange", "FF7418", True), ("Amber", "FFA01C", True), ("Yellow", "FFD01E", True), ("Mouth", "4A0E18", False), ("Ink", "2A0A14", False), ("Eye", "FFE01E", False), ("Tooth", "FFF1D6", False)], OUT)
c = 1.4; NAMES = {"r": "Red", "d": "RedDeep", "l": "RedLight", "w": "Wine", "t": "Tan", "h": "TanDeep", "o": "Orange", "a": "Amber", "y": "Yellow", "m": "Mouth"}
def pair_of(part, cells, scale, f, left=None):
    """The same blocks on both sides."""
    m.grid(part, cells, scale, f); m.grid(left or part, cells, scale, MIRROR @ f)
def block(part, name, size, at, left=None): pair_of(part, {(0, 0, 0): name}, size, Matrix.Translation(Vector(at) - Vector(size) / 2), left)

# ---- body: it rises and dips along its length, with a dark ridge and a striped belly
TOP, LOW = 5.7, 1.8
m.part("Torso", (0, 0, 4.7))
body = slices([("0330", "rrhh"), ("0333", "rrrt"), ("0333", "rrrh"), ("3330", "rrtt"), ("3330", "rrhh"), ("0333", "rrrt"), ("0333", "rrrh"), ("0033", "rrrt"), ("0033", "rrrh"), ("0011", "rrrt"), ("0011", "rrrh")], NAMES)
for j, k in ((3, 1), (4, 2), (7, 1), (8, 1)):                        # a lava crack along each side
    for i in (-1, 1): body[i, -j, k] = "Orange"
for j in range(2, 12): body[0, -j, max(k for i, b, k in body if b == -j and i == 0)] = "Wine"
m.grid("Torso", body, (c, c, c), at_middle(c, TOP, LOW))

# ---- flame sail: yellow at the back, orange at the edge, with dark rays that lean back
m.part("DorsalFin", (0, -3, 4.1))
sail = drawn(["...w.....", "..owo.w..", ".oawaow..", "oaywyawow", "ay..yywao", "......yaw"], NAMES)
m.grid("DorsalFin", sail, (c, c, c), at_middle(c, TOP - c, LOW + 8 * c))

# ---- head: slit eyes under heavy brows, an open mouth and dark horns that sweep back and up
m.part("Head", (0, 5.9, 5.35)); h = 1.35; NOSE, MAW = 12.2, 4.0
head = slices([("030", "lrm"), ("033", "lrm"), ("333", "lrm"), ("333", "lrt"), ("333", "drh")], NAMES); head[0, -1, 1] = head[0, -2, 1] = "RedLight"
for i in (-1, 1): head[i, -3, 2] = "Eye"
m.grid("Head", head, (h, h, h), at_middle(h, NOSE, MAW))
EYE = (1.5 * h, NOSE - 2 * h, MAW + 2.5 * h); block("Head", "Ink", (.42, .42, 1.0), (EYE[0] - .1, EYE[1] - .1, EYE[2] - .08))
pair_of("Head", {(0, 0, 0): "RedLight"}, (1.9, 1.7, .6), frame((.35, EYE[1] - .6, EYE[2] + .42), (1, -.1, .42), (0, 1, 0)) @ Matrix.Translation((0, -.85, 0)))
pair_of("Head", {(0, 0, 0): "Dark", (1, 0, 0): "DarkLight", (2, 0, 0): "Dark", (2, 1, 0): "DarkLight", (2, 2, 0): "Dark"}, (1.35, 1.3, 1.15), frame((1.0, 8.2, 8.1), (.62, -.8, .12), (-.1, -.3, 1)) @ Matrix.Translation((0, -.6, -.55)))
block("Head", "Tooth", (.65, .65, 1.3), (1.55, 11.6, 4.85))
m.part("Jaw", (0, 8.3, 4.5)); m.grid("Jaw", slices([("1", "t"), ("3", "t"), ("3", "t"), ("3", "h")], NAMES), (h * 1.04, h, 1.1), at_middle(h * 1.04, NOSE - .4, 2.95)); block("Jaw", "Tooth", (.6, .6, 1.1), (1.1, 10.1, 4.5))
root = (1.55, 7.9, 5.5); both_sides(m, "Frill", root, drawn_flat(["ao", "y.", "ao"], NAMES), (1.35, 1.25, .5), frame(root, (.72, -.7, .05), (0, 0, 1)) @ Matrix.Translation((0, 0, -.25)))

# ---- arms: shoulder to elbow, then a forearm that reaches forward with two big claws
for side, k in (("Right", 1), ("Left", -1)): m.part(side + "Arm", (1.7 * k, 2.9, 4.6)); m.part(side + "Hand", (3.0 * k, 2.1, 2.05))
pair_of("RightArm", {(0, 0, 0): "Red", (1, 0, 0): "RedDeep"}, (1.75, 1.6, 1.5), frame((1.9, 3.0, 4.9), (.38, -.25, -.9), (0, 1, 0)) @ Matrix.Translation((-.2, -.8, -.75)), "LeftArm")
pair_of("RightHand", {(0, 0, 0): "Red", (1, 0, 0): "Amber", (2, 0, 0): "Red"}, (1.6, 1.5, 1.35), frame((3.0, 1.6, 2.0), (.1, 1, 0), (0, 0, 1)) @ Matrix.Translation((-.4, -.75, -.68)), "LeftHand")
for x in (2.8, 3.95): block("RightHand", "Tan", (.75, .85, 2.0), (x, 6.2, 1.2), "LeftHand")

# ---- tail: a long spike between two flaming hooks
m.part("Tail", (0, -9.7, 4.15)); m.grid("Tail", drawn(["..ro", ".ry.", "rrww", ".ry.", "..ro"], NAMES), (c, c, c), at_middle(c, TOP - 10.8 * c, 3.9 + 2.5 * c))
