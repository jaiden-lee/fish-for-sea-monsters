"""Lanternjaw, a gulper eel with a huge gaping mouth, a glowing pink pouch and a whip tail. Sheet 04-Midnight-Zone-400m/34-36.png, row 1."""
KIND = "Serpent"
m = StudModel("Lanternjaw", [("Purple", "641580", True), ("PurpleDeep", "4C1066", True), ("Magenta", "F232B4", True), ("MagentaDeep", "C91F98", True), ("Glow", "FF86EE", True), ("Pale", "FEBEF4", True), ("Throat", "7A0A4A", True),
    ("Tooth", "F6D2C2", False), ("Gill", "C06BE8", True), ("White", "FFFFFF", False), ("Ring", "F232B4", False)], OUT)
c = .9; NOSE = 6.6; LOW = -3.0
N = {"p": "Purple", "d": "PurpleDeep", "m": "Magenta", "n": "MagentaDeep", "g": "Glow", "a": "Pale", "t": "Throat"}
box = lambda part, color, size, at: m.grid(part, {(0, 0, 0): color}, size, Matrix.Translation(Vector(at) - Vector(size) / 2))
m.part("Head", (0, 2.5, .55)); m.part("Jaw", (0, 3.29, .12)); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, -3.95, 1.26))

# skull, throat and body in one grid, with the open mouth in front of the throat
long = 1.04; block = (c, long, c); place = at_middle(c, NOSE, LOW)      # blocks are a little longer than wide, to need fewer
body = slices([("050000", "p"), ("350000", "dp"), ("550000", "dp"), ("555555", "dppppp"), ("355553", "dppppp"), ("333330", "dppppp"), ("333300", "dppppp"), ("033000", "p"), ("011000", "m"), ("001000", "a")], N)
body.update({(i, -4, k): "Throat" for i in (-1, 0, 1) for k in (1, 2, 3)})
for i in (-2, 2): body.update({(i, j, k): "Ring" for j in (-3, -4) for k in (4, 5)}); body.update({(i, -5, k): "Gill" for k in (2, 3, 4)})
for i in (-1, 1): body.update({(i, -7, k): "Gill" for k in (3, 4)}); body[i, -6, 5] = body[i, -8, 4] = "Pale"
body.update({(0, j, 6): "MagentaDeep" if j % 2 else "Magenta" for j in range(-7, -2)}); body.update({(0, j, 7): "Magenta" for j in (-4, -6)})      # the crest
m.grid("Torso", body, block, place)
for x in (1, -1): box("Head", "White", (.95, .95, .95), (x * 1.86, NOSE - 2 * long - .41, LOW + 5.2 * c))

# the jaw holds the glowing pouch
jaw = slices([("003", "p"), ("035", "agp"), ("335", "agp")], N); jaw.update({(i, -3, 1): "Purple" for i in (-2, 2)})
m.grid("Jaw", jaw, (c + .02, long, c), at_middle(c + .02, NOSE - .06, LOW - .03))
UPPER, LOWER = LOW + 4 * c, LOW + c - .03
for x in (1, -1):
    for px, py in ((.75, 6.3), (1.95, 6.2)): box("Head", "Tooth", (.45, .45, 1.0), (x * px, py, UPPER - .45))
    box("Jaw", "Tooth", (.45, .45, 1.0), (x * 1.1, 6.2, LOWER + .45))

m.grid("Tail", {(0, -11, 3): "Purple", (0, -12, 3): "Purple", (0, -12, 4): "Purple", (0, -13, 4): "Pale", (0, -13, 5): "Magenta"}, block, place)
s = .8; t = .42; both_sides(m, "Fin", (1.2, 2.5, -.64), drawn_flat([".mn", "mnm", ".mn"], N), (s, s, t), frame((1.9, 2.4, -.64), (.68, -.72, -.3), (-.1, -.3, 1)) @ Matrix.Translation((0, -s / 2, -t / 2)))
