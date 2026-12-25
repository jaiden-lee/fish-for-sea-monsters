"""Bluebell, an open blue mussel with a happy orange face inside. Sheet 02-Kelp-Forest-50m/10-12.png, row 1."""
def KIND(r):
    """The Clam kind with the same bones, but the lid closes about half as far, so it never covers or cuts into the big face."""
    return {**r["KINDS"]["Clam"], "fins": [r["hinge"]("TopShell", "Body", r["Y"], [(r["X"], 8.5, 0, r["clap"])]), r["hinge"]("Pearl", "Body", r["Z"], [(r["Y"], 4, .8), (r["X"], 3, 0)])]}


m = StudModel("Bluebell", [("Blue", "3D35B0", True), ("Plum", "5B34C4", True), ("Petal", "A9BBFF", True), ("Rim", "F9DDE0", True),
    ("Orange", "FF7F0E", True), ("Frill", "FFA63F", True), ("Tongue", "FF6F8E", False), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = 1.2; s = (c, c, .8); FRONT, BACK = 4.3, -4.05
WIDE = [3, 5, 5, 5, 5, 5, 3]              # the shell from above, front to back
def layer(widths, k, color): return {(i, -1 - j, k): color for j, w in enumerate(widths) for i in range(-(w // 2), w // 2 + 1) if w}
place = lambda z: Matrix.Translation((-c / 2, FRONT, z))

# bottom shell
low = {**layer(WIDE, -1, "Rim"), **layer([0, 3, 5, 5, 5, 3, 0], -2, "Blue")}
for i in (-1, 1): low.update({(i, j, -2): "Plum" for j in range(-6, -1)})
m.part("Torso", (0, 0, -1)); m.grid("Torso", low, s, place(0))

# top shell: a hollow lid with a pale rim, tilted open around the hinge at the back. Pale petals fan out from the hinge
lid = {**layer(WIDE, 0, "Rim"), **layer(WIDE, 1, "Blue"), **layer([0, 3, 3, 3, 3, 3, 0], 2, "Plum")}
for i in (-1, 0, 1):
    for j in range(-6, -1): lid.pop((i, j, 0))
for i, j, k in ((0, -5, 2), (0, -4, 2), (2, -5, 1), (2, -4, 1), (0, -2, 2), (1, -1, 1)): lid[i, j, k] = lid[-i, j, k] = "Petal"
m.part("TopShell", (0, BACK, 0)); m.grid("TopShell", lid, s, Matrix.Translation((0, BACK, 0)) @ Matrix.Rotation(math.radians(23), 4, "X") @ Matrix.Translation((0, -BACK, 0)) @ place(.03))

# the soft body: a face on a frill
p = .74; NOSE = 3.0
m.part("Pearl", (0, .3, -.1))
soft = slices([("005", "f"), ("557", "oof"), ("557", "oof"), ("557", "oof"), ("055", "oof")], {"o": "Orange", "f": "Frill"})
for i in (-2, 2): soft.update({(i, -2, k): "Ink" for k in (1, 2)})
m.grid("Pearl", soft, (p, p, p), at_middle(p, NOSE + p, -.05))
e = .3; f = Matrix.Translation((2.5 * p + .05 - e, NOSE + .05 - e, -.05 + 3 * p - .08 - e))
for g in (f, MIRROR @ f): m.grid("Pearl", {(0, 0, 0): "White"}, (e, e, e), g)
a = .34; m.grid("Pearl", {(i, 0, k): "Tongue" if i == 0 and k < 0 else "Ink" for i in (-1, 0, 1) for k in (0, -1) if i == 0 or k == 0}, (a, .1, a), Matrix.Translation((-a / 2, NOSE - .02, 1.35)))
