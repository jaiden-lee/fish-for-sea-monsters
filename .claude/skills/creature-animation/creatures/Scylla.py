"""Scylla, a teal beast with six red-crested serpent heads over a ring of tentacles. Sheet 08-Unknown-5000m/67-69.png, row 1."""
# The six necks, from the body to the back of the head: (x, y, z) in studs, then how far the head turns out in degrees.
# In pairs they make a fan from the front. The right ones reach further forward, so all six heads show from the side too.
NECKS = {"A": ([(-1.6, -1, 9), (-2.8, -5, 13), (-3.8, -8, 18), (-4.1, -7.6, 22.4), (-4.2, -4.6, 24)], 4),
         "B": ([(1.6, 1, 9), (2.8, 2, 13.5), (3.9, 1, 18), (4.4, 1.8, 21.8), (4.6, 4.6, 22.8)], -4),
         "C": ([(-3, 1.5, 8), (-6.2, 0, 12.4), (-9, -1.4, 16.4), (-10.2, -.4, 18.8), (-10.4, 2.6, 18.9)], 10),
         "D": ([(3, 2.5, 8.5), (6.2, 5, 12.8), (9, 6.6, 16.8), (10.2, 8.4, 19), (10.6, 11.4, 19)], -10),
         "E": ([(-3.4, 3, 7), (-7.8, 2.4, 10.6), (-12, 1.8, 13.2), (-14.8, 3.6, 13.8), (-15.4, 6.6, 13.3)], 16),
         "F": ([(3.4, 3.5, 7), (7.8, 6.4, 10.4), (12, 10, 13), (14.6, 13.4, 13.6), (15.2, 16.4, 13)], -16)}


def KIND(r):
    """The body floats almost still. Every neck sways in its own slow wave, its head follows a little late and stays stiff, and its jaw opens and closes.
    The tentacles move like the Kraken ones, but lift less, so they stay clear of the low heads."""
    X, Y, Z, limb, hinge = r["X"], r["Y"], r["Z"], r["limb"], r["hinge"]; fins = []
    for n, (name, (path, _)) in enumerate(NECKS.items()):
        way = Vector(path[-1]) - Vector(path[0]); late = .75 * "ECABDF".index(name)      # the wave runs across the fan, so neighbors never bump
        neck = limb("Neck" + name, "Body", way.normalized(), [(X, 3, 2, 0), (Y, 2.5, 1.5, 1.2), (Z, 2.5, 1.5, .5)], bones=3, lag=.8, delay=late)
        fins += [neck, dict(part="Skull" + name, shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Skull" + name, parent=f"Neck{name}3", moves=[(X, -6, late + 1.9), (Z, 6, late + 2.6)])]),
                 hinge("Jaw" + name, "Skull" + name, Y, [(X, 13, late + 2, r["feather"])])]
    arms = [limb(f"Tentacle{i + 1}", "Body", d, [(Z.cross(d), 6, 3, 0), (Z, 5, 3, 1.5)], bones=4, lag=.75, delay=i * .8) for i, d in enumerate(r["around"](8))]
    return dict(spine=["Head", "Body"], wave=0, turn=(1.5, 1.5, 1.5), lobes=None, seconds=3.0, bob=.25, roll=1.5, fins=fins + arms)


m = StudModel("Scylla", [("Teal", "17908D", True), ("TealDeep", "0F686C", True), ("TealLight", "2FB3AC", True), ("Cream", "F0DDB4", True), ("Red", "E04348", True),
    ("Rune", "58F2DA", False), ("Eye", "FFDC14", False), ("Mouth", "7C1522", False)], OUT)
NAMES = {"t": "Teal", "d": "TealDeep", "l": "TealLight", "c": "Cream", "r": "Red"}

# ---- body: a mound with a long point behind, a glowing diamond on the chest and red crests in front and behind
c = 2.8; body = slices([("3333", "rttt"), ("3353", "tttd"), ("3353", "tttd"), ("3353", "tttd"), ("1333", "rttd"), ("0133", "rrtd"), ("0011", "rrtt"), ("0001", "rrtt")], NAMES)
for b in ((0, -1, 2), (0, -1, 1), (1, -1, 1), (-1, -1, 1), (0, -1, 0)): body[b] = "Rune"
m.part("Head", (0, 0, 5)); m.grid("Head", body, (c, c, c), at_middle(c, 8.6))

# ---- six necks with a cream front, and six heads. A head is drawn with the end of the neck at 0, 0, 0 and looks along +Y
def box(part, f, x, y, z, color):
    """One block from low to high corner."""
    m.grid(part, {(0, 0, 0): color}, (x[1] - x[0], y[1] - y[0], z[1] - z[0]), f @ Matrix.Translation((x[0], y[0], z[0])))
for name, (path, turn) in NECKS.items():
    a, b = Vector(path[0]), Vector(path[-1]); d = b - a; part = "Neck" + name; w = 2.8; n = 3
    m.part(part, a); m.grid(part, {(i, j, 0): "Cream" if j else "TealDeep" for i in range(n) for j in (0, 1)}, (d.length / n, w / 2, w), frame(a, d, (0, 1, -.35)) @ Matrix.Translation((0, -w / 2, -w / 2)))
    f = Matrix.Translation(b) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Scale(1.25, 4); k = "Skull" + name; m.part(k, b)
    box(k, f, (-2, 2), (-2, 1.8), (-1.6, 2.2), "Teal"); box(k, f, (-1.4, 1.4), (1.4, 5.6), (-.4, 1.8), "TealLight"); box(k, f, (-1.9, 1.9), (1.5, 2.9), (.5, 1.6), "Eye")
    q = f @ Matrix.Translation((0, -.9, 1.4)) @ Matrix.Rotation(math.radians(35), 4, "X"); box(k, q, (-2.1, 2.1), (-.7, .7), (0, 3.6), "Red")
    m.part("Jaw" + name, f @ Vector((0, .8, -.6))); q = f @ Matrix.Translation((0, .8, -.6)) @ Matrix.Rotation(math.radians(-24), 4, "X")
    m.grid("Jaw" + name, {(0, 0, 0): "Cream", (0, 0, 1): "Mouth"}, (2.4, 4.4, .8), q @ Matrix.Translation((-1.2, 0, -1.4)))

# ---- six tentacles that curl up at the end. Each is drawn flat, then tilted so its curl shows from the side and from the top
e = 3.6; arm = drawn_flat(["...c", "dttt"], NAMES)
for n, other, a, r, lean, k, mid in ((1, 4, 40, 3.8, .6, 1, .5), (2, 3, -6, 4.2, .5, -1, -1), (7, 6, -50, 3.8, .7, -1, -4)):
    a = math.radians(a); d = Vector((math.cos(a), math.sin(a), 0)); at = Vector((d.x * r, d.y * r + mid, 1.2)); way = Vector((-d.y, d.x, 0)) * k; f = frame(at, d, Vector((0, 0, 1)) + way * lean) @ Matrix.Translation((-1, e * .5, -e / 2))
    for part, g, x in ((n, f, 1), (other, MIRROR @ f, -1)): m.part(f"Tentacle{part}", (at.x * x, at.y, at.z)); m.grid(f"Tentacle{part}", arm, (e, e, e), g)

# ---- the whole model a little smaller, to stay within 45 studs
SMALL = 0.92
for name, (pivot, grids) in m.parts.items():
    m.parts[name] = (pivot * SMALL, [(cells, scale * SMALL, Matrix.Translation(f.translation * SMALL) @ f.to_3x3().to_4x4()) for cells, scale, f in grids])
