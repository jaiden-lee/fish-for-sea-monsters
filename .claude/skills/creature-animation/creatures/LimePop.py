"""LimePop, a round pufferfish with cream spikes, dark spots and pink lips. Sheet 01-Coral-Reef-0m/07-09.png, row 2."""
KIND = "Puffer"
m = StudModel("LimePop", [("Lime", "B6E111", True), ("LimeDeep", "99C503", True), ("Spot", "4A9A22", True), ("Belly", "F2E6A8", True), ("Spike", "FEECC3", True), ("Cheek", "FE8F92", True),
    ("Lip", "FE8088", False), ("Mouth", "6B1420", False), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .72; NOSE = 2.3; LOW = -3.5 * c; NAMES = {"l": "Lime", "d": "LimeDeep", "b": "Belly"}      # block size, front of the face, bottom of the belly
m.part("Head", (0, .7, 0)); m.part("Torso", (0, 0, 0))

# a round body, seven blocks wide and tall, with the face painted on
MID, FULL = "0577750", "5777775"
body = slices([(w, "llllbbb") for w in ("0055500", MID, FULL, FULL, MID, "0035300")], NAMES)
def paint(name, *blocks):
    for i, j, k in blocks: body[i, -j, k] = body[-i, -j, k] = name
paint("Ink", (3, 2, 4), (3, 2, 3), (3, 3, 4), (3, 3, 3)); paint("Cheek", (3, 3, 2), (3, 2, 2))
paint("Spot", (1, 4, 6), (2, 2, 5), (3, 4, 5), (3, 5, 3), (1, 6, 4), (3, 4, 1), (1, 2, 1))
m.grid("Torso", body, (c, c, c), at_middle(c, NOSE, LOW))
e = .36; f = Matrix.Translation((3.5 * c + .05 - e, NOSE - c + .05 - e, LOW + 4.8 * c - e))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), g)
for name, w, y in (("Lip", 1.2, 0), ("Mouth", .42, .03)): m.grid("Head", {(0, 0, 0): name}, (w, .4, w), Matrix.Translation((-w / 2, NOSE - .05 + y, -w / 2 - .1)))

# one block for each spike, standing straight out of the skin
w, long = .44, .95
ROOM = at_middle(c, NOSE, LOW).inverted()
def skin(d):                             # where a line from the middle leaves the body
    t = 0
    while tuple(math.floor(q / c) for q in ROOM @ (d * t)) in body: t += .02
    return d * t
for x, y, z in [(0, .1, 1), (0, 1.2, .95), (0, -1.1, .95), (1, .12, .9), (1, -1.1, .7), (.8, 1.05, -.85)]:
    d = Vector((x, y, z)); at = skin(d.normalized()); f = frame(at, d, (0, 0, 1) if abs(x) + abs(y) > .2 else (0, 1, 0)) @ Matrix.Translation((-.2, -w / 2, -w / 2))
    for g in (f, MIRROR @ f) if x else (f,): m.grid("Head" if y > .4 else "Torso", {(0, 0, 0): "Spike"}, (long, w, w), g)

m.part("Tail", (0, -2.0, 0)); m.grid("Tail", drawn([".ld", ".ld", "lld", ".ld", ".ld"], NAMES), (c, c, c), at_middle(c, NOSE - 6 * c, 2.5 * c))
s = .54; both_sides(m, "Fin", (2.45, -.1, -.35), drawn_flat([".ld", "lld", ".ld"], NAMES), (s, s, s * .7), frame((2.4, -.1, -.35), (.78, -.62, 0), (-.2, -.2, 1)) @ Matrix.Translation((0, -s / 2, -s * .35)))
