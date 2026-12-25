"""Endless, a dark leviathan with a white skull mask, a spiked gold ring, three pairs of wing fins and a comet tail. Sheet 08-Unknown-5000m/70-72.png, row 3."""


def KIND(r):
    """A Serpent that flies. The body bends in a long S, the three pairs of wings beat one after another from front to back with their tips
    trailing, and five streams of the comet tail follow late. The ring is one stiff piece that rides on the neck."""
    X, Y, Z, limb, hinge, pair = r["X"], r["Y"], r["Z"], r["limb"], r["hinge"], r["pair"]; fins = []
    for i, (parent, big) in enumerate((("Spine1", 1), ("Spine3", .95), ("Spine4", .9))):
        fins += pair(limb, f"Wing{i + 1}", parent, X, [(Y, -15 * big, -8 * big, 0), (X, 5, 2, 1.4), (Z, 4, 2, .8)], bones=3, lag=.75, delay=i * 1.15)
    stream = lambda n, late, side=0: limb(n, "Tail", -Y, [(Z, 6, 6, late), (X, 4, 5, late + 1.2)], bones=4, lag=.85)
    return dict(spine=["Head", "Body"] + [f"Spine{i}" for i in range(1, 6)] + ["Tail", "TailTip"], wave=1.2, turn=(4, 14, 28), lobes=None, seconds=2.8, bob=.25, roll=4,
        fins=[dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Head", moves=[(X, 3, .8), (Z, 2, 2)])]),
              hinge("Jaw", "Face", Y, [(X, 5, 1, r["feather"])]), hinge("Ring", "Spine1", Z, [(Y, 2, 1)]), *fins,
              stream("Stream", .4), stream("StreamTop", .8), stream("StreamLow", 1.2), stream("RightStream", .7), stream("LeftStream", 1.1)])


m = StudModel("Endless", [("Dark", "2F2148", True), ("DarkLight", "453265", True), ("Violet", "5527AC", True), ("Bright", "7D3AD8", True), ("Orchid", "A94BEC", True), ("Pink", "CF6EFB", True), ("PinkLight", "EBA8FF", True),
    ("Cream", "FFE3CC", True), ("Gold", "F6BC36", False), ("GoldDeep", "CF8D22", False), ("GoldLight", "FFE07A", False), ("Bone", "F6F0F2", True), ("BoneDeep", "D6C8D1", True), ("Black", "0D0912", False), ("Glint", "D9B8FF", False)], OUT)
NAMES = {"d": "Dark", "e": "DarkLight", "v": "Violet", "b": "Bright", "o": "Orchid", "p": "Pink", "l": "PinkLight", "c": "Cream", "w": "Bone", "s": "BoneDeep", "k": "Black"}
def lone(part, place, size, color, turn=None, both=True):
    """One block with its middle at `place`, on both sides."""
    f = Matrix.Translation(place) @ (turn or Matrix.Identity(4)) @ Matrix.Translation([-v / 2 for v in size])
    for g in (f, MIRROR @ f) if both else (f,): m.grid(part, {(0, 0, 0): color}, size, g)
turn = lambda degrees, axis: Matrix.Rotation(math.radians(degrees), 4, axis)

# ---- body: long and dark over a violet belly, with a gold line and stars down the back
c = 2.6; FRONT, LOW = 15.6, 6.7
m.part("Torso", (0, 0, 9.3)); m.part("Tail", (0, -10.9, 8.8))
m.grid("Torso", {(i, -1 - j, k): ("Dark" if j % 3 else "DarkLight") if k else ("Pink" if j in (1, 3) else "Bright" if j % 2 else "Violet") for i in (-1, 0) for j in range(9) for k in (0, 1)}, (c, 3.2, c), Matrix.Translation((0, FRONT, LOW)))
top = LOW + 2 * c; m.grid("Torso", {(0, -j, 0): "Gold" for j in range(5)}, (.6, 3.6, .5), Matrix.Translation((-.3, 3.6, top - .15)))
for y in (.6, -6.6): lone("Torso", (0, y, top), (2.1, 2.1, .9), "GoldLight", turn(45, "Z"), False)
m.grid("Tail", {(0, 0, 0): "Violet", (0, -1, 0): "Bright"}, (3, 3, 3), Matrix.Translation((-1.5, -15, 7.3)))

# ---- the skull mask: a white beak, slanted black eyes, and spikes that sweep back
h = 2.2; NOSE = 22.6; HLOW = 6.0
m.part("Head", (0, 14.9, 9.4)); m.part("Jaw", (0, 15.7, 8))
skull = slices([("001", "wws"), ("013", "wws"), ("333", "www"), ("333", "wws")], NAMES)
for i in (-1, 1): skull[i, -3, 1] = "Black"
m.grid("Head", skull, (h, h, h), at_middle(h, NOSE, HLOW))
lone("Head", (1.2 * h, NOSE - 2 * h, HLOW + 1.35 * h), (.8, .5, .8), "Glint")
lone("Head", (1.0 * h, NOSE - 2.45 * h, HLOW + 2.1 * h), (3.4, 3.4, 1.3), "Bone", turn(-24, "Y") @ turn(-10, "X"))
def spike(part, at, along, wide, long, color):
    f = frame(at, along, (0, 0, 1)) @ Matrix.Translation((-.6, -wide / 2, -wide / 2))
    for g in (f, MIRROR @ f) if at[0] else (f,): m.grid(part, {(0, 0, 0): color}, (long, wide, wide), g)
spike("Head", (0, 15.4, 13.2), (0, -1, .75), 1.7, 5.2, "Bone"); spike("Head", (2.4, 15.2, 12.2), (.6, -1, .55), 1.6, 5, "Bone"); spike("Head", (3.6, 15, 10), (.75, -1, .05), 1.6, 4.6, "Bone")
spike("Torso", (0, 12.6, 11.5), (0, -1, .8), 2.1, 4.4, "Violet")
m.grid("Jaw", {(0, 0, 0): "Violet", (0, 1, 0): "Violet"}, (3.4, 2.4, 1.6), Matrix.Translation((-1.7, 14.4, 4.7)))

# ---- the ring: a gold hoop with four long spikes. The two side spikes run right into the body
mid = Vector((0, 9.85, 9.4)); R = 6.6; tilt = Matrix.Translation(mid) @ turn(16, "X"); m.part("Ring", mid); long = 2 * R * math.tan(math.pi / 8) + .55
for i in range(8): m.grid("Ring", {(0, 0, 0): "Gold" if i % 2 else "GoldLight"}, (1.3 + i % 2 * .1, 1.4 + i % 2 * .1, long), tilt @ turn(45 * i, "Y") @ Matrix.Translation((R - .65, -.7, -long / 2)))
for a, inner in ((0, 4.6), (90, .9), (180, 4.6), (270, .9)): m.grid("Ring", {(0, 0, 0): "Gold"}, (3.9 + inner, 1.1, 1.1), tilt @ turn(a, "Y") @ Matrix.Translation((R - inner, -.55, -.55)))

# ---- wings: a dark arm in front and glowing skin behind it
def wing(name, at, along, up, e):
    f = frame(at, along, up) @ Matrix.Translation((-.8, -e / 2, -.55)); both_sides(m, name, at, drawn_flat([".oplv", "ddvv."], NAMES), (e, e, 1.1), f)
wing("Wing1", (1.8, 6.8, 10.4), (1, -.45, .7), (-.45, -1, -.3), 3.3)
wing("Wing2", (1.8, .3, 9.5), (1, -.45, .16), (-.45, -1, -.3), 3.2)
wing("Wing3", (1.8, -5.9, 8.4), (1, -.45, -.55), (-.45, -1, .3), 3.0)

# ---- comet tail: streams that fade from violet to pink and cream
def stream(name, at, along, up, rows, e, thick=.6):
    f = frame(at, along, up) @ Matrix.Translation((-.6, -e / 2, -e * thick / 2)); cells = {(i, len(rows) - 1 - r, 0): NAMES[ch] for r, row in enumerate(rows) for i, ch in enumerate(row) if ch != "."}
    if at[0]: both_sides(m, name, at, cells, (e, e, e * thick), f)
    else: m.part(name, at); m.grid(name, cells, (e, e, e * thick), f)
stream("Stream", (0, -13.4, 8.8), (0, -1, 0), (0, 0, 1), ["bopc"], 2.9)
stream("StreamTop", (0, -12.4, 10), (0, -1, .3), (0, 0, 1), ["..l", "bop"], 2.6)
stream("StreamLow", (0, -12.4, 7.6), (0, -1, -.3), (0, 0, -1), ["..l", "bop"], 2.6)
stream("Stream", (.9, -12.6, 8.8), (.5, -1, .05), (.9, .3, .45), ["..lc", "vop."], 2.5)

G = .94
for name, (at, grids) in m.parts.items(): m.parts[name] = (at * G, [(cells, scale, Matrix.Diagonal((G, G, G, 1)) @ f) for cells, scale, f in grids])
