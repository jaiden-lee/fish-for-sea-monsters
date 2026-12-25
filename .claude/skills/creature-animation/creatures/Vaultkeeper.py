"""Vaultkeeper, a giant crab under a bronze temple dome, with stone columns for claws. Sheet 03-Sunken-City-150m/25-27.png, row 3."""
KIND = "Crab"
m = StudModel("Vaultkeeper", [("Bronze", "B47338", True), ("Amber", "E29A32", True), ("Gold", "FBBE27", True), ("Green", "3F9687", True), ("GreenDeep", "2F7A6E", True),
    ("Cream", "FBE1B1", True), ("CreamDeep", "DFBB82", True), ("Window", "FFE81E", False), ("Cheek", "FF8A6E", True), ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Mouth", "8E2A36", False)], OUT)
c = 1.12; m.part("Head", (0, 2.6, -.6)); m.part("Torso", (0, 0, 0))

# the temple, in square layers from the bottom up: a wall of lit windows, a green dome with gold ribs, and a lantern on top
R = range(-3, 4); shell = {}
for i in R:
    for j in R:
        a, b = abs(i), abs(j)
        if a + b < 5: shell[i, j, 0] = "Window" if min(a, b) == 1 else "Bronze"; shell[i, j, 1] = "Amber"
        if a + b < 4 and max(a, b) < 3: shell[i, j, 2] = "Gold" if a * b == 0 else "Green"
        if max(a, b) < 2: shell[i, j, 3] = "Gold" if a * b == 0 else "Green"
m.grid("Torso", shell, (c, c, c), Matrix.Translation((-c / 2, -c / 2, -.1)))
m.grid("Torso", {(0, 0, 0): "GreenDeep"}, (5.1, 5.1, 1.2), Matrix.Translation((-2.55, -2.55, -1.2)))
for w, z, tall, color in ((1.5, 4.3, 1.35, "Cream"), (2.1, 5.6, .75, "Gold")): m.grid("Torso", {(0, 0, 0): color}, (w, w, tall), Matrix.Translation((-w / 2, -w / 2, z)))

# face
h = .86; FRONT = 4.7; LOW = -1.95
face = {(i, -1 - j, k): "Cream" for i in range(-2, 3) for j in range(2) for k in range(3)}
for i in (-2, 2): face[i, -1, 1] = face[i, -1, 2] = "Ink"; face[i, -1, 0] = "Cheek"
m.grid("Head", face, (h, h, h), at_middle(h, FRONT, LOW))
e = .36; f = Matrix.Translation((2.5 * h + .05 - e, FRONT + .05 - e, LOW + 2.88 * h - e))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), g)
a = .36; m.grid("Head", {(i, 0, k): "Mouth" for i, k in ((-1, 0), (0, 0), (1, 0), (0, -1))}, (a, .1, a), Matrix.Translation((-a / 2, FRONT - .02, LOW + .62)))

# legs: a cream knee, then a green point
for n, (root, knee, foot) in enumerate((((2.3, 1.5, -.7), (4.3, 2.1, -.8), (4.9, 2.3, -3.7)), ((2.6, -.6, -.7), (4.5, -1.2, -.8), (5.1, -1.4, -3.7)), ((1.6, -2.3, -.7), (2.6, -4.0, -.8), (2.95, -4.6, -3.7))), 1):
    root, knee, foot = map(Vector, (root, knee, foot)); w = 1.05; d = knee - root; q = foot - knee
    for side, M in (("Right", Matrix.Identity(4)), ("Left", MIRROR)):
        m.part(f"{side}Leg{n}", M @ root); f = frame(root, d, (0, 0, 1)); g = frame(knee + Vector((0, 0, .5)), q, d)
        m.grid(f"{side}Leg{n}", {(0, 0, 0): "Green", (1, 0, 0): "Cream"}, (d.length * .55, w, w), M @ f @ Matrix.Translation((0, -w / 2, -w / 2)))
        m.grid(f"{side}Leg{n}", {(0, 0, 0): "Cream", (1, 0, 0): "Green"}, (q.length * .55, .85, .85), M @ g @ Matrix.Translation((-.1, -.425, -.425)))

# claws: a standing column. One finger grows out of the top, the other out of the foot and snaps
F = Matrix.Translation((4.5, 4.75, -1.75)) @ Matrix.Rotation(math.radians(9), 4, "Y"); w = 1.05; root = Vector((2.3, 1.9, -.8)); g = 1.0
shaft = {(i, j, k): "Cream" if (i + j) % 2 else "CreamDeep" for i in (0, 1) for j in (0, 1) for k in range(3)}
for side, M in (("Right", Matrix.Identity(4)), ("Left", MIRROR)):
    m.part(side + "Claw", M @ root); put = lambda cells, size, at: m.grid(side + "Claw", cells, size, M @ F @ Matrix.Translation(at))
    m.grid(side + "Claw", {(0, 0, 0): "Green", (1, 0, 0): "GreenDeep", (2, 0, 0): "Bronze"}, (.95, 1.2, 1.2), M @ frame(root, (.62, .75, .12), (0, 0, 1)) @ Matrix.Translation((0, -.6, -.6)))
    put({(0, 0, 0): "Amber"}, (2.6, 2.6, .8), (-1.3, -1.3, 0)); put(shaft, (w, w, .9), (-w, -w, .7))
    put({(i, 0, 0): "Cream" if i == 0 else "CreamDeep" for i in (-1, 0, 1)}, (.98, 2.7, .95), (-.49, -1.35, 3.35)); put({(0, 0, 0): "Cream", (0, 1, 0): "Cream", (0, 1, -1): "Cream"}, (g, g, g), (-g / 2, 1.1, 3.28))
    at = M @ F @ Vector((0, 1.2, .5)); m.part(side + "Pincer", at)
    m.grid(side + "Pincer", {(0, 0, 0): "Cream", (0, 1, 0): "Cream", (0, 1, 1): "Cream"}, (g, g, g * .85), M @ F @ Matrix.Translation((-g / 2, 1.0, -.05)))
