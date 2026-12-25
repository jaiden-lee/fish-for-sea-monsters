"""Hollow, a white frilled shark with a black gaping mouth and rings of thorns around its neck. Sheet 07-The-Void-3000m/58-60.png, row 2."""
KIND = "Fish"
m = StudModel("Hollow", [("White", "EFE6EF", True), ("WhiteDeep", "D3C8DE", True), ("Violet", "8568B6", True), ("VioletDeep", "6C5199", True), ("Stripe", "6A2A96", True), ("Plum", "8C2566", False), ("Bone", "FBE6D8", False),
    ("Gum", "5E1448", False), ("Maw", "1C0620", False), ("Tooth", "FFF1E0", False), ("Red", "F0182C", False), ("Hot", "FF8A7A", False), ("Ink", "1E1030", False)], OUT)
c = 1.75; s = (c, c, c); NOSE, LOW = 13.6, -4.4
NAMES = {"w": "White", "d": "WhiteDeep", "v": "Violet", "u": "VioletDeep", "s": "Stripe", "g": "Gum"}
AT = at_middle(c, NOSE, LOW)
m.part("Head", (0, .4, 0)); m.part("Jaw", (0, 7.2, -2.3)); m.part("Torso", (0, 0, 0))

# body: an upper lip, the back of the mouth, a thin neck inside the collar, then the striped back
body = slices([("03000", "w"), ("35000", "w"), ("35000", "w"), ("35553", "w"), ("03330", "d"), ("03330", "d"), ("03330", "d"), ("03530", "wsssd"), ("03530", "wwwwd"), ("03330", "wsssd"), ("03330", "wwwwd"), ("01110", "wsssd"), ("01110", "wwwwd"), ("00100", "w")], NAMES)
for i, j, k in body:
    if j == -4 and k in (1, 2) and abs(i) < 2: body[i, j, k] = "Maw"
    if abs(i) == 2 and (j, k) in ((-2, 3), (-3, 3)): body[i, j, k] = "Red"
m.grid("Torso", body, s, AT); m.grid("Jaw", slices([("3", "w"), ("5", "w"), ("5", "w")], NAMES), s, AT)


def box(part, size, f, color): m.grid(part, {(0, 0, 0): color}, size, f @ Matrix.Translation([-q / 2 for q in size]))
for k in (1, -1):
    box("Head", (1.0, 3.8, .7), Matrix.Translation((k * (2.5 * c - .15), NOSE - 2 * c, LOW + 3.95 * c)) @ Matrix.Rotation(-.3, 4, "X"), "Ink"); box("Head", (.7, .7, .7), Matrix.Translation((k * (2.5 * c - .2), NOSE - c - .2, LOW + 3.4 * c)), "Hot")      # an angry brow and a glint
    for x, y, long in ((.9, .7, 1.9), (2.4, 1.0, 1.4), (3.6, 3.2, 1.9)): box("Head", (1.1, 1.1, long), Matrix.Translation((k * x, NOSE - y, LOW + 3 * c + .2 - long / 2)), "Tooth")
    for x, y, long in ((1.7, .7, 1.8), (3.6, 2.6, 1.8)): box("Jaw", (1.1, 1.1, long), Matrix.Translation((k * x, NOSE - y, LOW + c - .2 + long / 2)), "Tooth")

# collar: four rings. Each ring is three thin squares, turned so their corners make twelve thorns
for n, (y, color, far) in enumerate(((6.2, "Plum", 6.2), (4.9, "Bone", 7.1), (3.6, "Plum", 7.1), (2.3, "Bone", 8.0))):
    for t in range(3): box("Head", (far * 2 ** .5, 1.2 - .12 * t, far * 2 ** .5), Matrix.Translation((0, y, 0)) @ Matrix.Rotation(math.radians(30 * t + 15 * (n % 2)), 4, "Y"), color)

for part, rows, front, top, pivot in (("DorsalFin", ["..vv", ".vv.", "uvv.", "uvv."], 7, 8, 4), ("BackFin", [".v", "uv"], 10.5, 6, 4), ("AnalFin", ["uv", ".v"], 10.5, 1, 1), ("Tail", ["..vv", ".vv.", "uv..", ".vv.", "..v."], 13.5, 5, 2.5)):
    y = NOSE - front * c; m.part(part, (0, y - (0 if part == "Tail" else c), LOW + pivot * c)); m.grid(part, drawn(rows, NAMES), s, at_middle(c, y, LOW + top * c))
both_sides(m, "Fin", (2.6, 0, -1.6), drawn_flat(["uvv.", "uvvv", "..vv"], NAMES), (1.9, 1.7, 1.1), frame((2.2, .2, -1.6), (.7, -.55, -.5), (0, .5, 1)) @ Matrix.Translation((0, -.85, -.55)))
