"""Relic, a grumpy stonefish that carries a mossy sea temple on its back. Sheet 03-Sunken-City-150m/22-24.png, row 2."""
KIND = "Puffer"                          # the body stays stiff, so the temple doesn't bend
m = StudModel("Relic", [("Tan", "D09F78", True), ("TanDeep", "B98863", True), ("Umber", "8F786C", True), ("Bark", "74605A", True), ("Sand", "E6C08E", True), ("SandDeep", "A67F5B", True), ("Lip", "FDE4B8", True),
    ("Stone", "DDC296", True), ("StoneDeep", "BFA177", True), ("Rune", "86705B", False), ("Moss", "76B31C", True), ("MossDeep", "558C12", True), ("Dark", "2E2C1A", False), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
NAMES = {"t": "Tan", "d": "TanDeep", "u": "Umber", "b": "Bark", "a": "Sand", "e": "SandDeep", "l": "Lip", "s": "Stone", "S": "StoneDeep", "m": "Moss", "M": "MossDeep", "D": "Dark", "I": "Ink"}
c = .95; NOSE = 5.1; TOP = 2.05
for name, at in (("Head", (0, 1.5, 0)), ("Torso", (0, 0, 0)), ("Tail", (0, NOSE - 10 * c, .4)), ("AnalFin", (0, -2.8, -1.4))): m.part(name, at)

# body, seen from the side with the nose to the left: how wide each block column is, then its color
WIDE = ["0035555530", "0555555533", "3555555533", "0555555330"]
SKIN = ["ttttmmmmmu", "tIIumumumu", "lttbtuubuu", "dtttttbttt"]
body = {(i, -1 - j, -1 - r): NAMES[SKIN[r][j]] for r, row in enumerate(WIDE) for j, w in enumerate(row) for i in range(-(int(w) // 2), int(w) // 2 + 1) if w != "0"}
for i in (-2, 2): body[i, -1, -4] = "Lip"                            # the corners of the mouth hang down
for i in (-1, 0, 1): body[i, -1, -4] = "TanDeep"; body[i, -2, -2] = "Tan"
body[0, -3, 0] = body[0, -4, 0] = "Sand"; body[0, -4, -1] = "Tan"      # spikes on the forehead
# temple, two mossy towers in front and one behind
for i in (-1, 0, 1):
    for j in (-6, -7, -8):
        for k in (0, 1): body[i, j, k] = "Dark" if (i == 0 or j == -7) and not (i == 0 and j == -7) else "Stone"
for i, j in ((-2, -5), (2, -5), (0, -10)): body[i, j, -1 if i == 0 else 0] = body[i, j, 0] = "StoneDeep"; body[i, j, 1] = "Moss"
m.grid("Torso", body, (c, c, c), at_middle(c, NOSE, TOP))
r = 1.15; m.grid("Torso", {(i, j, 0): "Stone" for i in (-1, 0, 1) for j in (-1, 0, 1)}, (r, r, .85), Matrix.Translation((-r / 2, NOSE - 6.5 * c - r / 2, TOP + 1.95 * c)))
a = .3; m.grid("Torso", {(i, 0, -k): "Rune" for k, row in enumerate(["x.x.x", "xxxxx", "..x.."]) for i, ch in enumerate(row, -2) if ch == "x"}, (a, .1, .25), Matrix.Translation((-a / 2, NOSE - 6.5 * c + 1.5 * r - .02, TOP + 1.95 * c + .55)))

# heavy brows that slant down toward the front, and glints under them
b = .8; f = frame((2.5 * c - .55, NOSE - 3.15 * c, TOP - .75 * c), (-.12, 1, -.42), (0, 0, 1))
e = .36; g = Matrix.Translation((2.5 * c + .05 - e, NOSE - c + .05 - e, TOP - 1.6 * c - e))
for q in (Matrix.Identity(4), MIRROR): m.grid("Head", {(i, 0, 0): "Sand" for i in range(3)}, (b, .55, b), q @ f); m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), q @ g)

# carved plaques on the sides, and tridents on the roof
for x, y, z, w in ((2.5 * c, NOSE - 5.5 * c, TOP - 1.1 * c, 1.3), (1.5 * c, NOSE - 9 * c, TOP - 1.4 * c, 1.0)):
    for q in (Matrix.Identity(4), MIRROR):
        m.grid("Torso", {(0, 0, 0): "Stone"}, (.4, w, w), q @ Matrix.Translation((x - .2, y - w / 2, z - w / 2))); w2 = w * .45
        m.grid("Torso", {(0, 0, 0): "Rune"}, (.1, w2, w2), q @ Matrix.Translation((x + .18, y - w2 / 2, z - w2 / 2)))

rays_ = lambda rows: drawn_flat(rows, NAMES)
m.grid("Tail", drawn([".ae", "eaa", "aee", "eaa", ".ae"], NAMES), (c, c, c), at_middle(c, NOSE - 9.6 * c, TOP - .1))
m.grid("AnalFin", drawn([".e", "ae"], NAMES), (c, c, c), at_middle(c, NOSE - 7 * c, TOP - 3 * c))
s = .76; both_sides(m, "Fin", (2.05, 1.1, -.8), drawn_flat([".aaa", "eeee", "aaaa", ".eee"], NAMES), (s, s, s * .6), frame((1.95, 1.2, -.8), (.70, -.70, -.2), (-.15, -.1, 1)) @ Matrix.Translation((0, 0, -.25)))
both_sides(m, "Pelvic", (.95, 2.5, -1.45), drawn_flat(["ee", "aa"], NAMES), (s, s, s * .6), frame((.95, 2.5, -1.4), (.35, -.35, -.9), (0, 1, -.4)) @ Matrix.Translation((-.1, 0, -.25)))
