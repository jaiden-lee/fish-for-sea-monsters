"""Lockpick, a swordfish with a golden key for a bill and a stained-glass sail. Sheet 03-Sunken-City-150m/22-24.png, row 1."""
KIND = "Fish"
m = StudModel("Lockpick", [("Steel", "9DA7CE", True), ("SteelDeep", "7A85B2", True), ("Cream", "FCE0B2", True), ("Blue", "0F50EA", True), ("BlueDeep", "0A38B4", True), ("Gold", "FFD21A", True), ("GoldDeep", "F0AC0C", True), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
NAMES = {"s": "Steel", "d": "SteelDeep", "c": "Cream", "b": "Blue", "n": "BlueDeep", "y": "Gold", "o": "GoldDeep"}
c = .74; NOSE = 3.6; TOP = .95
for name, at in (("Head", (0, .87, 0)), ("Torso", (0, 0, 0)), ("Tail", (0, NOSE - 10 * c, 0)), ("DorsalFin", (0, -1.2, .85)), ("AnalFin", (0, -2.2, -1.1))): m.part(name, at)

# body, seen from the side with the nose to the left: a narrow snout, big round eyes and a long slim back
WIDE = ["0033333300", "1133333311", "1133333311"]
SKIN = ["ssssdsssss", "ssssdyysss", "ccccccycyc"]
body = {(i, -1 - j, -1 - r): NAMES[SKIN[r][j]] for r, row in enumerate(WIDE) for j, w in enumerate(row) for i in range(-(int(w) // 2), int(w) // 2 + 1) if w != "0"}
for i in (-1, 1): body.update({(i, -j, k): "Ink" for j in (3, 4) for k in (-2, -3)})
m.grid("Torso", body, (c, c, c), at_middle(c, NOSE, TOP))
e = .36; f = Matrix.Translation((1.5 * c + .05 - e, NOSE - 2 * c + .05 - e, TOP - 1.14 * c - e))
for q in (Matrix.Identity(4), MIRROR):
    m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), q @ f)
    m.grid("Head", {(0, 0, 0): "Ink"}, (.1, .9, .18), q @ Matrix.Translation((.5 * c - .05, NOSE - 2 * c + .02, TOP - 2.6 * c)))      # a small smile

# the key: a clover ring, a collar and two teeth
k = .46; KEY = [".yyy.....", "yy.yy....", "y...yoyyy", "yy.yy.y.y", ".yyy....."]
m.grid("Head", drawn(KEY, NAMES), (k, k, k), at_middle(k, NOSE + 8.5 * k, TOP - 2 * c + 2.5 * k))

for part, rows, front, top in (("DorsalFin", ["..nbn..", ".bbybb.", "bbybybb", "byybyyb"], 2, 4), ("Tail", ["..bb", ".byb", "byb.", "byb.", ".byb", "..bb"], 10, 1), ("AnalFin", ["bb"], 6, -3)):
    m.grid(part, drawn(rows, NAMES), (c, c, c), at_middle(c, NOSE - front * c, TOP + top * c))
s = .75; both_sides(m, "Fin", (.95, .3, -.75), drawn_flat(["bbb", "yyb"], NAMES), (s, s, s * .7), frame((.9, .3, -.75), (.74, -.55, -.5), (0, .3, 1)) @ Matrix.Translation((-.1, -s, -s * .35)))
