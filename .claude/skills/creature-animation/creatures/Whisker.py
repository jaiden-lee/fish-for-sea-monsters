"""Whisker, a spotted bamboo shark with striped fins and barbels. Sheet 02-Kelp-Forest-50m/16-18.png, row 1."""
KIND = "Fish"
m = StudModel("Whisker", [("Brown", "AB6440", True), ("Spot", "5C2B1A", True), ("Fin", "7F4328", True), ("Tan", "D08A45", True), ("Cream", "FBE3A6", True), ("Band", "F4C878", True),
    ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .62; s = (c, c, c); NOSE, LOW = 3.75, -1.2; NAMES = {"b": "Brown", "s": "Spot", "f": "Fin", "t": "Tan", "c": "Cream", "y": "Band"}
m.part("Head", (0, 1.7, .1)); m.part("Torso", (0, 0, .1)); m.part("Tail", (0, -3.1, 0)); m.part("DorsalFin", (0, -.4, 1.0)); m.part("BackFin", (0, -2.1, .6)); m.part("AnalFin", (0, -2.0, -.4))

# body: brown on top, cream below, with a few dark spots
body = slices([("0330", "bbcc"), ("3553", "bbcc"), ("3553", "bbcc"), ("3553", "bbcc"), ("3553", "bbcc"), ("3550", "bbcc"), ("3550", "bbcc"), ("3330", "bbcc"), ("0330", "bbcc"), ("0330", "bbcc"), ("0110", "bbtt")], NAMES)
for i in (-2, 2): body.update({(i, j, k): "Ink" for j in (-2, -3) for k in (1, 2)})
for i, j, k in [(0, -2, 3), (1, -4, 3), (2, -6, 2), (1, -8, 3), (1, -10, 2)]: body[i, j, k] = body[-i, j, k] = "Spot"
m.grid("Torso", body, s, at_middle(c, NOSE, LOW))
e = .3; f = Matrix.Translation((2.5 * c + .05 - e, NOSE - c + .05 - e, LOW + 3 * c - .06 - e))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), g)
a = .26; m.grid("Head", {(i, 0, -r): "Ink" for r, row in enumerate(["x..x", ".xx."]) for i, ch in enumerate(row, -2) if ch == "x"}, (a, .1, a), Matrix.Translation((0, NOSE - .02, LOW + 1.55 * c)))
for x in (1, -1):                         # gills
    for y in (1.62, 1.28): m.grid("Head", {(0, 0, 0): "Spot"}, (.1, .16, .8), Matrix.Translation((x * 2.5 * c - .05, y, LOW + c + .06)))

# upright fins, each with one pale band
for part, rows, front, top in (("Tail", ["..yf", ".fyf", "tfy.", ".ff."], 11, 4.5), ("DorsalFin", ["..f", ".yy", "fff"], 4, 7), ("BackFin", [".f", "yy"], 8, 5)):
    m.grid(part, drawn(rows, NAMES), s, at_middle(c, NOSE - front * c, LOW + top * c))

w = .66; both_sides(m, "Fin", (1.3, .85, -.55), drawn_flat(["ftt", "ftt"], NAMES), (w, w, .34), frame((1.15, .9, -.45), (.74, -.55, -.42), (0, .35, 1)) @ Matrix.Translation((0, 0, -.17)))
w = .5; f = frame((.3, -2.0, -.35), (.55, -.35, -.75), (0, 1, -.4)) @ Matrix.Translation((0, -w / 2, -.17))
for g in (f, MIRROR @ f): m.grid("AnalFin", drawn_flat(["ft"], NAMES), (w, w, .34), g)

# barbels hang from the lip
for name, x in (("Right", 1), ("Left", -1)):
    m.part(name + "Whisker", (.8 * x, 3.5, -.55)); m.grid(name + "Whisker", {(0, 0, k): "Cream" for k in range(2)}, (.22, .22, .42), Matrix.Translation((x * .98 - .11, 3.42, -1.36)))
