"""Pickle, a long green wrasse with a purple zigzag and big pink lips. Sheet 02-Kelp-Forest-50m/10-12.png, row 3."""
KIND = "Fish"
m = StudModel("Pickle", [("Green", "9FD414", True), ("Lime", "EEF21A", True), ("Cream", "FDE7B3", True), ("Purple", "7027A8", True), ("Violet", "B446D8", True),
    ("Lips", "FF7F92", True), ("Throat", "5A1230", False), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .7; s = (c, c, c); NOSE, LOW = 3.45, -1.7; NAMES = {"g": "Green", "c": "Cream", "p": "Purple", "v": "Violet", "l": "Lime"}
m.part("Head", (0, 1.8, 0)); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, -2.75, .05)); m.part("DorsalFin", (0, -.4, 1.5)); m.part("AnalFin", (0, -1.2, -1.2))

# body and eyes, with a purple zigzag. Yellow shows between its teeth
body = slices([("03330", "ggggc"), ("35553", "gggcc"), ("35553", "ggggc"), ("35553", "glpgc"), ("35553", "gppgc"), ("35553", "glpgc"), ("33333", "gppgc"), ("01110", "ggpgc")], NAMES)
for i in (-2, 2): body.update({(i, j, k): "Ink" for j in (-2, -3) for k in (2, 3)})
for b in ((0, -2, 4), (1, -4, 4), (-1, -4, 4), (1, -6, 4), (-1, -6, 4)): body[b] = "Cream"
body[0, -1, 2] = "Throat"                 # shows through the hole in the lips
m.grid("Torso", body, s, at_middle(c, NOSE, LOW))
e = .32; f = Matrix.Translation((2.5 * c + .05 - e, NOSE - c + .05 - e, LOW + 4 * c - .06 - e))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), g)
p = .34; m.grid("Head", {(i, 0, k): "Lips" for i in range(4) for k in range(4) if (i in (1, 2)) != (k in (1, 2))}, (p, .55, p), Matrix.Translation((-2 * p, NOSE - .04, LOW + 2.5 * c - 2 * p)))

# upright fins, striped
for part, rows, front, top in (("Tail", [".vv", "ppp", "vvv", "ppp", ".vv"], 8, 5), ("DorsalFin", [".pvpv", "pvpvp"], 2, 7), ("AnalFin", ["..v", "vpv", ".v."], 4, 1)):
    m.grid(part, drawn(rows, NAMES), s, at_middle(c, NOSE - front * c, LOW + top * c))

w = .66; both_sides(m, "Fin", (1.5, 1.4, -.7), drawn_flat(["pp", "vv", "pp"], NAMES), (w, w, .36), frame((1.4, 1.5, -.75), (.86, -.5, -.06), (-.1, -.1, 1)) @ Matrix.Translation((0, -w / 2, -.18)))
w = .55; both_sides(m, "Pelvic", (.55, 1.6, -1.4), drawn_flat(["vp"], NAMES), (w, w, .36), frame((.55, 1.55, -1.35), (.32, -.5, -.85), (0, 1, -.5)) @ Matrix.Translation((0, -w / 2, -.18)))
