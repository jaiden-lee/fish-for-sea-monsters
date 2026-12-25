"""ThimbleKraken, a round young kraken with cat eyes, two knobby horns and eight curling arms. Sheet 04-Midnight-Zone-400m/34-36.png, row 3."""
KIND = "Kraken"
m = StudModel("ThimbleKraken", [("Purple", "651482", True), ("PurpleDeep", "4F0F69", True), ("Violet", "AC37E3", True), ("Arm", "9A2CCB", True), ("ArmDeep", "6E1A92", True), ("Mint", "77F4B3", True),
    ("Rim", "2C0840", True), ("Iris", "8CF7BE", False), ("Ink", "14183A", False), ("White", "FFFFFF", False)], OUT)
c = 1.2; NOSE = 4.0; LOW = -2.2; N = {"p": "Purple", "d": "PurpleDeep"}
box = lambda part, color, size, at: m.grid(part, {(0, 0, 0): color}, size, Matrix.Translation(Vector(at) - Vector(size) / 2))
m.part("Head", (0, .68, 0)); m.part("Torso", (0, 0, 0))

body = slices([("03330", "pppdd")] + [("35553", "pppdd")] * 6 + [("03330", "pppdd")], N)
for i in (-2, 2): body.update({(i, -5, 2): "Violet", (i, -6, 3): "Violet", (i, -7, 1): "Violet"})
body.update({(i, j, 4): "Violet" for i, j in ((0, -2), (0, -5), (1, -7), (-1, -7))}); body[0, -8, 2] = "Violet"
m.grid("Torso", body, (c, c, c), at_middle(c, NOSE, LOW))
for x in (1, -1):                        # flat cat eyes across the front corners, tilted a little so they look sly
    f = frame((2.4, 3.4, LOW + 2.4 * c), (-1, 1, -.25), (0, 0, 1)); f = f if x > 0 else MIRROR @ f
    for color, size, at in (("Rim", (2.3, 2.5, .7), (0, 0, .1)), ("Iris", (1.9, 2.0, .3), (0, 0, .42)), ("Ink", (.5, 2.0, .3), (0, 0, .5)), ("White", (.45, .45, .3), (-.48, .5, .53))):
        m.grid("Head", {(0, 0, 0): color}, size, f @ Matrix.Translation(Vector(at) - Vector(size) / 2))
    box("Torso", "Rim", (1.35, 1.35, .7), (x * 1.75, -.43, LOW + 5 * c + .25)); box("Torso", "Mint", (1.9, 1.9, 1.7), (x * 1.95, -.43, LOW + 5 * c + 1.4))

# one arm, drawn flat: it sweeps out and curls back. (along, toward the curl)
long, w = 1.4, 1.1; PATH = [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (3, 2), (2, 2)]; arm = {(i, j, 0): "ArmDeep" if n < 1 else "Arm" if n < 4 else "Violet" for n, (i, j) in enumerate(PATH)}
for right, left, a, r, pole in ((1, 4, 20, 1.7, 1), (2, 3, 58, 1.9, 1), (8, 5, -22, 1.7, -1), (7, 6, -62, 1.9, -1)):
    a = math.radians(a); d = Vector((math.cos(a), math.sin(a), 0)); at = Vector((d.x * r, -.36 + d.y * (r + .5), -1.36)); way = Vector((-d.y, d.x, 0)) * pole
    f = frame(at, d + Vector((0, 0, -.45)), way * .8 + Vector((0, 0, .6))) @ Matrix.Translation((0, -w / 2, -w / 2))
    for n, g in ((right, f), (left, MIRROR @ f)):
        m.part(f"Tentacle{n}", (at.x if n == right else -at.x, at.y, at.z)); m.grid(f"Tentacle{n}", arm, (long, w, w), g)
        for i, j in ((1.5, .5), (2.5, .5)): z = w if pole > 0 else 0; m.grid(f"Tentacle{n}", {(0, 0, 0): "Mint"}, (.55, .55, .16), g @ Matrix.Translation((i * long - .27, j * w - .27, z - .08)))
