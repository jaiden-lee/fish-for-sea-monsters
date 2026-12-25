"""Cataclysm, a purple armored megalodon with six yellow eyes, golden teeth and pink lightning. Sheet 08-Unknown-5000m/64-66.png, row 3."""
KIND = "Fish"
m = StudModel("Cataclysm", [("Purple", "6E2FA0", True), ("PurpleLight", "8A41C4", True), ("PurpleDeep", "552480", True), ("Lilac", "B98FCB", True), ("LilacDeep", "9A6FB0", True), ("Pink", "FA2CC4", True), ("Gold", "FFB820", True),
    ("Tooth", "FFBE2C", False), ("Maw", "250A1C", False), ("Socket", "1D0830", False), ("Yellow", "FFD400", False)], OUT)
c = 2.4; NOSE, LOW = 19.7, .2; NAMES = {"u": "Purple", "l": "PurpleLight", "d": "PurpleDeep", "i": "Lilac", "j": "LilacDeep", "k": "Pink", "m": "Maw", "s": "Socket"}
m.part("Head", (0, 6, .5)); m.part("Jaw", (0, 8.5, -2.8)); m.part("Torso", (0, 0, .5)); m.part("Tail", (0, -12.7, .5)); m.part("DorsalFin", (0, 0, 4.9))

# the body from the snout to the root of the tail. Layers from the back down to the belly
body = slices([("0300", "luii"), ("0330", "luii"), ("3550", "luii"), ("3550", "luii"), ("5550", "luii"), ("5553", "luim"), ("5775", "dddi"),
    ("5775", "llij"), ("5555", "uuij"), ("3555", "ddij"), ("3333", "luij"), ("1330", "ddij"), ("0110", "lluj")], NAMES, -2)
for i in (-2, 2): body[i, -4, 0] = body[i, -5, 0] = body[i, -5, 1] = "Socket"
for i in (-3, 3): body[i, -8, 0] = "Pink"; body[i, -7, -1] = "Lilac"; body[i, -8, -1] = "Socket"      # lightning on the shoulder, over the gills
m.grid("Torso", body, (c, c, c), at_middle(c, NOSE, LOW))
def lone(part, place, size, color, turn=None, both=True):
    """One block with its middle at `place`, on both sides."""
    f = Matrix.Translation(place) @ (turn or Matrix.Identity(4)) @ Matrix.Translation([-v / 2 for v in size])
    for g in (f, MIRROR @ f) if both else (f,): m.grid(part, {(0, 0, 0): color}, size, g)
turn = lambda degrees, axis: Matrix.Rotation(math.radians(degrees), 4, axis)
for row, k in ((3, 0), (4, 0), (4, 1)): lone("Head", (2.5 * c - .3, NOSE - (row + .5) * c, LOW + (k + .5) * c), (.9, 1.9, 1.1), "Yellow", turn(-22, "X"))

# the open jaw, with golden fangs above and below
drop = Matrix.Translation((0, 8.5, -2.8)) @ turn(-17, "X")
jaw = slices([("03", "i"), ("05", "i"), ("05", "i"), ("05", "j"), ("55", "j")], NAMES)
for b in list(jaw):
    if abs(b[0]) < 2 and b[2]: del jaw[b]
    elif abs(b[0]) < 2 and b[1] < -1: jaw[b] = "Maw"
m.grid("Jaw", jaw, (c, c, c), drop @ at_middle(c, 9.6, -c - .8))
for x, y in ((1.2, .9), (2.9, 3.4), (3.6, 6.0)): lone("Head", (x, NOSE - y, LOW - (y > 1) * c - .9), (1.3, 1.3, 2.6), "Tooth")
for x, y in ((1.3, 8.7), (3.3, 6.3), (5.2, 4.0)): lone("Jaw", drop @ Vector((x, y, .6)), (1.3, 1.3, 2.6), "Tooth", turn(-17, "X"))

# fins with pink lightning
m.grid("DorsalFin", drawn(["..uk", ".uku", "uk.."], NAMES), (c, c, c), at_middle(c, 2.9, LOW + 5 * c))
m.grid("Tail", drawn(["..uk", ".uku", "uku.", "uk..", ".ku.", "..ku"], NAMES), (c, c, c), at_middle(c, -11.5, LOW + 3 * c))
w = 2.9; both_sides(m, "Fin", (4.6, 3.7, -3.6), drawn_flat(["ukku.", "uukku"], NAMES), (w, w, w * .6), frame((4.4, 3.7, -3.6), (.62, -.6, -.5), (.1, .46, .88)) @ Matrix.Translation((0, -w, -w * .3)))

# golden spikes on the brow, the tail and the flanks
back = turn(-35, "X")
lone("Head", (2 * c, 7.4, LOW + 2.2 * c), (1.6, 3, 1.6), "Gold", back)
for y, k in ((-7.0, 2.1),): lone("Torso", (0, y, LOW + k * c), (1.9, 3.8, 1.9), "Gold", back, both=False)
lone("Torso", (2.4 * c, -4.8, LOW + .5 * c), (1.6, 3, 1.6), "Gold", turn(40, "Z"))
