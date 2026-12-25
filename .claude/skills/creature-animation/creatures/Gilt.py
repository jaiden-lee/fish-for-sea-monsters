"""Gilt, a coin-shaped butterflyfish with a gold labyrinth on its sides. Sheet 03-Sunken-City-150m/19-21.png, row 1."""
KIND = "Fish"
m = StudModel("Gilt", [("Blue", "1848D0", True), ("BlueDeep", "0F36AC", True), ("Gold", "FFD008", True), ("GoldDeep", "F5AE00", True), ("Cream", "FFE8C0", True), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .82; TOP = 3.5 * c; NOSE = 5; NAMES = {"b": "Blue", "d": "BlueDeep", "y": "Gold", "o": "GoldDeep", "c": "Cream", "I": "Ink"}
for name, at in (("Head", (0, 2.9, 0)), ("Torso", (0, 0, 0)), ("Tail", (0, NOSE - 9 * c, 0)), ("DorsalFin", (0, -.4, TOP - .1)), ("BellyFin", (0, -.5, .1 - TOP))): m.part(name, at)

# body, seen from the side with the nose to the left: how wide each block column is, then its color. The gold line is one long spiral
WIDE = ["000133300", "003355530", "055555553", "355555553", "355555553", "000555530"]
SKIN = ["cccbbbbbb", "ccbyyyyyy", "ccIybbbby", "ccIybyyby", "cccybybby", "ccbybyyyy"]
body = {(i, -1 - j, 6 - r): NAMES[SKIN[r][j]] for r, row in enumerate(WIDE) for j, w in enumerate(row) for i in range(-(int(w) // 2), int(w) // 2 + 1) if w != "0"}
for i in (-2, 2): body.update({(i, -2, k): "Ink" for k in (3, 4)})
m.grid("Torso", body, (c, c, c), at_middle(c, NOSE, -TOP))
e = .4; f = Matrix.Translation((2.5 * c + .05 - e, NOSE - c + .05 - e, 1.36 * c - e))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), g)
a = .3; m.grid("Head", {(i, 0, -r): "Ink" for r, row in enumerate(["x..x", ".xx."]) for i, ch in enumerate(row, -2) if ch == "x"}, (a, .1, a), Matrix.Translation((0, NOSE - .02, -.55)))

for part, rows, front, top in (("Tail", ["..y", "bby", "bdy", "bby", "..y"], 9, 6), ("DorsalFin", ["..yy", "yoydby", "....y"], 3, 9), ("BellyFin", ["ybbby", ".oy"], 3, 1)):
    m.grid(part, drawn(rows, NAMES), (c, c, c), at_middle(c, NOSE - front * c, top * c - TOP))

s = .7; both_sides(m, "Fin", (2.0, 1.5, -.6), drawn_flat(["yy", "oo", "yy"], NAMES), (s, s, s * .7),
    frame((1.9, 1.5, -.6), (.80, -.60, 0), (-.2, -.25, 1)) @ Matrix.Translation((0, -s / 2, -s * .35)))
