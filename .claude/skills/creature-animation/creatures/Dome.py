"""Dome, a barreleye fish with a clear glass head and two lime tube eyes inside. Sheet 04-Midnight-Zone-400m/28-30.png, row 1."""
KIND = "Fish"
m = StudModel("Dome", [("Indigo", "3A22A0", True), ("IndigoDeep", "261673", True), ("Violet", "6540F0", True), ("Orchid", "A862FA", True), ("Glass", "3FDCFA", True), ("GlassDeep", "2A8CC6", True),
    ("Shine", "B4F6FF", True), ("Lime", "BEF625", True), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .96; NOSE = 4.95; N = {"i": "Indigo", "d": "IndigoDeep", "v": "Violet", "o": "Orchid", "g": "Glass", "b": "GlassDeep", "s": "Shine"}
box = lambda part, color, size, at: m.grid(part, {(0, 0, 0): color}, size, Matrix.Translation(Vector(at) - Vector(size) / 2))
m.part("Head", (0, -.16, 0)); m.part("Torso", (0, 0, 0))

# the glass head and the body are one grid. Letters go from the top layer to the bottom one
body = slices([("05530", "sbbgg"), ("35553", "sbbgg"), ("35553", "sbbgg"), ("35553", "ggggg"), ("35553", "d"), ("35553", "iiiid"), ("35553", "iiiid"), ("03330", "iiiid"), ("03330", "d")], N)
for i in (-2, -1, 1, 2): body.update({(i, -1, k): "Lime" for k in (2, 3)})
for i in (-2, 2): body.update({(i, j, k): "Lime" for j in (-2,) for k in (2, 3)}); body.update({(i, -3, k): "GlassDeep" for k in (2, 3)})      # the tubes run back from the eyes
for w, j in ((2, -7), (1, -9)):          # two bright stripes on each side
    for i in (-w, w): body.update({(i, j, k): "Orchid" for k in (1, 2, 3)})
m.grid("Torso", body, (c, c, c), at_middle(c, NOSE, -2.5 * c))
for x in (1, -1):                        # pupils wrap the outer corner of each tube
    box("Head", "Ink", (1.15, .9, 1.25), (x * 1.87, NOSE - .4, .5 * c)); box("Head", "White", (.42, .42, .42), (x * 1.75, NOSE - .1, .5 * c + .3))
a = .26; m.grid("Head", {(i, 0, -r): "Ink" for r, row in enumerate(["x..x", ".xx."]) for i, ch in enumerate(row, -2) if ch == "x"}, (a, .1, a), Matrix.Translation((0, NOSE - .02, -.85)))

for part, pivot, rows, front, top in (("Tail", (0, -4.27, 0), ["..vo", ".vvo", "dvo.", ".vvo", "..vo"], -3.6, 2.5 * c), ("DorsalFin", (0, -1.33, 1.76), [".vvo", "vvoo"], .4, 4.5 * c),
                                      ("BellyFin", (0, .8, -2.08), ["vv"], .9, -2.45 * c), ("AnalFin", (0, -2.53, -1.7), ["v"], -1.9, -1.5 * c)):
    w = c * (.92 if part == "Tail" else .96); m.part(part, pivot); m.grid(part, drawn(rows, N), (w, c, c), at_middle(w, front, top + .04))      # a bit thinner than the body, so no faces share a plane
s = .85; t = .5; both_sides(m, "Fin", (1.95, .21, -1.17), drawn_flat([".vov", "vvov", ".vo."], N), (s, s, t), frame((1.95, .1, -1.2), (.74, -.55, -.42), (.2, -.3, 1)) @ Matrix.Translation((0, -s / 2, -t / 2)))
