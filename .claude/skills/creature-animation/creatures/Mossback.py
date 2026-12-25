"""Mossback, a leafy sea dragon with amber lanterns and a fern-spiral tail. Sheet 09-Secret-and-Forgotten/73-75-Secret.png, row 2."""
LEAVES, FRUIT, COILS = [], [], 12      # leaves: (name, parent, axis, order). fruit: (name, parent, order)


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
        fins.append(hinge(f"Coil{j + 1}", f"Coil{j}" if j else "Spine2", Z, [(X, 7 + 12 * min(1, j / 4), .038 * beat * j, unroll), (X, 1, .4 * j), (Z, 1.7, .36 * j + 1.5)]))
    return dict(spine=["Head", "Body", "Spine1", "Spine2"], wave=.8, turn=(3, 4, 9), lobes=None, seconds=2.0, beats=4, bob=.16, roll=2.5, fins=fins)


m = StudModel("Mossback", [("Ivory", "FBEBCB", True), ("IvoryDeep", "E3CBA0", True), ("Gold", "E9B443", True), ("Dark", "2B6B34", True), ("Deep", "1D4F2A", True), ("Moss", "3F8436", True), ("Leaf", "82C42A", True), ("Light", "B2E03C", True),
    ("Amber", "FFB31F", True), ("Honey", "F08F12", True), ("Iris", "D6F21E", False), ("Ink", "14183A", False)], OUT)
BOTH = (("Right", Matrix.Identity(4), 1), ("Left", MIRROR, -1)); T = Matrix.Translation


def bar(part, a, b, wide, n, color, deep=None, side=None, g=Matrix.Identity(4)):
    """Adds a row of n blocks from a to b. color: one name, or one per block. side: the way its width goes. deep: its thickness."""
    a, b = Vector(a), Vector(b); d = b - a; deep = deep or wide; side = Vector(side) if side else d.cross(Vector((0, 0, 1)) if abs(d.normalized().z) < .8 else Vector((0, 1, 0)))
    m.grid(part, {(i, 0, 0): color if isinstance(color, str) else color[i] for i in range(n)}, (d.length / n, wide, deep), g @ frame(a, d, side) @ T((0, -wide / 2, -deep / 2)))


def leaf(part, a, b, face, wide, tone=("Leaf", "Light"), thick=.3, g=Matrix.Identity(4), vein=False):
    """A pointed leaf from a to b: one long block and a square turned 45 degrees as its tip. vein: a light middle line that sticks out as a fine point."""
    a, b = Vector(a), Vector(b); d = b - a; along = d.length - wide / 2; f = frame(a, d, Vector(face).cross(d)); s = wide * math.sqrt(.5); t = thick + .06
    m.grid(part, {(0, 0, 0): tone[0]}, (along, wide, thick), g @ f @ T((0, -wide / 2, -thick / 2)))
    m.grid(part, {(0, 0, 0): tone[1]}, (s, s, t), g @ f @ T((along, 0, 0)) @ Matrix.Rotation(math.pi / 4, 4, "Z") @ T((-s / 2, -s / 2, -t / 2)))
    if vein: m.grid(part, {(0, 0, 0): "Light"}, (d.length + .4, wide * .26, thick + .14), g @ f @ T((0, -wide * .13, -thick / 2 - .07)))


# ---- body: a chain of overlapping plates along an S. Ivory in front and below, green on the back
SPINE = [((0, 3.0, 5.35), 1.1), ((0, 3.05, 4.4), 1.2), ((0, 3.2, 3.5), 1.45), ((0, 2.95, 2.6), 1.8), ((0, 2.2, 1.95), 2.15), ((0, 1.2, 1.7), 2.3), ((0, .1, 1.85), 2.2), ((0, -1.0, 2.1), 1.95), ((0, -2.1, 2.1), 1.65), ((0, -3.1, 1.85), 1.35), ((0, -4.0, 1.6), 1.15)]
m.part("Head", (0, 3.03, 4.2)); m.part("Torso", (0, 0, 2.1))
for n, ((a, w), (b, v)) in enumerate(zip(SPINE, SPINE[1:])):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); up = Vector((0, d.z, -d.y)).normalized(); up = up if up.y < .3 and (up.z > 0 or up.y < 0) else -up; w = (w + v) / 2; ivory = n < 8
    belly = "Ivory" if n % 2 else "IvoryDeep"
    part = "Head" if n == 0 else "Torso"
    bar(part, a - d * .16 - up * w * .2, b + d * .1 - up * w * .2, w, 1, belly if ivory else "Moss", w * .72, (1, 0, 0))
    bar(part, a - d * .1 + up * w * .26, b + d * .16 + up * w * .26, w * .72, 1, ("Dark", "Deep")[n % 2], w * .56, (1, 0, 0))
for _, g, q in BOTH:                                                       # a gold swirl on each shoulder
    f = g @ T((1.12, 1.55, 1.75)) @ Matrix.Rotation(math.pi / 4, 4, "X")
    m.grid("Torso", {(0, 0, 0): "Gold"}, (.16, .95, .95), f @ T((-.06, -.475, -.475))); m.grid("Torso", {(0, 0, 0): "Ivory"}, (.16, .5, .5), f @ T((-.02, -.475, -.2)))

# ---- head: a long, slim seahorse snout with a flared nose, and calm slanted eyes. It tips down a little
m.part("Face", (0, 3.03, 4.93)); HEAD = T((0, 3.2, 5.3)) @ Matrix.Rotation(math.radians(-13), 4, "X")
def skull(at, size, blocks, name, g=Matrix.Identity(4), turn=None):
    """A box around `at`, in the space of the head: x, forward, up."""
    s = [a / b for a, b in zip(size, blocks)]; cells = {(i, j, k): name for i in range(blocks[0]) for j in range(blocks[1]) for k in range(blocks[2])}
    m.grid("Face", cells, s, g @ HEAD @ T(at) @ (turn or Matrix.Identity(4)) @ T([-a / 2 for a in size]))
skull((0, .1, .1), (1.5, 1.5, 1.4), (2, 2, 2), "Ivory"); skull((0, 1.15, -.1), (1.12, .8, .95), (1, 1, 1), "Ivory"); skull((0, 2.25, -.2), (.66, 1.7, .56), (1, 3, 1), "Ivory")
skull((0, 3.2, -.2), (.98, .5, .86), (1, 1, 1), "Ivory"); skull((0, .95, -.62), (.82, 1.5, .3), (1, 2, 1), "IvoryDeep")
for side, g, q in BOTH:
    turn = Matrix.Rotation(math.radians(24), 4, "Z") @ Matrix.Rotation(math.radians(-16), 4, "X")
    skull((.66, .62, .26), (.34, 1.02, .66), (1, 1, 1), "Dark", g, turn); skull((.74, .66, .2), (.34, .74, .44), (1, 1, 1), "Iris", g, turn); skull((.82, .71, .22), (.3, .2, .46), (1, 1, 1), "Ink", g, turn)
    skull((.42, 3.32, -.05), (.24, .2, .22), (1, 1, 1), "IvoryDeep", g)
    m.part(side + "Ear", g @ Vector((.6, 2.9, 5.6))); leaf(side + "Ear", (.55, 3.0, 5.55), (1.45, 1.75, 5.85), (.3, .1, 1), .56, ("Ivory", "IvoryDeep"), .3, g)
leaf("Face", (0, 3.95, 6.0), (0, 2.3, 6.55), (0, .3, 1), .8, ("Moss", "Leaf"))

# ---- antlers: a mossy branch in a long arch, with leaflets on both sides
ARCH = [Vector(p) for p in ((.35, 3.0, 5.9), (1.05, 2.2, 6.75), (2.1, 1.1, 7.2), (3.2, -.1, 7.2), (4.0, -1.2, 6.85))]
for side, g, q in BOTH:
    m.part(side + "Antler", g @ ARCH[0])
    for n, (a, b) in enumerate(zip(ARCH, ARCH[1:])): d = (b - a).normalized(); bar(side + "Antler", a - d * .1, b + d * .12, .46 - .05 * n, 1, ("Dark", "Moss")[n % 2], None, None, g)
    for t, out, tone in ((.9, (-.2, .35, 1), "Leaf"), (1.5, (.75, .6, .6), "Leaf"), (2.0, (-.35, -.3, 1), "Leaf"), (2.6, (.5, .5, .8), "Leaf"), (3.1, (-.3, -.3, 1), "Leaf"), (3.95, (.8, -.6, .55), "Light")):
        n = min(3, int(t)); p = ARCH[n].lerp(ARCH[n + 1], t - n); bar(side + "Antler", p, p + Vector(out).normalized() * 1.0, .42, 1, tone, .26, None, g)
def lantern(name, at, parent, order, drop=.55):
    for side, g, q in BOTH:
        p = g @ Vector(at); m.part(side + name, p); FRUIT.append((side + name, parent.replace("Side", side), order + (q < 0) * .5)); f = T(p)
        m.grid(side + name, {(0, 0, 0): "Dark"}, (.2, .2, drop + .1), f @ T((-.1, -.1, -drop - .06))); m.grid(side + name, {(0, 0, 0): "Amber"}, (.78, .78, .72), f @ T((-.39, -.39, -drop - .72)))
        m.grid(side + name, {(0, 0, 0): "Honey"}, (.46, .46, .32), f @ T((-.23, -.23, -drop - 1.0)))
lantern("Fruit1", ARCH[2].lerp(ARCH[3], .55), "SideAntler2", 1.); lantern("Fruit2", ARCH[4], "SideAntler3", 1.7, .4)
lantern("Fruit3", (.75, -.75, 1.5), "Spine1", 3.2, .3); lantern("Fruit4", (.7, -2.0, 1.6), "Spine1", 3.9, .45)

# ---- leaves, from the mane to the tail
def grow(name, a, b, wide, order, out, lift=None, pair=True, tone=("Leaf", "Light"), parent=None):
    """a and b: foot and tip. out: the way its face looks. lift: the way the wave pushes it."""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); axis = d.cross(Vector(lift or out)).normalized(); parent = parent or ("Head" if a.z > 4 else "Body" if a.y > -.6 else "Spine1" if a.y > -2.4 else "Spine2")
    for side, g, q in BOTH if pair else (("", Matrix.Identity(4), 1),):
        m.part(side + name, g @ a); LEAVES.append((side + name, parent, Vector((axis.x, axis.y * q, axis.z * q)), order + (q < 0) * .35))
        leaf(side + name, a, b, out, wide, tone, .3, g, tone[0] == tone[1])
ROOF, ALL = (.86, .1, .5), ("Leaf", "Leaf")      # they lie on the back like feathers: big at the shoulders, small at the tail, every tip toward the tail
grow("Mane1", (.35, 2.6, 5.0), (.9, 1.65, 3.85), .72, 0, (.6, -.6, .5)); grow("Mane2", (.42, 2.6, 4.0), (1.15, 1.35, 2.95), .9, .7, (.6, -.5, .6))
grow("Crest1", (0, 1.8, 3.0), (0, -.55, 3.35), 1.05, 1.6, (0, .1, 1), None, False, ALL); grow("Crest2", (0, .1, 3.05), (0, -2.1, 3.4), .92, 3, (0, .1, 1), None, False, ALL); grow("Crest3", (0, -1.4, 3.0), (0, -3.4, 2.95), .76, 4.4, (0, .1, 1), None, False, ALL)
grow("Fin1", (.98, 1.6, 2.5), (1.62, -1.2, 2.1), 1.4, 1.8, ROOF, tone=ALL); grow("Side", (.95, -.3, 2.7), (1.4, -2.8, 2.25), 1.15, 3.4, ROOF, tone=ALL); grow("Rear", (.78, -1.9, 2.55), (1.0, -4.0, 2.05), .8, 5, ROOF, tone=ALL)
grow("Fin2", (1.0, .95, 1.3), (1.8, -1.35, .3), .8, 2.4, (1, .2, .4))

# ---- the tail: a fern spiral of overlapping rings, each its own part
def coil(t):
    a = -math.pi / 2 - math.tau * 1.42 * t ** .95; q = .42 + 1.5 * (1 - t) ** 1.05; return Vector((0, -4.35 + q * math.cos(a) * 1.0 - .35, 3.35 + q * math.sin(a)))
for j in range(COILS):
    a, b = coil(j / COILS), coil((j + 1) / COILS); a = Vector((0, -3.85, 1.55)) if j == 0 else a; d = (b - a).normalized(); w = 1.08 - .058 * j; m.part(f"Coil{j + 1}", a)
    bar(f"Coil{j + 1}", a - d * .2, b + d * .14, w, 1, ("Dark", "Moss")[j % 2], w * .9, (1, 0, 0))
