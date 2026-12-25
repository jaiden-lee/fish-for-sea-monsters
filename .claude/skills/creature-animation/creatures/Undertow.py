"""Undertow, a prehistoric armored fish with bone plates and cutting jaws. Sheet 05-The-Abyss-800m/43-45.png, row 2."""
KIND = "Fish"
m = StudModel("Undertow", [("Blue", "1B52BC", True), ("BlueDeep", "1743A0", True), ("BlueLight", "2468DC", True), ("Belly", "6F78B8", True), ("Bone", "F2D9B0", True), ("BoneDeep", "D8B98E", True), ("BoneLight", "FCEACB", True),
    ("Cyan", "2FEAF6", True), ("Tooth", "FFF1D6", False), ("Maw", "1A1030", False), ("Scar", "D4506C", False), ("Glow", "2FEAF6", False), ("White", "EAFFFF", False)], OUT)
c = 1.25; FRONT, LOW = 7.8, -2.95; T = Matrix.Translation
NAMES = {"b": "Blue", "d": "BlueDeep", "l": "BlueLight", "v": "Belly", "o": "Bone", "e": "BoneDeep", "h": "BoneLight", "c": "Cyan", "m": "Maw"}
m.part("Head", (0, 2.8, 0)); m.part("Jaw", (0, 3.7, -1.1)); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, -5.9, .06))

# body, five wide and five tall. The skull is bone, with a dark throat behind the open mouth. A bone cheek plate runs back over the blue scales
body = slices([("03000", "o"), ("35000", "o"), ("35530", "oomm"+"m"), ("35555", "oobob"), ("35555", "bobov"), ("35553", "lbbbv"), ("35553", "lbbbv"), ("35553", "lbbbv"), ("03530", "lbbv"+"v"), ("03330", "lbdvv"), ("00300", "d")], NAMES)
for i in (-2, 2): body.update({b: "Cyan" for b in ((i, -7, 1), (i, -8, 2), (i, -9, 2)) if b in body}); body[i, -3, 2] = "Bone"; body[i, -6, 3] = "Bone"
m.grid("Torso", body, (c, c, c), at_middle(c, FRONT, LOW))
jaw = {(i, -1 - j, 0): "Maw" if i == 0 and 0 < j < 3 else "Bone" for j, wide in enumerate((1, 2, 2)) for i in range(-wide, wide + 1)}
m.grid("Jaw", jaw, (c, c, c), at_middle(c, FRONT - .1, LOW - .15))


def lump(part, name, at, size, turn=0):
    """One block with its middle at `at`, and its mirror image. turn: degrees it leans, seen from the side."""
    for g in (Matrix.Identity(4), MIRROR): m.grid(part, {(0, 0, 0): name}, size, g @ T(at) @ Matrix.Rotation(math.radians(turn), 4, "X") @ T(-Vector(size) / 2))


# eyes, teeth and a scar on each side of the skull
x = 2.5 * c
lump("Head", "Maw", (x - .4, 4.7, .3), (1.2, 1.8, 1.7)); lump("Head", "Glow", (x - .05, 4.85, .3), (.7, 1.15, 1.1)); lump("Head", "White", (x + .15, 5.1, .5), (.45, .45, .45))
lump("Head", "Scar", (x - .1, 5.6, 1.45), (.3, 1.3, .24), 35)
for y, z, a, tall in ((7.4, .5, .9, 1.5), (5.9, .5, 2.5, 1.3)): lump("Head", "Tooth", (a, y, z), (.75, .75, tall))
for y, z, a, tall in ((7.2, -1.5, 1.3, 1.2), (5.0, -1.4, 2.4, 1.)): lump("Jaw", "Tooth", (a, y, z), (.7, .7, tall))

# bone blades that lean back along the spine
for y, z, n, w in ((2.6, 2.7, 3, 1.3), (.3, 2.7, 3, 1.2), (-1.8, 2.5, 2, 1.1), (-3.7, 1.3, 2, 1.)):
    m.grid("Torso", {(0, 0, k): "Bone" if k == 0 else "BoneLight" for k in range(n)}, (w, w, w), T((0, y, z)) @ Matrix.Rotation(math.radians(38), 4, "X") @ T((-w / 2, -w / 2, -w * .4)))

s = 1.1; m.grid("Tail", drawn(["..b", ".dc", "dcc", ".dc", "..b"], NAMES), (s, s, s), T((-s / 2, -5.7, 2.9)))
s = 1.2; both_sides(m, "Fin", (2.6, 1.7, -1.5), drawn_flat(["bcc.", "dbbc"], NAMES), (s, s, s * .5), frame((2.4, 1.8, -1.4), (.66, -.6, -.5), (.25, -.15, 1)) @ T((0, -s, -s * .25)))
s = 1.1; both_sides(m, "RearPelvic", (1.6, -2.4, -1.2), drawn_flat(["dcb"], NAMES), (s, s * 1.1, s * .5), frame((1.4, -2.4, -1.1), (.6, -.6, -.55), (.25, -.1, 1)) @ T((0, -s / 2, -s * .25)))
