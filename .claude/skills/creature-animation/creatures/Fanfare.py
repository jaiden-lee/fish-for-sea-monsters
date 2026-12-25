"""Fanfare, a pennant butterflyfish with bold stripes and a long sweeping crest. Sheet 01-Coral-Reef-0m/07-09.png, row 1."""
KIND = "Fish"
m = StudModel("Fanfare", [("Yellow", "FDE108", True), ("Amber", "FCBF02", True), ("Cream", "FBE8CB", True), ("Black", "2D2A2E", True), ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Tongue", "FF6F7E", False)], OUT)
c = .56; NOSE, LOW = 3.2, -2.0; NAMES = {"y": "Yellow", "a": "Amber", "c": "Cream", "k": "Black"}      # block size, tip of the snout, bottom of the belly
m.part("Head", (0, 1.2, 0)); m.part("Torso", (0, 0, 0))

# one slice for each stripe
body = slices([("0001000", "c"), ("0013300", "c"), ("0135530", "c"), ("0135530", "c"), ("1335533", "k"), ("1335533", "c"), ("1335533", "y"), ("1333331", "k"), ("1113111", "c"), ("1100011", "k")], NAMES)
for i in (-2, 2): body[i, -3, 3] = body[i, -3, 2] = "Ink"
for b in ((0, -3, 5), (0, -4, 5), (0, -2, 4), (0, -5, 6)): body[b] = "Yellow"
m.grid("Torso", body, (c, c, c), at_middle(c, NOSE, LOW))
e = .27; f = Matrix.Translation((2.5 * c + .05 - e, NOSE - 2 * c + .05 - e, LOW + 3.8 * c - e))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), g)
a, y, z = .2, NOSE - c - .02, LOW + 2.75 * c      # the mouth: a bar, two raised corners and the tongue
for name, x, w, up in (("Ink", -2, 4, -1), ("Ink", -2, 1, 0), ("Ink", 1, 1, 0), ("Tongue", -1, 2, -2)): m.grid("Head", {(0, 0, 0): name}, (w * a, .1, a), Matrix.Translation((x * a, y, z + up * a)))

# the crest streams behind like a pennant
for part, pivot, rows, front, top in (("DorsalFin", (0, -.6, 1.6), ["..yyyyy", "yyyaa.."], 5, 9), ("Tail", (0, -1.9, 0), ["..a", ".ya", "yya", ".ya", "..a"], 9, 6)):
    m.part(part, pivot); m.grid(part, drawn(rows, NAMES), (c, c, c), at_middle(c, NOSE - front * c, LOW + top * c))

s = .48; both_sides(m, "Fin", (1.3, .85, -.5), drawn_flat([".ya", "yya", ".ya"], NAMES), (s, s, s * .7), frame((1.25, .8, -.5), (.74, -.67, 0), (-.30, -.34, 1)) @ Matrix.Translation((0, -s / 2, -s * .35)))
s = .44; both_sides(m, "Pelvic", (.5, .85, -1.5), {(0, 0, 0): "Amber"}, (.7, s, s), frame((.5, .7, -1.8), (.35, -.55, -.85), (0, 1, -.6)) @ Matrix.Translation((0, -s / 2, -s / 2)))
