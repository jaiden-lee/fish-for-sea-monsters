"""Skipper, a yellow watchman goby with plump cheeks and blue dots. Sheet 01-Coral-Reef-0m/04-06.png, row 1."""
KIND = "Fish"
m = StudModel("Skipper", [("Yellow", "FFD200", True), ("YellowDeep", "F2BE00", True), ("Cream", "FEE6BA", True), ("Blue", "007AFB", True), ("Cheek", "FF9478", True),
    ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Tongue", "FF6F8E", False)], OUT)
c = .6; NOSE, LOW = 3.5, -1.0; NAMES = {"y": "Yellow", "d": "YellowDeep", "c": "Cream", "b": "Blue"}      # block size, front of the face, bottom of the belly
m.part("Head", (0, 1.0, .2)); m.part("Torso", (0, 0, .2))

# body, eyes and cheeks in one grid
body = slices([("0333", "yyyc"), ("3553", "yyyc"), ("3553", "yyyc"), ("3553", "yyyc"), ("3553", "yyyc"), ("3553", "yyyc"), ("0333", "yyyc"), ("0333", "yyyc"), ("0110", "y")], NAMES)
def paint(name, *blocks):
    for i, j, k in blocks: body[i, -j, k] = body[-i, -j, k] = name
paint("Ink", (2, 2, 2), (2, 2, 1)); paint("Cheek", (2, 3, 1), (2, 4, 1)); paint("Blue", (1, 3, 3), (2, 5, 2), (1, 7, 2))
m.grid("Torso", body, (c, c, c), at_middle(c, NOSE, LOW))
e = .3; f = Matrix.Translation((2.5 * c + .05 - e, NOSE - c + .05 - e, LOW + 2.8 * c - e))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), g)
a = .22; m.grid("Head", {(i, 0, -r): {"x": "Ink", "t": "Tongue"}[ch] for r, row in enumerate(["x..x", "xxxx", ".tt."]) for i, ch in enumerate(row, -2) if ch != "."}, (a, .1, a), Matrix.Translation((0, NOSE - .02, .12)))

# upright fins
for part, pivot, rows, front, top in (("Tail", (0, -2.0, .2), ["..y", "yby", "yby", "yby", "..y"], 9, 4.5), ("DorsalFin", (0, .6, 1.4), [".yy", "yyy", "bbb"], 3, 7),
        ("BackFin", (0, -1.2, .8), ["yy", "bb"], 7, 5), ("AnalFin", (0, -1.0, -1.0), ["cc"], 6, 0)):
    m.part(part, pivot); m.grid(part, drawn(rows, NAMES), (c, c, c), at_middle(c, NOSE - front * c, LOW + top * c))

# side fins, turned out and back
s = .5; both_sides(m, "Fin", (1.4, .6, -.2), drawn_flat([".yd", "yyd", ".yd"], NAMES), (s, s, s * .7), frame((1.3, .6, -.15), (.74, -.67, 0), (-.30, -.34, 1)) @ Matrix.Translation((0, -s / 2, -s * .35)))
s = .46; both_sides(m, "Pelvic", (.5, 1.15, -.85), {(0, 0, 0): "Cream", (1, 0, 0): "Cream"}, (s, s, s), frame((.5, 1.15, -.85), (.35, -.45, -.85), (0, 1, -.5)) @ Matrix.Translation((0, -s / 2, -s / 2)))
