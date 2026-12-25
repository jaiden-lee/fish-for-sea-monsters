"""Monolith, a stone slab sunfish with a carved gold sun and gold bands on its fins. Sheet 07-The-Void-3000m/55-57.png, row 3."""
KIND = "Puffer"
m = StudModel("Monolith", [("Stone", "4B4752", True), ("StoneDeep", "3C3943", True), ("Slate", "68636F", True), ("Tooth", "B5AFBC", False), ("Maw", "121015", False),
    ("Gold", "FFC23A", True), ("GoldLight", "FFDC73", True), ("Socket", "17141B", False), ("Eye", "FFB81F", False)], OUT)
c = 2.75; s = (c, c, c); NOSE, LOW = 16, -2 * 2.75      # the front of the snout and the bottom of the slab. The sun's middle is at z = 0
NAMES = {"s": "Stone", "d": "StoneDeep", "l": "Slate", "g": "Gold", "e": "Eye"}
AT = at_middle(c, NOSE, LOW)
m.part("Head", (0, 6.5, 0)); m.part("Jaw", (0, NOSE - 2 * c, LOW + c)); m.part("Torso", (0, 4, 0))

# the slab. The mouth is open: rows 0 and 1 only have an upper lip, and the jaw is a part of its own
body = slices([("0100", "llll"), ("3300", "lell"), *[("3333", "lsss")] * 7, ("0330", "dddd")], NAMES)
body[0, -2, 2] = "Slate"; body[0, -3, 1] = "Maw"
for j in (-2, -3): body[0, j, 3] = "Gold"
m.grid("Torso", body, s, AT); m.grid("Jaw", slices([("3", "l"), ("3", "l")], NAMES), s, AT)


def box(part, size, f, color): m.grid(part, {(0, 0, 0): color}, size, f @ Matrix.Translation([-q / 2 for q in size]))
# the sun: two squares make a star with eight points, then a dark ring and a bright middle
for g in (Matrix.Translation((1.5 * c, NOSE - 5.6 * c, 0)), Matrix.Translation((-1.5 * c, NOSE - 5.6 * c, 0))):
    box("Torso", (.8, 6.8, 6.8), g @ Matrix.Rotation(math.radians(45), 4, "X"), "Gold"); box("Torso", (1.0, 6.8, 6.8), g, "Gold"); box("Torso", (1.3, 4.7, 4.7), g, "Socket"); box("Torso", (1.9, 3.2, 3.2), g, "GoldLight")
for k in (1, -1):                         # an angry brow over each eye, and the teeth
    box("Head", (3.3, 4.2, 1.1), Matrix.Translation((k * 3.0, NOSE - 1.35 * c, LOW + 3 * c)) @ Matrix.Rotation(k * -.22, 4, "Y") @ Matrix.Rotation(-.2, 4, "X"), "Socket")
    box("Head", (1.4, 1.4, 2.0), Matrix.Translation((k * 2.6, NOSE - 1.4 * c, LOW + 2 * c - .8)), "Tooth")
    for x, y in ((.95, .9), (3.2, 1.2)): box("Jaw", (1.2, 1.3, 2.0), Matrix.Translation((k * x, NOSE - y, LOW + c + .8)), "Tooth")

# solid stone fins with one gold band each
for part, rows, front, top, pivot in (("DorsalFin", [".gs", "sgs"], 4.5, 6, 4), ("BellyFin", ["sgs", ".gs"], 4.5, 0, 0), ("Tail", [".s", "ss", "gg", "ss", ".s"], 9.9, 4.5, 2)):
    y = NOSE - front * c; m.part(part, (0, y - (0 if part == "Tail" else c), LOW + pivot * c)); m.grid(part, drawn(rows, NAMES), s, at_middle(c, y, LOW + top * c))
both_sides(m, "Fin", (3.9, 7.6, -3.4), drawn_flat(["sss", "ggg"], NAMES), (2.3, 2.3, 1.5), frame((3.7, 7.6, -3.4), (.8, -.58, -.12), (0, .1, 1)) @ Matrix.Translation((0, -1.6, -.75)))
