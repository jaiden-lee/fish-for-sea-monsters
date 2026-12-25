"""Bone Choir, a ghostly whale skeleton with a glowing mint core. Sheet 08-Unknown-5000m/64-66.png, row 2."""
def KIND(r):
    """A fish with a slow, heavy beat and a bigger glide up and down."""
    return {**r["KINDS"]["Fish"], "seconds": 1.9, "bob": .3, "turn": (5, 10, 32), "roll": 2.5}


m = StudModel("BoneChoir", [("Bone", "E8D9C5", True), ("BoneLight", "F5E9D9", True), ("BoneDeep", "CDB89F", True), ("Mint", "52FBB6", True), ("MintDeep", "2BDDA6", True), ("Teal", "139C8A", True),
    ("Tooth", "FFF6E8", False), ("Hollow", "0B4A48", False), ("Eye", "4DFFC0", False)], OUT)
c = 2.1; NOSE = 20.2; NAMES = {"b": "Bone", "l": "BoneLight", "d": "BoneDeep", "m": "Mint", "n": "MintDeep", "t": "Teal", "h": "Hollow"}
m.part("Head", (0, 5.2, .3)); m.part("Jaw", (0, 7.6, -3.7)); m.part("Torso", (0, 0, .3)); m.part("Tail", (0, -14.4, .3))

# the skull, the ribs around the glowing core and the end of the spine, all in one. Layers from the hooks on the spine down
body = slices([("00300", "l"), ("00300", "l"), ("00330", "bbbbb"), ("03330", "bbbbb"), ("05550", "bbbdb"), ("05550", "bbbdb"), ("03530", "bbbdb"), ("00333", "ttttt"),
    ("15555", "lbbbb"), ("05550", "nmmnn"), ("15555", "lbbbb"), ("05550", "nmmnn"), ("13555", "lbbbb"), ("03330", "nmmnn"), ("01333", "lbbbd"), ("00100", "l"), ("00100", "d")], NAMES, -2)
for (i, j, k) in list(body):
    row = -1 - j
    if row in (8, 10, 12, 14) and k == -2 and abs(i) < (body.get((2, j, k)) and 2 or 1): del body[i, j, k]            # the ribs end in free tips
    elif row in (9, 11, 13) and i == 0 and k == 1: body[i, j, k] = "BoneDeep"                                            # the spine shows between the ribs
for i in (-2, 2): body[i, -5, 0] = body[i, -6, 0] = "Hollow"
m.grid("Torso", body, (c, c, c), at_middle(c, NOSE))
def lone(part, place, size, color, turn=None, both=True):
    """One block with its middle at `place`, on both sides."""
    f = Matrix.Translation(place) @ (turn or Matrix.Identity(4)) @ Matrix.Translation([-v / 2 for v in size])
    for g in (f, MIRROR @ f) if both else (f,): m.grid(part, {(0, 0, 0): color}, size, g)
turn = lambda degrees, axis: Matrix.Rotation(math.radians(degrees), 4, axis)
lone("Head", (2.5 * c - .5, NOSE - 5 * c + .7, .5 * c), (1.5, 3.2, 1.2), "Eye", turn(-18, "X"))

# the jaw hangs open, with big fangs above and below
drop = Matrix.Translation((0, 7.6, -3.7)) @ turn(-16, "X")
jaw = slices([("03", "b"), ("03", "b"), ("05", "b"), ("05", "b"), ("55", "d"), ("03", "d")], NAMES)
for b in [b for b in jaw if abs(b[0]) < 2 and b[2]]: del jaw[b]      # only the hinges reach up to the skull
for j in (-3, -4, -5, -6): jaw[0, j, 0] = "Teal"
m.grid("Jaw", jaw, (c, c, c), drop @ at_middle(c, 11.4, -c + .1))
for x, y in ((2.2, .9), (2.6, 3.4), (2.6, 6.2)): lone("Head", (x, NOSE - y, -.8 - (y > 5) * 2.1), (1.1, 1.1, 2.4), "Tooth")
for x, y in ((2.2, 10.6), (2.6, 8.0), (4.2, 5.4)): lone("Jaw", drop @ Vector((x, y, 1.0)), (1.1, 1.1, 2.4), "Tooth", turn(-16, "X"))

# the tail and the side fins: bone blades with glowing mint between them
m.grid("Tail", drawn(["..bm", ".bmm", "bb..", ".bmm", "..bm"], NAMES), (c, c, c), at_middle(c, -14.4, 2.5 * c + c / 2))
w = 2.3; both_sides(m, "Fin", (3.4, 4.3, -2.8), drawn_flat([".bbb.", "bmmmb", ".dd.."], NAMES), (w, w, w * .7), frame((3.2, 4.3, -2.8), (.62, -.6, -.52), (.1, .46, .88)) @ Matrix.Translation((0, -w / 2, -w * .35)))
