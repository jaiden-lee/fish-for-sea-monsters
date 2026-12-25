"""Sundae, a baby turtle with a honeycomb shell in sunset colors. Sheet 01-Coral-Reef-0m/07-09.png, row 3."""
KIND = "Turtle"
m = StudModel("Sundae", [("Mint", "91F3CA", True), ("MintDeep", "5FD6AE", True), ("Cream", "FEEDC5", True), ("Sand", "E8C98A", True), ("Orange", "FEA04C", True), ("Coral", "FE7F72", True), ("Red", "FC5F4C", True), ("Pink", "FA4C70", True),
    ("Yellow", "FEDA1C", True), ("Amber", "FCB904", True), ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Tongue", "FF6F7E", False)], OUT)
NAMES = {"c": "Cream", "s": "Sand", "m": "Mint", "d": "MintDeep", "y": "Yellow", "a": "Amber"}; MID = -.5      # the middle of the shell
m.part("Head", (0, 1.95, .35)); m.part("Torso", (0, MID, 0))

# the cream rim with the sandy belly under it
c = .84; m.grid("Torso", slices([(w, "c") for w in "355553"], NAMES), (c, c, .5), at_middle(c, MID + 2.4, .1))

# shell: a cream core in two steps, with colored plates on top and leaning on the sides and back. Cream lines show between them
def slab(name, size, at, turn=0, axis="Y"):
    m.grid("Torso", {(0, 0, 0): name}, size, Matrix.Translation((at[0], MID + at[1], at[2])) @ Matrix.Rotation(math.radians(turn), 4, axis) @ Matrix.Translation([-q / 2 for q in size]))
slab("Sand", (2.5, 4.2, .6), (0, -.1, -.15)); slab("Cream", (3.3, 4.5, .7), (0, 0, .85)); slab("Cream", (2.1, 3.4, 1.2), (0, 0, 1.55))
for y, top, side in ((1.24, "Red", "Red"), (0, "Orange", "Coral"), (-1.24, "Pink", "Pink")):
    slab(top, (1.3, 1.0, .4), (0, y * .95, 2.2))
    for q in (1, -1): slab(side, (1.15, 1.04, .4), (q * 1.33, y, 1.6), q * 58)
slab("Coral", (1.3, 1.15, .4), (0, -1.93, 1.6), 58, "X")

# head and face in one grid
c = .56; NOSE, LOW = 3.65, -.2
head = slices([("0330", "m"), ("3553", "m"), ("3553", "m"), ("3553", "m")], NAMES)
def paint(name, *blocks):
    for i, j, k in blocks: head[i, -j, k] = head[-i, -j, k] = name
paint("Ink", (2, 2, 2), (2, 2, 1)); paint("MintDeep", (1, 3, 3), (0, 4, 3), (2, 4, 2))
m.grid("Head", head, (c, c, c), at_middle(c, NOSE, LOW))
e = .28; f = Matrix.Translation((2.5 * c + .05 - e, NOSE - c + .05 - e, LOW + 2.75 * c - e))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), g)
a, y, z = .21, NOSE - .02, LOW + 1.6 * c      # the mouth: a bar, two raised corners and the tongue
for name, x, w, up in (("Ink", -2, 4, -1), ("Ink", -2, 1, 0), ("Ink", 1, 1, 0), ("Tongue", -1, 2, -2)): m.grid("Head", {(0, 0, 0): name}, (w * a, .1, a), Matrix.Translation((x * a, y, z + up * a)))

# flippers, drawn flat with the front edge on top
s, w, h = .6, .7, .4
both_sides(m, "Flipper", (1.3, .9, .1), drawn_flat(["yayy.", "yyyay"], NAMES), (s, w, h), frame((1.25, .8, .15), (1.9, -1.25, -1.3), (.2, 1, 0)) @ Matrix.Translation((0, -w, -h / 2)))
both_sides(m, "BackFlipper", (.95, -2.0, .1), drawn_flat(["yy.", "yya"], NAMES), (s, w, h), frame((.95, -2.0, .15), (.75, -1, -.4), (1, .75, 0)) @ Matrix.Translation((0, -w, -h / 2)))
m.part("Tail", (0, -2.8, .3)); m.grid("Tail", {(0, 0, 0): "Mint"}, (.5, .6, .4), Matrix.Translation((-.25, -3.3, .15)))
