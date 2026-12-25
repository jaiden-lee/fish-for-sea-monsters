"""Gargoyle, a stone hammerhead shark with turquoise runes and a gold brow. Sheet 03-Sunken-City-150m/25-27.png, row 1."""
KIND = "Fish"
m = StudModel("Gargoyle", [("Stone", "756D90", True), ("StoneDeep", "655D7E", True), ("StoneLight", "8C84A4", True), ("Slab", "B5A3AE", True), ("Sand", "E1C8B3", True), ("Rune", "01EEE4", False), ("Gold", "FDC61D", True),
    ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Mouth", "8E2A36", False), ("Tooth", "FFF1DC", False)], OUT)
NAMES = {"s": "Stone", "d": "StoneDeep", "l": "StoneLight", "p": "Slab", "a": "Sand", "r": "Rune", "M": "Mouth"}
c = .8; NOSE = 5.0; TOP = 1.45
for name, at in (("Head", (0, 2.7, .2)), ("Torso", (0, 0, .2)), ("Tail", (0, NOSE - 10 * c, .1)), ("DorsalFin", (0, .6, 1.3)), ("AnalFin", (0, -1.6, -.5))): m.part(name, at)

# body, seen from the side with the nose to the left: how wide each block column is, then its color
WIDE = ["5555555310", "5555555331", "5555553330", "0555533000"]
SKIN = ["ssssppslss", "ssssrrrsss", "Masssssraa", "aaaaaaaaaa"]
body = {(i, -1 - j, -1 - r): NAMES[SKIN[r][j]] for r, row in enumerate(WIDE) for j, w in enumerate(row) for i in range(-(int(w) // 2), int(w) // 2 + 1) if w != "0"}
for i in range(-2, 3): body[i, -1, -3] = "Mouth" if abs(i) < 2 else "Sand"
for i in (-1, 0, 1): body.update({(i, -j, -1): "Stone" for j in (5, 6, 7)})
# the hammer: a pod with an eye at each end, and runes on top and in front
for i in (3, 4):
    for j in (1, 2):
        for k in (-1, -2): body[i, -j, k] = body[-i, -j, k] = "Ink" if (i, j) == (4, 1) else "StoneLight" if i == 4 else "Stone"
for i in (-1, 1): body.update({(i * a, -j, k): "Rune" for a, j, k in ((1, 1, -2), (2, 1, -2), (2, 1, -1), (2, 2, -1), (3, 2, -1))})
body[0, -1, 0] = body[0, -2, 0] = body[0, -1, -1] = "Gold"; body[0, -3, -1] = body[0, -4, -1] = "Slab"
m.grid("Torso", body, (c, c, c), at_middle(c, NOSE, TOP))
e = .42; f = Matrix.Translation((4.5 * c + .05 - e, NOSE + .05 - e, TOP - .3 - e))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), g)
t = .4; y = NOSE - .14
for x, z in ((-1.0, TOP - 2 * c - t), (.6, TOP - 2 * c - t)): m.grid("Head", {(0, 0, 0): "Tooth"}, (t, .24, t), Matrix.Translation((x, y, z)))

for part, rows, front, top in (("Tail", ["..ss", ".srs", "ssr.", "ssr.", ".srs", "..ss"], 10, 1), ("DorsalFin", ["..ss", ".srs", "ssrs"], 4, 3), ("AnalFin", ["dd", ".d"], 7, -3)):
    m.grid(part, drawn(rows, NAMES), (c, c, c), at_middle(c, NOSE - front * c, TOP + top * c))
s = .8; both_sides(m, "Fin", (1.15, 1.7, -.6), drawn_flat(["ll", "ss", "dd"], NAMES), (s, s, s * .7), frame((1.2, 1.5, -.75), (.88, -.2, -.5), (.35, -.1, 1)) @ Matrix.Translation((0, -s / 2, -.28)))
