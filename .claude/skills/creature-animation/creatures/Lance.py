"""Lance, a black and silver viperfish with huge curved fangs and a row of blue lights. Sheet 05-The-Abyss-800m/37-39.png, row 2."""
KIND = "Fish"
m = StudModel("Lance", [("Dark", "2B2A44", True), ("Silver", "C5B6DC", True), ("SilverLight", "D9CEEB", True), ("Fin", "3A3966", True), ("Blue", "1551FC", True),
    ("Mouth", "0E0D1A", False), ("Fang", "3FE9F7", False), ("Glow", "14F2FC", False), ("Ink", "080A1C", False), ("Ice", "D2FFFF", False)], OUT)
c = 1.3; FRONT, LOW = 7.8, -1.95; T = Matrix.Translation
NAMES = {"d": "Dark", "a": "Silver", "l": "SilverLight", "f": "Fin", "b": "Blue", "m": "Mouth"}
m.part("Head", (0, 3.5, 0)); m.part("Torso", (0, 0, 0)); m.part("Jaw", (0, 4.3, -1.08)); m.part("Tail", (0, -5.9, .2)); m.part("DorsalFin", (0, -1.25, 1.8))

# body: dark on top and below, with a clean silver side. The snout is silver, and the mouth is open to the dark throat
body = slices([("300", "l"), ("300", "l"), ("330", "dam"), ("333", "dam"), ("333", "dad"), ("333", "dad"), ("333", "dad"), ("131", "dad"), ("030", "a")], NAMES)
body[0, -3, 1] = "Mouth"
m.grid("Torso", body, (c, c * 1.1, c), at_middle(c, FRONT, LOW))


def lump(part, name, at, size):
    """One block with its middle at `at`, and its mirror image."""
    for g in (Matrix.Identity(4), MIRROR): m.grid(part, {(0, 0, 0): name}, size, g @ T(Vector(at) - Vector(size) / 2))


# big eyes: two crossed blocks make each ring round
lump("Head", "Ink", (1.75, 4.9, 1.2), (1.1, 2.0, 1.4)); lump("Head", "Ink", (1.73, 4.9, 1.2), (1.1, 1.4, 2.0))
lump("Head", "Glow", (2.1, 4.95, 1.2), (.6, 1.1, 1.1)); lump("Head", "Ice", (2.3, 5.2, 1.45), (.4, .4, .4))
for y in (2.0, .3, -1.4): lump("Torso", "Blue", (1.5 * c, y, 1.25), (.3, .6, .6))      # one row of lights

# two long fangs that curve out in front and back in at the tip, and a lower jaw that hangs open
e = .64; fang = drawn(["xx", "x.", "x.", "x.", "xx", ".x"], {"x": "Fang"})
for x in (-1.2, 1.2): m.grid("Head", fang, (.7, e, e), T((x - .35, 8.75, 1.1)))
w = 1.15; tilt = frame((0, 3.5, -1.75), (1, 0, 0), (0, 1, -.36))
m.grid("Jaw", {(i, j, 0): "Mouth" if i == 0 and j < 2 else "Silver" for i in (-1, 0, 1) for j in range(3)}, (w, w * 1.2, .85), tilt @ T((-w / 2, 0, -.1)))

# fins: solid and dark, with a blue back edge
for part, rows, front, top, s in (("Tail", [".fb", "ff.", ".fb"], -4.8, 2.2, 1.4), ("DorsalFin", [".fb", "ffb"], .9, 4.5, 1.3)):
    m.grid(part, drawn(rows, NAMES), (s * .9, s, s), T((-s * .45, front, top)))
s = 1.2; both_sides(m, "Fin", (1.45, 3.3, -1.2), drawn_flat(["fff.", "fbbb"], NAMES), (s, s, s * .5), frame((1.35, 3.5, -1.13), (.66, -.62, -.42), (.1, -.25, 1)) @ T((0, -s, -s * .25)))
