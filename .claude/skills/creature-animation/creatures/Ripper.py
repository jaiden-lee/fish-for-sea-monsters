"""Ripper, a purple sea scorpion with pincers, oar legs and a spade tail. Sheet 05-The-Abyss-800m/43-45.png, row 1."""
LEGS = [(1.92, .45), (.82, .02), (-.45, -.42), (-1.7, -.98)]         # where each oar starts along the body, and how far it leans forward
LEAN = [Vector((.8, y, -.72)).normalized() for _, y in LEGS]
CLAW_UP = Vector((.85, -.15, -.43))                                 # the big half of each claw is outside and below
CLAW_ALONG = Vector((-.15, .8, -.53)).normalized()
CLAW_TURN = CLAW_ALONG.cross(CLAW_UP).normalized()
def KIND(r):
    """A lobster whose legs row like oars. The stroke runs from the back pair to the front pair, and each blade turns edge-on to come back."""
    X, Y, Z = r["X"], r["Y"], r["Z"]; fins = []
    for side, m, late in (("Right", 1, 0), ("Left", -1, .35)):
        A = lambda v: Vector((v[0], m * v[1], m * v[2]))              # the same turn on the other side of the body
        F = lambda v: Vector((m * v[0], v[1], v[2]))
        for i, d in enumerate(LEAN):
            leg = r["limb"](f"{side}Leg{i + 1}", "Body" if i < 2 else "Spine1", F(X), [(A(Z), 11, 4, 0), (A(Y), 5, 3, 1.4), (A(d), 0, 22, 1.5)], bones=2, lag=.6, delay=(3 - i) * .75 + late)
            leg["wave"] = r["stroke"]; fins.append(leg)
        fins += [r["limb"](side + "Claw", "Body", Y, [(A(X), 4, 3, .6), (A(Z), 5, 4, 0)], bones=2, delay=late), r["hinge"](side + "Pincer", side + "Claw2", Y, [(A(CLAW_TURN), 15, .5 + late, r["feather"])])]
    return dict(spine=["Head", "Body", "Spine1", "Tail", "TailTip"], axis=X, wave=.55, turn=(1.5, 3, 17), lobes=None, seconds=1.7, bob=.12, roll=2, fins=fins)


m = StudModel("Ripper", [("Purple", "9A50CE", True), ("PurpleLight", "B06AE2", True), ("PurpleDeep", "7D3BAC", True), ("Violet", "5B2F84", True), ("VioletDeep", "452368", True), ("Pink", "D835B0", True),
    ("Cyan", "2FEFFA", True), ("Dark", "1C0F33", False), ("Glow", "2FEFFA", False), ("White", "E9FFFF", False)], OUT)
c = 1.; FRONT, LOW = 4.55, -1.25; T = Matrix.Translation; NAMES = {"p": "Purple", "l": "PurpleLight", "d": "PurpleDeep", "v": "Violet", "w": "VioletDeep", "k": "Pink", "c": "Cyan"}
m.part("Head", (0, 2.5, .08)); m.part("Torso", (0, 0, .08)); m.part("Tail", (0, -3.7, .1))

# body: a hood over a dark jaw, then plates with dark seams on a pink belly. A glowing arrow on every plate points forward
body = slices([("033", "pvw"), ("353", "ppw"), ("353", "lvw"), ("553", "ppk"), ("553", "llk"), ("353", "vvk"), ("353", "ppk"), ("333", "llk"), ("030", "k")], NAMES)
for i in (1, -1): body.update({b: "Cyan" for b in ((i, -4, 2), (2 * i, -5, 2), (0, -7, 2), (i, -8, 2))})
body[0, -1, 1] = "Pink"
m.grid("Torso", body, (c, c, c), at_middle(c, FRONT, LOW))


def lump(part, name, at, size):
    """One block with its middle at `at`, and its mirror image."""
    size = Vector((size,) * 3)
    for g in (Matrix.Identity(4), MIRROR): m.grid(part, {(0, 0, 0): name}, size, g @ T(Vector(at) - size / 2))


def bar(a, b, w, colors, thin=None, up=(0, 0, 1)):
    """A straight bar from a to b, one block per color. w: width toward `up`. thin: its other width, if it's flat."""
    a, b = Vector(a), Vector(b); d = b - a; thin = thin or w
    return {(i, 0, 0): name for i, name in enumerate(colors)}, (d.length / len(colors), w, thin), frame(a, d, up) @ T((0, -w / 2, -thin / 2))


lump("Head", "Dark", (1.85, 3.4, .25), 1.35); lump("Head", "Glow", (2.2, 3.75, .3), .85); lump("Head", "White", (2.45, 4.0, .4), .4)
# hooked blades that lean back, smaller toward the tail
for y, z, n, w in ((1.7, 1.5, 3, 1.), (-.4, 1.5, 2, 1.), (-2.2, 1.5, 2, .8)): m.grid("Torso", *bar((0, y + .4, z - .4), (0, y - .7 * w * n * .8, z - .4 + .75 * w * n), w, ["Purple"] + ["PurpleLight"] * (n - 1), up=(0, 1, 0)))

# tail: a stalk and a spade with four edges, so it's a spade from the side and from the top
s = .9; tail = {(0, j, 0): "Violet" if j > -3 else "Cyan" for j in range(-4, 0)}; tail[0, -5, 0] = "Purple"
for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): tail.update({(a, -3, b): "Purple", (a, -4, b): "Cyan", (2 * a, -4, 2 * b): "PurpleLight"})
m.grid("Tail", tail, (s, s, s), at_middle(s, -3.1, -.35))

# oar legs: a thin stem and a flat blade with a glowing middle, turned so it shows from the side and the front
for n, ((y, _), d) in enumerate(zip(LEGS, LEAN), 1):
    at = Vector((1.2, y, -.6)); long = 4.4 if n < 4 else 4.0
    both_sides(m, f"Leg{n}", at, *bar(at, at + d * 1.9, .55, ["Violet", "Violet"], up=(-.45, 1, 0)))
    blade = bar(at + d * 1.7, at + d * long, 1.4, ["Purple", "Cyan", "Purple"], .5, (-.45, 1, 0))
    for side, g in (("Right", Matrix.Identity(4)), ("Left", MIRROR)): m.grid(f"{side}Leg{n}", blade[0], blade[1], g @ blade[2])

# claws: a jointed arm, a big hooked half and a small one that snips
ROOT = Vector((1.1, 3.2, -.92)); WRIST = Vector((2.65, 4.55, -.87)); f = frame(WRIST, CLAW_ALONG, CLAW_UP); e = 1.
both_sides(m, "Claw", ROOT, *bar(ROOT, WRIST + (WRIST - ROOT).normalized() * .3, .9, ["VioletDeep", "Violet"]))
big = {b: NAMES[ch] for b, ch in {(0, 0, 0): "v", (0, 1, 0): "p", (1, 1, 0): "c", (1, 0, 0): "p", (2, 1, 0): "c", (2, 0, 0): "p", (3, 0, 0): "l", (3, -1, 0): "l"}.items()}
for side, g in (("Right", f), ("Left", MIRROR @ f)): m.grid(side + "Claw", big, (e, e, 1.1), g @ T((-.3, -.5, -.55)))
both_sides(m, "Pincer", f @ Vector((.6, -.5, 0)), {(0, 0, 0): "Violet", (1, 0, 0): "Violet"}, (.95, .7, .8), f @ T((.3, -1.65, -.4)))
