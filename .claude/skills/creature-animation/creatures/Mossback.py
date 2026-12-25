"""Mossback, a leafy sea dragon with amber lanterns and a fern-spiral tail. Sheet 09-Secret-and-Forgotten/73-75-Secret.png, row 2."""
LEAVES, FRUIT, COILS = [], [], 9      # leaves: (name, parent, axis, order). fruit: (name, parent, order)


def KIND(r):
    """A calm serpent. A wave lifts every leaf from head to tail. When it reaches the tail, the spiral rolls open like a fern and curls up again."""
    X, Y, Z, limb, hinge, path = (r[k] for k in ("X", "Y", "Z", "limb", "hinge", "path")); beat = math.tau
    look = path(4, (.1, 0), (.55, 1), (1.1, -.35), (1.7, 0))
    fins = [hinge("Face", "Head", Y, [(X, 6, 0, look), (X, 2.5, .6), (Z, 4, 0), (Y, 2, 1)])]      # first, because the antlers hang on it
    for side, m, late in (("Right", 1, 0), ("Left", -1, .5)):
        fins.append(limb(side + "Antler", "Face", (m, 0, 0), [(X, 2.5, 2.5, 1 + late), (Y, 2 * m, 2 * m, .4 + late)], bones=3, lag=.7))
        fins.append(hinge(side + "Ear", "Face", (m, 0, 0), [(Z, 7 * m, 1 + late), (X, 5, .3 + late)]))
    lift = path(4, (0, 0), (.16, -.12), (.62, 1), (.8, 1), (1.35, -.16), (1.75, 0))
    for name, parent, axis, order in LEAVES:
        fins.append(hinge(name, parent, Z, [(axis, 34, (.12 + .135 * order) * beat, lift), (axis, 4.5, .75 * order + 1), (Z, 3, .6 * order)]))
    swing = path(4, (.35, 0), (.8, 1), (1.3, -.8), (1.8, .55), (2.3, -.3), (2.75, .12), (3.1, 0))      # lanterns: late, and they need a while to settle
    for name, parent, order in FRUIT: fins.append(hinge(name, parent, -Z, [(X, 17, .13 * beat * order, swing), (X, 5, 1.6 + .9 * order), (Y, 7, .6 + 1.3 * order)]))
    unroll = path(4, (1.05, 0), (1.35, -.1), (2.3, 1), (2.6, 1), (3.6, -.06), (3.95, 0))
    for j in range(COILS):
        fins.append(hinge(f"Coil{j + 1}", f"Coil{j}" if j else "Spine2", Z, [(X, 9 + 13 * min(1, j / 3), .05 * beat * j, unroll), (X, 1.2, .5 * j), (Z, 2.2, .45 * j + 1.5)]))
    return dict(spine=["Head", "Body", "Spine1", "Spine2"], wave=.8, turn=(3, 4, 9), lobes=None, seconds=2.0, beats=4, bob=.16, roll=2.5, fins=fins)


m = StudModel("Mossback", [("Ivory", "FBEBCB", True), ("IvoryDeep", "DCC196", True), ("Gold", "E9B443", True), ("Dark", "2B6B34", True), ("Deep", "1D4F2A", True), ("Moss", "3F8436", True), ("LeafDeep", "6BAA22", True), ("Leaf", "8CCB2A", True), ("Light", "B2E03C", True),
    ("Amber", "FFB31F", True), ("Iris", "D6F21E", False), ("Ink", "14183A", False)], OUT)


def bar(a, b, wide, n, color, deep=None, side=None):
    """A row of n blocks from a to b, with its frame. color: one name, or one per block. side: the way its width goes. deep: its thickness."""
    a, b = Vector(a), Vector(b); d = b - a; deep = deep or wide; side = Vector(side) if side else d.cross(Vector((0, 0, 1)) if abs(d.normalized().z) < .8 else Vector((0, 1, 0)))
    return {(i, 0, 0): color if isinstance(color, str) else color[i] for i in range(n)}, (d.length / n, wide, deep), frame(a, d, side) @ Matrix.Translation((0, -wide / 2, -deep / 2))


# ---- body: ivory belly plates in front, moss on the back. The neck is one block wide, the body three
c = .84; COL = {"i": "Ivory", "d": "IvoryDeep", "g": "Gold", "D": "Dark", "X": "Deep"}
def wall(rows, widths, front, top):
    """Rows from top to bottom, nose to the left, each as wide as widths says."""
    return {(i, -1 - j, -1 - r): COL[ch] for r, (row, w) in enumerate(zip(rows, widths)) for j, ch in enumerate(row) if ch != "." for i in range(-(w // 2), w // 2 + 1)}
m.part("Torso", (0, 0, 2.1)); torso = {b: v for b, v in wall([".iDXDDX...", ".igiiiDDXD", "..didiiD.."], (3, 3, 1), 0, 0).items() if not (b[0] and b[1] == -10)}
m.grid("Torso", torso, (c, c, c), at_middle(c, 4.35, 3.4))
m.part("Head", (0, 3.03, 4.2)); n = 1.3; m.grid("Head", {(0, 0, 0): "IvoryDeep", (0, 0, 1): "Ivory", (0, -1, 0): "Dark", (0, -1, 1): "Deep"}, (n, .98, .93), frame((-n / 2, 2.98, 3.1), (1, 0, 0), (0, 1, .12)))

# ---- skull: a long flared snout, a green crest, angry eyes
e = .64; m.part("Face", (0, 3.03, 4.93)); COL.update(E="Iris")
skull = {**wall(["..iiDD", "iiiiiD", "d.ddii"], (1, 1, 1), 0, 0), **{(x, -1 - j, -1 - r): COL[ch] for x in (-1, 1) for r, row in enumerate(["...iiD", "...Eii", "...iii"]) for j, ch in enumerate(row) if ch != "."}}
m.grid("Face", skull, (e, e, e), at_middle(e, 6.45, 6.2))
for g in (Matrix.Identity(4), MIRROR):
    m.grid("Face", {(0, 0, 0): "Ink"}, (.1, .2, .5), g @ Matrix.Translation((1.5 * e - .02, 4.08, 6.2 - 2 * e + .04)))                 # a cat's pupil
    m.grid("Face", {(0, 0, 0): "Dark"}, (.62, .95, .22), g @ frame((.55, 4.72, 5.42), (1, 0, 0), (0, -1, .32)))        # an angry brow
b_, s_, f = bar((.7, 3.0, 5.6), (1.6, 2.1, 6.0), .5, 1, "Ivory", .3); both_sides(m, "Ear", (.7, 3.0, 5.6), b_, s_, f)

# ---- leaf antlers with lanterns
A, B = Vector((.35, 3.1, 5.95)), Vector((3.2, -1.1, 6.95)); L = (B - A).length / 5
antler = drawn_flat([".l.l.", "DDMMl", "....."], {"l": "Light", "D": "Dark", "M": "Moss"})
both_sides(m, "Antler", A, antler, (L, .5, .5), frame(A, B - A, (0, 0, 1)) @ Matrix.Translation((0, -.25, -.25)))
def lantern(name, at, parent, order):
    for side, q in (("Right", 1), ("Left", -1)):
        p = Vector((q * at[0], at[1], at[2])); m.part(side + name, p); f = Matrix.Translation(p); FRUIT.append((side + name, parent.replace("Side", side), order + (q < 0) * .5))
        m.grid(side + name, {(0, 0, 0): "Dark"}, (.3, .3, .62), f @ Matrix.Translation((-.15, -.15, -.55))); m.grid(side + name, {(0, 0, 0): "Amber"}, (.78, .78, .92), f @ Matrix.Translation((-.39, -.39, -1.3)))
lantern("Fruit1", A.lerp(B, .55), "SideAntler2", 1.); lantern("Fruit2", A.lerp(B, .9), "SideAntler3", 1.7); lantern("Fruit3", (1.0, -1.45, 1.8), "Spine1", 3.2)

# ---- leaves: a wide block and a narrow tip
def grow(name, a, b, wide, order, out, lift=None, pair=True, tone=("Leaf", "Light")):
    """a and b: foot and tip. out: the way its face looks. lift: the way the wave pushes it."""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); axis = d.cross(Vector(lift or out)).normalized(); parent = "Body" if a.y > -.6 else "Spine1" if a.y > -3.4 else "Spine2"; mid = a.lerp(b, .62); side = Vector(out).cross(d)
    blocks = [bar(a, mid, wide, 1, tone[0], .3, side), bar(mid - d * .05, b, wide * .56, 1, tone[1], .24, side)]
    for part, g, q in (("Right" + name, Matrix.Identity(4), 1), ("Left" + name, MIRROR, -1)) if pair else ((name, Matrix.Identity(4), 1),):
        m.part(part, (a.x * q, a.y, a.z)); LEAVES.append((part, parent, Vector((axis.x, axis.y * q, axis.z * q)), order + (q < 0) * .35))
        for cells, scale, f in blocks: m.grid(part, cells, scale, g @ f)
UPOUT = (.7, 0, 1)
grow("Ruff1", (.4, 2.5, 4.4), (1.7, .7, 4.7), 1., 0, (.45, .2, .9), (.2, 0, 1))
grow("Fin2", (1.1, 2.1, 1.9), (2.7, 2.0, .1), 1.05, 1.8, (.6, .75, .4), UPOUT, tone=("LeafDeep", "Leaf")); grow("Fin1", (1.1, .3, 2.2), (2.5, -1.2, .2), 1.15, 2.4, (.9, .2, .5), UPOUT)
grow("Crest1", (0, 1.0, 3.2), (0, -.9, 4.9), 1.1, 3, (1, 0, 0), (0, 1, .6), False, ("LeafDeep", "Leaf"))
grow("Plume", (.6, -1.8, 3.0), (1.9, -4.4, 5.0), 1.2, 5.4, (.85, .1, .5), (0, .4, 1)); grow("Rear", (.5, -2.9, 2.1), (1.8, -4.2, .1), 1.1, 6.6, (1, .2, .3), UPOUT, tone=("LeafDeep", "Leaf"))

# ---- the tail: a fern spiral, one block per ring, each its own part
def coil(t):
    a = -math.pi / 2 - math.tau * 1.22 * t ** .92; q = .5 + 1.35 * (1 - t) ** 1.1; return Vector((0, -4.5 + q * math.cos(a), 3.35 + q * math.sin(a)))
for j in range(COILS):
    a, b = coil(j / COILS), coil((j + 1) / COILS); d = (b - a).normalized(); w = .98 - .045 * j; m.part(f"Coil{j + 1}", a)
    m.grid(f"Coil{j + 1}", *(lambda c_, s_, f: (c_, s_, f))(*bar(a - d * .22, b + d * .12, w, 1, ("Dark", "Moss")[j % 2], w * .9, (0, -d.z, d.y))))
