"""Rustwalker, a spidery orange crab with a spiked shell and very long banded legs. Sheet 05-The-Abyss-800m/37-39.png, row 3."""
# Each leg: hip, knee, ankle and toe, in studs, right side. The front leg is first.
LEGS = [[(1.5, 3.0, 4.8), (3.2, 6.4, 5.8), (4.1, 8.8, 2.7), (4.2, 9.2, 0)], [(1.7, 1.2, 4.8), (4.2, 2.5, 6.2), (5.3, 3.5, 2.7), (5.4, 3.8, 0)],
        [(1.7, -.4, 4.8), (4.2, -1.3, 6.4), (5.3, -2.4, 2.8), (5.4, -2.7, 0)], [(1.4, -1.8, 5.0), (3.1, -4.6, 6.6), (4.0, -6.8, 3.0), (4.1, -7.2, 0)]]


def KIND(r):
    """A slow, tall stalk. Every leg has a stiff thigh, shin and foot. The knee lifts, the leg reaches forward, and the foot is planted and pushes back.
    Neighboring legs take turns, so four feet are always on the ground."""
    X, Y, Z, feather = r["X"], r["Y"], r["Z"], r["feather"]; fins = []; deg = math.degrees; step = 1.05
    lift = lambda x: feather(x + math.pi + .15) ** 1.4                    # 0 while the foot pushes, 1 in the middle of the reach
    for side, k, late in (("Right", 1, 0), ("Left", -1, math.pi)):
        for i, (hip, knee, ankle, toe) in enumerate(LEGS):
            d = Vector(((toe[0] - hip[0]) * k, toe[1] - hip[1], 0)); far = d.length; d.normalize(); up = d.cross(Z); p = i * (math.pi + .3) + late; n = f"{side}%s{i + 1}"
            swing, reach = deg(step * Z.cross(d).y / far), deg(step * d.y / knee[2])      # turn the hip, or stretch the leg out: whichever moves the foot forward
            fins += [r["hinge"](n % "Leg", "Body", d, [(Z, swing, p), (up, 15, p, lift)]), r["hinge"](n % "Shin", n % "Leg", -Z, [(up, reach, p), (up, -9, p + .5, lift)]),
                     r["hinge"](n % "Foot", n % "Shin", -Z, [(up, -reach * .4, p), (up, -12, p + .7, lift)])]
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=2.4, bob=.13, roll=1.8,
        fins=[dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Body", moves=[(X, 2, 1.2), (Z, 2, .4)])]), *fins,
              *r["pair"](r["hinge"], "Claw", "Face", Y, [(Z, 9, 0), (X, 6, 1.1)])])


m = StudModel("Rustwalker", [("Orange", "F96414", True), ("OrangeDeep", "DB4A0A", True), ("OrangeLight", "FF8130", True), ("Rust", "A83A12", True), ("Brown", "7A230D", True), ("Cream", "F6DCC4", True),
    ("Yellow", "FEE301", True), ("Ink", "2A120C", False), ("Gold", "FFE21A", False), ("Pale", "FFFBC4", False)], OUT)
c = 1.15; FRONT, LOW = 5.5, 4.0; T = Matrix.Translation; NAMES = {"o": "Orange", "l": "OrangeLight", "d": "OrangeDeep", "r": "Rust", "b": "Brown", "c": "Cream"}
m.part("Head", (0, 2.6, 6)); m.part("Torso", (0, 0, 6))

# shell: a wedge that widens and rises toward the back, with a cream band across it and a dark belly under it. The face is a piece of its own, because it turns
face = slices([("0010", "l"), ("0333", "lorr"), ("0353", "lorr")], NAMES)
shell = slices([("0353", "lorb"), ("3553", "cccb"), ("3553", "lodb"), ("3553", "lodb"), ("0350", "lodb")], NAMES)
shell.update({b: "Yellow" for b in ((2, -3, 2), (-2, -3, 2), (1, -4, 3), (-1, -4, 3))})
m.grid("Head", face, (c, c, c), at_middle(c, FRONT, LOW)); m.grid("Torso", shell, (c, c, c), at_middle(c, FRONT - 3 * c, LOW))


def lump(part, name, at, size, turn=None):
    """One block with its middle at `at`, and its mirror image."""
    size = Vector((size,) * 3)
    for g in (Matrix.Identity(4), MIRROR): m.grid(part, {(0, 0, 0): name}, size, g @ T(Vector(at)) @ (turn or Matrix.Identity(4)) @ T(-size / 2))


def bar(a, b, w, colors):
    """A straight square bar from a to b, one block per color."""
    a, b = Vector(a), Vector(b); d = b - a; f = frame(a, d, (0, 1, 0) if abs(d.y) < abs(d.z) else (0, 0, 1))
    return {(i, 0, 0): name for i, name in enumerate(colors)}, (d.length / len(colors), w, w), f @ T((0, -w / 2, -w / 2))


# glowing eyes on the corners of the face, and thorns around the shell
lump("Head", "Ink", (1.55, 4.0, 6.05), 1.25); lump("Head", "Gold", (1.85, 4.3, 6.1), .8); lump("Head", "Pale", (2.1, 4.55, 6.2), .4)
for n, (at, out) in enumerate((((2.8, .0, 6.9), (1, .1, .35)), ((1.3, -1.3, 8.5), (.25, -.2, 1)))): both_sides(m, f"Thorn{n}", at, *bar(at, Vector(at) + Vector(out).normalized() * 1.0, .75, ["Orange"]))
m.grid("Torso", *bar((0, -3.4, 6.5), (0, -4.8, 6.8), .9, ["OrangeDeep"])); m.grid("Torso", *bar((0, .2, 8.4), (0, 0, 9.4), .75, ["Orange"]))

# legs: a dark thigh, a shin with a cream band and a thin foot. Each bar runs a little past its joint, so nothing opens when it bends
for n, (hip, knee, ankle, toe) in enumerate([Vector(p) for p in leg] for leg in LEGS):
    past = lambda a, b, more: b + (b - a).normalized() * more
    both_sides(m, f"Leg{n + 1}", hip, *bar(hip, past(hip, knee, .35), .95, ["Rust", "OrangeDeep"]))
    both_sides(m, f"Shin{n + 1}", knee, *bar(past(ankle, knee, .3), past(knee, ankle, .2), .85, ["Orange", "Cream", "OrangeDeep"]))
    both_sides(m, f"Foot{n + 1}", ankle, *bar(past(toe, ankle, .1), toe, .65, ["Orange", "Orange"]))

# mouth claws: cream at the base, with an orange hook
both_sides(m, "Claw", (.9, 4.2, 5.1), *bar((.85, 4.1, 4.9), (1.1, 5.9, 4.8), .8, ["Cream", "Cream"]))
hook = bar((1.1, 5.6, 5.1), (.75, 6.1, 3.2), .7, ["Orange", "OrangeDeep"]); m.grid("RightClaw", *hook); m.grid("LeftClaw", hook[0], hook[1], MIRROR @ hook[2])
