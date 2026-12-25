"""Furnace, a red tortoise with a volcano for a shell. Sheet 06-Volcanic-Trench-1500m/52-54.png, row 1."""


def KIND(r):
    """A slow, heavy walk. Diagonal legs move together, each foot lifts while it reaches forward, and the shell never bends."""
    X, Y, Z, limb, hinge = r["X"], r["Y"], r["Z"], r["limb"], r["hinge"]; lift = lambda x: max(0, math.cos(x)) ** 2      # up only while the leg swings forward
    def leg(name, m, late, reach):
        f = limb(name, "Body", -Z, [], bones=2)
        f["bones"][0]["moves"] = [(X, reach, late), (Y, -9 * m, late, lift)]
        f["bones"][1]["moves"] = [(X, -reach * .55, late), (X, -11, late + .25, lift), (Y, 5 * m, late, lift)]              # the foot stays level, then its toes hang as it lifts
        return f
    return dict(spine=["Head", "Body"], wave=0, turn=(1.5, 1.5, 1.5), lobes=None, seconds=2.6, bob=.06, roll=2, rise=(.2, .6, lambda x: .5 + .5 * math.sin(2 * x)),
        fins=[leg("RightFrontLeg", 1, 0, 15), leg("LeftBackLeg", -1, .25, 13), leg("LeftFrontLeg", -1, math.pi, 15), leg("RightBackLeg", 1, math.pi + .25, 13),
              dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Head", moves=[(X, 4, .9, lambda x: math.sin(2 * x)), (Z, 4, 2.2)])]),
              hinge("Jaw", "Face", Y, [(X, 7, 1.2, r["feather"])]),
              limb("Tail", "Body", -Y, [(Z, 8, 6, .8), (X, 3, 2, 1.6)], bones=3, lag=.7)])


m = StudModel("Furnace", [("Red", "C22A2E", True), ("RedDeep", "9A1E26", True), ("RedLight", "DC4038", True), ("Rock", "4A4350", True), ("RockLight", "5C5462", True), ("Tan", "F1CB98", True), ("TanDeep", "CFA068", True),
    ("Lava", "FF7A14", True), ("Hot", "FFC81E", True), ("Rim", "E2491C", True), ("Ember", "7A2226", True), ("Mouth", "4A1018", False), ("Ink", "3A0C14", False), ("Eye", "FFD21E", False)], OUT)
NAMES = {"r": "Red", "d": "RedDeep", "l": "RedLight", "k": "Rock", "g": "RockLight", "t": "Tan", "b": "TanDeep", "i": "Rim", "e": "Ember", "m": "Mouth"}
def pair_of(part, cells, scale, f, left=None):
    """The same blocks on both sides."""
    m.grid(part, cells, scale, f); m.grid(left or part, cells, scale, MIRROR @ f)


# ---- shell and body in one grid. Layers: crater, hot rock, rock, tan rim, red skin, belly
m.part("Torso", (0, 0, 2.5)); m.part("Head", (0, 4.6, 3.5))
body = slices([("001300", "ietttt"), ("003733", "iektdt"), ("335755", "iektdt"), ("335755", "iektdb"), ("335755", "iektdt"), ("005755", "iektdb"), ("003755", "iektdt"), ("000530", "iektdt")], NAMES)
del body[0, -4, 5]; body[0, -4, 4] = "Hot"; body[0, -3, 5] = body[0, -3, 4] = "Hot"          # the crater, with lava that spills over the front
for i, j, k in ((1, 4, 4), (2, 4, 3), (0, 2, 3), (1, 7, 3)):                       # and runs down the sides
    for q in (i, -i): body[q, -j, k] = "Lava"
for i, j in ((2, 3), (1, 2), (1, 6)):
    for q in (i, -i): body[q, -j, 3] = "RockLight"
m.grid("Torso", body, (1.5, 1.5, 1.36), at_middle(1.5, 6.4, 1.0))

# ---- head: a hooked beak over an open mouth, and slit eyes under slanted brows
h = 1.38; NOSE, LOW = 11.3, 1.55
head = slices([("010", "ttt"), ("333", "ltm"), ("333", "lrm"), ("333", "rrr"), ("333", "ddt")], NAMES)
for i in (-1, 1): head[i, -2, 1] = "Eye"; head[i, -3, 1] = "Red"
m.grid("Head", head, (h, h, h), at_middle(h, NOSE, LOW))
pair_of("Head", {(0, 0, 0): "Ink"}, (.42, .42, 1.0), Matrix.Translation((1.5 * h - .3, NOSE - h - .3, LOW + h + .1)))
pair_of("Head", {(0, 0, 0): "RedLight"}, (1.75, 1.3, .6), frame((.55, NOSE - h - .3, LOW + 2 * h - .3), (1, -.1, .4), (0, 1, 0)) @ Matrix.Translation((0, -.65, 0)))
m.grid("Head", {(0, 0, 0): "Tan"}, (.95, .95, .8), Matrix.Translation((-.475, NOSE - 1, LOW + h - .75)))      # the tip of the beak
jaw = slices([("30", "t"), ("33", "mt"), ("03", "t"), ("03", "b")], NAMES); del jaw[0, -1, 1]; jaw.update({(i, -1, 0): "Tan" for i in (-1, 0, 1)}); jaw = {q: v for q, v in jaw.items() if v != "Mouth"}
m.part("Jaw", (0, 6.7, 3.1)); m.grid("Jaw", jaw, (h * 1.04, h, 1.05), at_middle(h * 1.04, NOSE - .75, .3))

# ---- legs: thick columns with a lava vein and two big claws
for name, y, late in (("FrontLeg", 2.65, 0), ("BackLeg", -3.5, 1)):
    x = 5.0; m.part("Right" + name, (3.6, y, 3.6)); m.part("Left" + name, (-3.6, y, 3.6))
    leg = {(i, j, k): "Red" for i in (0, 1) for j in (0, 1) for k in (0, 1)}; leg.update({(1, 1, 1): "Lava"})
    pair_of("Right" + name, leg, (1.45, 1.5, 1.85), Matrix.Translation((x - 1.45, y - 1.5, 0)), "Left" + name)
    for a in (-1.25, .15): pair_of("Right" + name, {(0, 0, 0): "Tan"}, (1.1, 1.2, .95), Matrix.Translation((x + a, y + 1.1, .02)), "Left" + name)

# ---- tail: three blocks, each smaller
m.part("Tail", (0, -4.65, 2.4))
for n, w in enumerate((2.0, 1.5, 1.0)): m.grid("Tail", {(0, 0, 0): "RedDeep" if n == 1 else "Red"}, (w, 1.2, w), Matrix.Translation((-w / 2, -6.1 - n * 1.1, 2.5 - w / 2 - n * .12)))
