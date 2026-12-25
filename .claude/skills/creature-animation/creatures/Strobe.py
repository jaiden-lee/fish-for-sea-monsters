"""Strobe, a silver hatchetfish with a deep axe-shaped body and turquoise belly lights. Sheet 04-Midnight-Zone-400m/31-33.png, row 1."""
KIND = "Fish"
m = StudModel("Strobe", [("Silver", "AEB1CC", True), ("SilverLight", "D3D3E6", True), ("Slate", "4E5E96", True), ("Navy", "2F4378", True), ("Belly", "138A9E", True), ("Glow", "12F0EE", True), ("Pale", "8CFDFC", True),
    ("FinDeep", "2590A6", True), ("Fin", "2FE3DC", True), ("Ink", "14183A", False), ("White", "FFFFFF", False), ("Cyan", "3DF3F5", False)], OUT)
c = .97; NOSE = 5.2; LOW = -2.95
N = {"s": "Silver", "l": "SilverLight", "t": "Slate", "n": "Navy", "b": "Belly", "g": "Glow", "p": "Pale", "d": "FinDeep", "f": "Fin"}
box = lambda part, color, size, at: m.grid(part, {(0, 0, 0): color}, size, Matrix.Translation(Vector(at) - Vector(size) / 2))
m.part("Head", (0, 2.51, .43)); m.part("Torso", (0, 0, .43))

# body: thin and deep like an axe. The belly lights are whole stripes
body = slices([("000330", "ssssbb"), ("011330", "lsssgg"), ("133331", "lsssbb"), ("133331", "lsssgg"), ("133331", "llllbb"), ("133331", "ttpngg"), ("133310", "ttnnbb"), ("033310", "ttpngg"), ("003300", "ttnnbb")], N)
body.update({(0, -5, -1): "FinDeep", (0, -6, -1): "Fin"})      # the small belly fin
for i in (-1, 1): body.update({(i, j, k): "Ink" for j in (-3, -4) for k in (3, 4)})
m.grid("Torso", body, (c, c, c), at_middle(c, NOSE, LOW))
for x in (1, -1): box("Head", "Cyan", (.75, .75, .85), (x * 1.13, NOSE - 2 * c - .32, LOW + 4.1 * c)); box("Head", "White", (.4, .4, .4), (x * 1.36, NOSE - 2 * c - .1, LOW + 4.3 * c))
a = .36; m.grid("Head", {(i, 0, -r): "Ink" for r, row in enumerate([".xxxx.", "xxxxxx", "x....x"]) for i, ch in enumerate(row, -3) if ch == "x"}, (a, .12, a), Matrix.Translation((0, NOSE - .04, LOW + 2.75 * c)))

for part, pivot, rows, front, top in (("DorsalFin", (0, -.71, 2.0), ["..ff.", ".fdfd", "...dd"], 1.3, LOW + 8 * c), ("AnalFin", (0, -2.14, -1.14), [".fd", ".ff"], -1.6, LOW + 2 * c),
                                      ("Tail", (0, -4.0, .26), ["..ff", ".dff", "ndf.", ".dff", "..ff"], -3.55, LOW + 6 * c)):
    w = c * (.92 if part == "Tail" else .96); m.part(part, pivot); m.grid(part, drawn(rows, N), (w, c, c), at_middle(w, front, top + .04))      # a bit thinner than the body, so no faces share a plane
s = .9; t = .45; both_sides(m, "Fin", (1.5, 1.37, -.57), drawn_flat([".dff", "ddff", ".df."], N), (s, s, t), frame((1.3, 1.4, -.57), (.74, -.64, -.18), (0, -.1, 1)) @ Matrix.Translation((0, -s / 2, -t / 2)))
