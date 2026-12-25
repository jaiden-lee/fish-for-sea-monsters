"""Pillbox, a lilac giant isopod with overlapping armor plates and glowing spots. Sheet 05-The-Abyss-800m/37-39.png, row 1."""
LEGS = [3.7, 1.7, -.3, -2.3, -4.3]                                # studs along the body, front leg first. Each one comes out of the gap in front of a plate's rim


def KIND(r):
    """The plated back rolls slowly up and down. The legs step in a wave that runs from the back leg to the front leg, and each foot lifts while it reaches forward."""
    X, Y, Z = r["X"], r["Y"], r["Z"]; legs = []
    for side, k, late in (("Right", 1, 0), ("Left", -1, math.pi)):
        for i, y in enumerate(LEGS):
            n = f"{side}Leg{i + 1}"; p = (4 - i) * 1.25 + late; lift = lambda x: r["feather"](x + 2.9)      # 0 on the ground, 1 halfway through the reach
            legs.append(dict(part=n, shape="limb", facing=-Z, wave=math.sin, bones=[
                dict(name=n + "1", parent="Body" if y > .9 else "Spine1" if y > -1.8 else "Spine2", moves=[(X, 17, p), (Y, -13 * k, p, lift)]),
                dict(name=n + "2", parent=n + "1", moves=[(X, 9, p + .6), (Y, 12 * k, p + .3, lift)])]))
    return dict(spine=["Head", "Body", "Spine1", "Spine2", "Tail", "TailTip"], axis=X, wave=.8, turn=(2, 3, 9), lobes=None, seconds=1.5, bob=.08, roll=1.5,
        fins=[*legs, *r["pair"](r["limb"], "Feeler", "Head", Y, [(X, 4, 4, 1.0), (Z, 4, 3.5, 0)], bones=3, lag=.9)])


m = StudModel("Pillbox", [("Lilac", "C98CEC", True), ("Rim", "F0CDFB", True), ("Shade", "8E55B0", True), ("Plum", "7C4096", True), ("Leg", "D9A6F2", True),
    ("Glow", "1FF3FA", True), ("Ink", "0B1030", False), ("Cyan", "18F0FA", False), ("Ice", "C9FFFF", False)], OUT)
c = 1.; FRONT, LOW = 6.2, 2.3; NAMES = {"l": "Lilac", "r": "Rim", "p": "Plum", "s": "Shade"}
m.part("Head", (0, 3.6, 3.6)); m.part("Torso", (0, 0, 3.6)); m.part("Tail", (0, -4.6, 3.6))

# the shell: a visor, four plates that end in a wide pale rim, and a tail fan. Between the rims the bottom layer steps in and is dark
body = slices([("00033", "lllls"), ("00355", "lllls"), ("03555", "llllp"), ("03577", "r"), ("35775", "llllp"), ("35777", "r"), ("35775", "llllp"), ("35777", "r"),
    ("35775", "llllp"), ("35777", "r"), ("03575", "llllp"), ("03577", "r"), ("00353", "l")], NAMES)
for j in (-5, -7, -9, -11):                                       # a glowing spot on the back and on each flank of every plate
    top = max(b[2] for b in body if b[1] == j); body[0, j, top] = "Glow"
    for i in (3, -3): body[i, j, 2 if j > -11 else 1] = "Glow"
for i in (2, -2): body.update({(i, -2, k): "Ink" for k in (0, 1)})
m.grid("Torso", body, (c, c, c), at_middle(c, FRONT, LOW))
m.grid("Tail", {(i, -j, 0): "Rim" if j or abs(i) == 2 else "Lilac" for j, wide in enumerate((2, 1)) for i in range(-wide, wide + 1)}, (c, c, c * .8), frame((0, FRONT - 12.7 * c, LOW + .75), (1, 0, 0), (0, 1, .3)) @ Matrix.Translation((-c / 2, -c, -.4)))
for e, name, out in ((.75, "Cyan", .05), (.32, "Ice", .1)):       # glowing eyes on the corners of the face
    f = Matrix.Translation((2.5 * c + out - e, FRONT - c + out - e, LOW + 1.05 * c - e / 2))
    for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): name}, (e, e, e), g)


def bar(a, b, w, colors):
    """A straight square bar from a to b, one block per color."""
    a, b = Vector(a), Vector(b); d = b - a; f = frame(a, d, (0, 1, 0) if abs(d.y) < abs(d.z) else (0, 0, 1))
    return {(i, 0, 0): name for i, name in enumerate(colors)}, (d.length / len(colors), w, w), f @ Matrix.Translation((0, -w / 2, -w / 2))


for n, y in enumerate(LEGS): both_sides(m, f"Leg{n + 1}", (2.2, y, 2.5), *bar((2.2, y, 2.6), (3.1, y + .1, 0), .85, ["Shade", "Leg"]))
arm = bar((.9, 5.0, 2.9), (1.8, 8.0, 3.1), .62, ["Lilac", "Shade", "Lilac", "Lilac"]); tip = bar((1.75, 7.75, 3.2), (2.4, 9.5, 1.4), .6, ["Lilac", "Glow", "Glow"])
both_sides(m, "Feeler", (.9, 5.2, 2.9), *arm)
m.grid("RightFeeler", *tip); m.grid("LeftFeeler", tip[0], tip[1], MIRROR @ tip[2])
