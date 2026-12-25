"""Tangle, a striped bass with a back fin of kelp leaves. Sheet 02-Kelp-Forest-50m/13-15.png, row 3."""
KIND = "Fish"
m = StudModel("Tangle", [("Green", "81962A", True), ("Dark", "626420", True), ("Cream", "FEE6B4", True), ("Lime", "BFC40A", True), ("LimeDeep", "939F16", True), ("Vein", "EDED5E", True),
    ("GreenDeep", "687C1E", True), ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Mouth", "4A1218", False), ("Tongue", "FF6F8E", False)], OUT)
c = .68; s = (c, c, c); NOSE, LOW = 4.7, -1.65; NAMES = {"g": "Green", "d": "Dark", "c": "Cream", "l": "Lime", "n": "LimeDeep", "v": "Vein", "e": "GreenDeep"}
m.part("Head", (0, 1.9, .3)); m.part("Torso", (0, 0, .2)); m.part("Tail", (0, -2.45, .03)); m.part("DorsalFin", (0, .1, 1.5)); m.part("AnalFin", (0, -1.3, -1.2))

# body and eyes. The first slice has a gap: the open mouth
body = slices([("03303", "ggggc"), ("35553", "gggcc"), ("35553", "gggcc"), ("35553", "c"), ("35553", "ddddc"), ("35553", "c"), ("35553", "ddddc"), ("33333", "c"), ("03330", "ddddc"), ("01110", "d")], NAMES)
for i in (-2, 2): body.update({(i, j, k): "Ink" for j in (-2, -3) for k in (2, 3)})
for i in (-1, 0, 1): body[i, -2, 1] = "Mouth"
m.grid("Torso", body, s, at_middle(c, NOSE, LOW))
m.grid("Head", {(0, 0, 0): "Tongue"}, (.8, .6, .22), Matrix.Translation((-.4, NOSE - c + .02 - .05, LOW + c - .02)))
e = .33; f = Matrix.Translation((2.5 * c + .05 - e, NOSE - c + .05 - e, LOW + 4 * c - .06 - e))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), g)

# upright fins. The back fin is a row of leaves, each with a bright vein that runs to its tip
for part, rows, front, top in (("Tail", [".gg", "gge", "ee.", "gge", ".gg"], 10, 5), ("DorsalFin", ["...v..", ".vvn.v", "vnnnvn"], 3, 8), ("AnalFin", ["vl"], 7, 1)):
    m.grid(part, drawn(rows, NAMES), s, at_middle(c, NOSE - front * c, LOW + top * c))

# side fins are leaves too
w = .62; both_sides(m, "Fin", (1.6, 1.65, -.4), drawn_flat(["ll.", "vvv", "nn."], NAMES), (w, w, .34), frame((1.45, 1.7, -.4), (.74, -.65, -.16), (-.1, -.25, 1)) @ Matrix.Translation((0, -w / 2, -.17)))
w = .55; both_sides(m, "Pelvic", (.6, 2.0, -1.4), drawn_flat(["vl"], NAMES), (w, w, .34), frame((.6, 2.0, -1.4), (.35, -.55, -.85), (0, 1, -.5)) @ Matrix.Translation((0, -w / 2, -.17)))
