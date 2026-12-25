"""Chisel, a pink goblin shark with a long flat snout, jaws that stick out and glowing slashes on its fins. Sheet 05-The-Abyss-800m/40-42.png, row 1."""
KIND = "Fish"
m = StudModel("Chisel", [("Pink", "F9549F", True), ("PinkLight", "FF74B8", True), ("Fin", "C62C74", True), ("FinDeep", "A51E5E", True), ("Throat", "6E0D39", True),
    ("Cream", "FACBB8", True), ("Glow", "5CF6FF", True), ("Tooth", "FFF4E2", False), ("Dark", "122A3E", False), ("Cyan", "5CF6FF", False)], OUT)
c = 1.22; FRONT, LOW = 8.6, -2.0; T = Matrix.Translation
NAMES = {"p": "Pink", "l": "PinkLight", "f": "Fin", "e": "FinDeep", "t": "Throat", "c": "Cream", "g": "Glow"}
m.part("Head", (0, 1.4, 0)); m.part("Torso", (0, 0, 0)); m.part("Jaw", (0, 2.5, -.72)); m.part("Tail", (0, -5.0, .05)); m.part("DorsalFin", (0, -1.4, 1.33))
m.part("BellyFin", (0, .97, -1.67))

# body: a long flat snout, then three layers with a cream belly. The throat behind the open mouth is dark
body = slices([("100", "l"), ("100", "l"), ("300", "l"), ("300", "l"), ("330", "ltt"), ("333", "lpc"), ("333", "lpc"), ("333", "lpc"), ("333", "lpc"), ("131", "lpc"), ("030", "p")], NAMES)
body.update({(i, -5, 1): "Pink" for i in (-1, 1)})
for j in (-8, -10): body.update({(i, j, 2): "Cream" for i in (-1, 1) if (i, j, 2) in body})
m.grid("Torso", body, (c, c, c), at_middle(c, FRONT, LOW))


def lump(part, name, at, size, turn=0):
    """One block with its middle at `at`, and its mirror image. turn: degrees it leans, seen from the side."""
    for g in (Matrix.Identity(4), MIRROR): m.grid(part, {(0, 0, 0): name}, size, g @ T(at) @ Matrix.Rotation(math.radians(turn), 4, "X") @ T(-Vector(size) / 2))


# angry eyes that slope down to the front, gill slits and three lights along the side
x = 1.5 * c
lump("Head", "Dark", (x - .13, 3.15, .8), (.5, 1.85, 1.05), -20); lump("Head", "Cyan", (x - .06, 3.35, .72), (.5, .95, .6), -20)
for y in (1.35, .85): lump("Head", "Throat", (x - .1, y, .05), (.3, .24, 1.5))
for y in (-.6, -1.7): lump("Torso", "Cyan", (x - .1, y, -.2), (.34, .5, .5))

# the lower jaw reaches forward and down, with big square teeth above and below
w = 1.1; tilt = frame((0, 1.8, -1.2), (1, 0, 0), (0, 1, -.26))
m.grid("Jaw", {(i, j, 0): "Throat" if i == 0 and j < 3 else "Cream" for i in (-1, 0, 1) for j in range(4)}, (w, w, .85), tilt @ T((-w / 2, 0, -.6)))
for y in (5.5, 4.3): lump("Head", "Tooth", (1.2, y, -.05), (.55, .55, 1.0))
for y, z in ((6.1, -1.65), (4.9, -1.35)): lump("Jaw", "Tooth", (1.05, y, z), (.55, .55, 1.0))

# fins: a bright front edge, a dark back edge and glowing slashes
for part, rows, front, top, s in (("DorsalFin", ["..p", ".pg", "pgf"], -.1, 4.6, 1.1), ("BellyFin", ["pf"], 1.8, -1.9, 1.),
        ("Tail", ["..p", ".pf", "pf.", "pe.", ".fe"], -4.5, 2.9, 1.1)):
    m.grid(part, drawn(rows, NAMES), (s * .9, s, s), T((-s * .45, front, top)))
s = 1.15; both_sides(m, "Fin", (1.45, 0, -1.2), drawn_flat(["ppp.", "fggp"], NAMES), (s, s, s * .5), frame((1.35, .1, -1.2), (.76, -.47, -.46), (0, .4, 1)) @ T((0, -s, -s * .25)))
