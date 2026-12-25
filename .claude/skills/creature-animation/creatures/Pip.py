"""Pip, a purple and yellow sea slug with a wavy cream skirt and a white plume of gills. Sheet 01-Coral-Reef-0m/01-03.png, row 1."""
KIND = "Slug"
m = StudModel("Pip", [("Yellow", "FFD91C", True), ("Purple", "C67BEB", True), ("Cream", "FEEBD3", True), ("Spot", "FFE45C", True), ("Plume", "FFF7F0", True), ("PlumeDeep", "EBDDD6", True),
    ("Cheek", "FF7096", True), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .7; NOSE, LOW = 3.2, -1.35; NAMES = {"y": "Yellow", "p": "Purple", "c": "Cream"}      # block size, front of the face, bottom of the foot
m.part("Head", (0, 1.6, 0)); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, -1.65, 0))

# foot, back and face in one grid. The cream hem goes up and down along the sides
body = slices([("0333", "ppyy"), ("3555", "ppyy"), ("3555", "ppyy"), ("3555", "ppcy"), ("5555", "ppcy"), ("3555", "ppcy"), ("3553", "ppcy"), ("0353", "ppcy"), ("0133", "pccy")], NAMES)
def paint(name, *blocks):
    for i, j, k in blocks: body[i, -j, k] = body[-i, -j, k] = name
paint("Yellow", (2, 6, 1)); paint("Ink", (2, 2, 2), (2, 2, 1)); paint("Cheek", (2, 3, 1)); paint("Spot", (0, 5, 3), (0, 6, 3), (2, 5, 3), (2, 7, 2), (0, 8, 2), (1, 3, 3))
tail = {b: v for b, v in body.items() if b[1] < -7}
for part, cells in (("Torso", {b: v for b, v in body.items() if b not in tail}), ("Tail", tail)): m.grid(part, cells, (c, c, c), at_middle(c, NOSE, LOW))
e = .28; f = Matrix.Translation((2.5 * c + .05 - e, NOSE - c + .05 - e, LOW + 2.75 * c - e))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), g)
a = .24; m.grid("Head", {(i, 0, -r): "Ink" for r, row in enumerate(["x..x", ".xx."]) for i, ch in enumerate(row, -2) if ch == "x"}, (a, .1, a), Matrix.Translation((0, NOSE - .02, LOW + 1.75 * c)))

# the loose skirt: the hem goes down, up over the foot and down again
frill = {(3, -j, k): "Cream" for j, k in ((4, 1), (5, 1), (6, 2), (7, 1), (8, 1))}
m.part("RightFrill", (2.5 * c, 0, -.4)); m.grid("RightFrill", frill, (c, c, c), at_middle(c, NOSE, LOW))
m.part("LeftFrill", (-2.5 * c, 0, -.4)); m.grid("LeftFrill", {(-i, j, k): v for (i, j, k), v in frill.items()}, (c, c, c), at_middle(c, NOSE, LOW))

def stick(names, s, long, at, out):      # a straight row of blocks, standing at `at` and pointing along `out`
    return {(i, 0, 0): n for i, n in enumerate(names)}, (long, s, s), frame(at, out, (0, 1, .01)) @ Matrix.Translation((0, -s / 2, -s / 2))
both_sides(m, "Feeler", (.65, 1.75, 1.35), *stick(["Yellow", "Purple", "Purple"], .54, .62, (.65, 1.75, 1.3), (.22, -.3, 1)))
m.part("Gills", (0, -1.15, 1.3))
for x, y, z in [(0, .35, 1), (.85, .1, 1), (1.7, -.5, .8), (.6, -1.1, .85)]:
    for q in (x, -x) if x else (0,): m.grid("Gills", *stick(["PlumeDeep", "Plume"], .4, .74, (q * .18, -1.15 + y * .2, 1.3), (q, y, z)))
