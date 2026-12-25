"""Chandelier, a purple anglerfish with needle teeth and a lure that branches into three bulbs. Sheet 04-Midnight-Zone-400m/31-33.png, row 2."""
KIND = "Puffer"
m = StudModel("Chandelier", [("Purple", "8550C2", True), ("Lip", "A96BDD", True), ("Dark", "54267E", True), ("Darker", "431C68", True), ("Maw", "24092F", False), ("Fin", "A846B8", True), ("FinDeep", "80309A", True), ("Pink", "FF90F6", True),
    ("Magenta", "EE1FD0", True), ("Tooth", "FBE9C6", False), ("Peach", "FF9C94", True), ("Bulb", "FFE27A", True), ("Eye", "EE1FD0", False), ("White", "FFFFFF", False)], OUT)
c = 1.1; NOSE = 5.6; LOW = -2.95
N = {"p": "Purple", "l": "Lip", "d": "Dark", "k": "Darker", "m": "Maw", "f": "Fin", "e": "FinDeep"}
box = lambda part, color, size, at: m.grid(part, {(0, 0, 0): color}, size, Matrix.Translation(Vector(at) - Vector(size) / 2))
m.part("Head", (0, 1.0, .32)); m.part("Jaw", (0, 1.33, -.89)); m.part("Torso", (0, 0, .32))

# body: the mouth is a gap in front of a dark throat wall. The jaw is its own piece
body = slices([("00000", "p"), ("03000", "l"), ("55000", "p"), ("55555", "ppppp"), ("35555", "ddddk"), ("35553", "ddddk"), ("35553", "ddddk"), ("03330", "ddddk"), ("01100", "d")], N)
body.update({(i, -4, k): "Maw" for i in (-1, 0, 1) for k in (1, 2)})
for i in (-2, 2): body.update({(i, j, k): "Maw" for j in (-3, -4) for k in (3, 4)}); body.update({(i, -6, 3): "Pink", (i, -5, 1): "Magenta", (i, -7, 1): "Magenta"})
for i in (-1, 1): body[i, -8, 3] = "Pink"
m.grid("Torso", body, (c, c, c), at_middle(c, NOSE, LOW))
jaw = slices([("3", "l"), ("5", "p"), ("5", "p")], N); m.grid("Jaw", jaw, (c + .02, c + .02, c), at_middle(c + .02, NOSE - .06, LOW - .03))
for x in (1, -1):
    box("Head", "Eye", (1.1, 1.1, 1.2), (x * 2.25, NOSE - 2 * c - .5, LOW + 4 * c)); box("Head", "White", (.5, .5, .5), (x * 2.6, NOSE - 2 * c - .12, LOW + 4.25 * c))
UPPER, LOWER = LOW + 3 * c, LOW + c - .03
for x in (1, -1):
    for px, py, h in ((.5, 4.2, 1.3), (1.35, 4.2, 1.0), (2.4, 3.05, 1.0)): box("Head", "Tooth", (.5, .5, h), (x * px, py, UPPER - h / 2 + .05))
    for px, py, h in ((.95, 5.2, 1.2), (2.35, 4.1, 1.1)): box("Jaw", "Tooth", (.5, .5, h), (x * px, py, LOWER + h / 2 - .05))

# the lure: a stiff stalk that belongs to the head, then three branches that swing, with a bulb on each
b = .8; at = Matrix.Translation((-b / 2, .7, LOW + 5 * c - .1)); m.part("Lure", (0, 3.1, 5.0))
m.grid("Head", {(0, j, k): "Dark" for j, k in ((0, 0), (0, 1), (0, 2), (0, 3), (1, 3), (2, 3))}, (b, b, b), at)
m.grid("Lure", {q: "Dark" for q in [(0, j, 3) for j in (3, 4, 5, 6)] + [(i, 4, 3) for i in (-3, -2, -1, 1, 2, 3)]}, (b, b, b), at)
for x, j in ((0, 6), (3, 4), (-3, 4)): p = Vector((x * b, .7 + (j + .5) * b, LOW + 5 * c - .1 + 3 * b)); box("Lure", "Peach", (1.0, 1.0, .5), p - Vector((0, 0, .2))); box("Lure", "Bulb", (1.3, 1.3, 1.2), p - Vector((0, 0, 1.0)))

for part, pivot, rows, front, top in (("DorsalFin", (0, -.95, 2.2), [".fe.", "efef", "efef"], .3, LOW + 7 * c), ("Tail", (0, -3.56, .32), [".ff", "eee", "fff", "eee", ".ff"], -3.4, LOW + 5.5 * c)):
    w = c * (.92 if part == "Tail" else .96); m.part(part, pivot); m.grid(part, drawn(rows, N), (w, c, c), at_middle(w, front, top + .04))      # a bit thinner than the body, so no faces share a plane
s = .95; t = .5; both_sides(m, "Fin", (2.3, .57, -.57), drawn_flat([".ff", "eee", ".ff"], N), (s, s, t), frame((2.4, .57, -.57), (.76, -.63, -.1), (0, 0, 1)) @ Matrix.Translation((0, -s / 2, -t / 2)))
