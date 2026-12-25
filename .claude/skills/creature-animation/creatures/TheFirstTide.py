"""The First Tide, a star turtle that carries the first island and its cherry tree in a crystal globe on its back.
Sheet 09-Secret-and-Forgotten/85-87-Forgotten.png, row 2."""
BEATS = 4
SMALL = .9                                             # everything below is written a little bigger, then scaled to 42 studs
RISE = 3.9                                             # studs the island climbs
FEATHERS, CLOUDS, PANES = [], [], []


def KIND(r):
    """Slow wing strokes. Once per loop the world wakes: the globe opens like a flower, the island climbs out, the tree lifts its boughs,
    and the crown and the feathers spread wide. The gold ring never stops turning."""
    X, Y, Z, limb, hinge, path = (r[k] for k in ("X", "Y", "Z", "limb", "hinge", "path"))
    open_ = path(BEATS, (.3, 0), (.62, -.05), (1.45, 1), (2.35, 1), (3.3, -.03), (3.65, 0))          # glass, first
    climb = path(BEATS, (.4, 0), (.75, -.07), (1.75, 1.04), (2.0, 1), (2.4, 1), (3.5, -.03), (3.8, 0))
    lift = path(BEATS, (.7, 0), (1.0, -.25), (1.75, 1), (2.45, .9), (3.05, -.22), (3.6, 0))             # boughs, late, with a sway after
    proud = path(BEATS, (.5, 0), (.8, -.12), (1.5, 1), (2.4, 1), (3.2, -.08), (3.6, 0))               # crown, feathers and head

    fins = [hinge("Shell", "Body", Z, []), hinge("Face", "Head", Y, [(X, 13, .2, proud), (X, 2.5, .8), (Z, 5, .3), (Y, 2.5, 1.2)])]
    for side, m in (("Right", 1), ("Left", -1)):
        fins.append(hinge(side + "Horn", "Face", -Y, [(Z, 20 * m, 0, proud), (X, -10, 0, proud), (Z, 2 * m, 1.6)]))
    fins.append(hinge("Crest", "Face", -Y, [(X, -20, .3, proud), (X, 2, 1.8)]))

    # the world on its back
    fins.append(hinge("Island", "Body", Z, [(Y, 1.2, .5), (X, 1.2, 2)], slides=[(Z, RISE, 0, climb), (Z, .14, .9, math.sin)]))
    for name, axis, out, late in CLOUDS:
        fins.append(hinge(name, "Island", Z, [(axis, 12, late * .35, lift), (axis, 2.6, late), (Z, 2.5, late * 1.3 + 1)], slides=[(Vector(out), .55, late * .35, lift)]))
    for name, axis, late in PANES: fins.append(hinge(name, "Body", Z, [(axis, 12 if name == "Pane2" else 21, late, open_), (axis, .8, late * 3)]))
    fins.append(hinge("Ring", "Body", Z, [(RING_AXIS, 360, 0, r["spin"](BEATS, 1))]))

    # wings: a slow, deep stroke that runs out to the tip. The feathers follow late, and fan out when the world wakes
    fins += r["pair"](limb, "Flipper", "Body", X, [(Y, -17, -6, 0), (X, 5, 2, 1.4), (Z, 5, 1.5, .8)], lag=.7)
    fins += [limb("RightBackFlipper", "Body", X, [(Z, 8, 4, 0), (Y, -7, -4, 1)], bones=2), limb("LeftBackFlipper", "Body", -X, [(Z, 8, 4, 0), (Y, 7, 4, 1)], bones=2)]
    for name, parent, normal, along, order, fan in FEATHERS:
        fins.append(hinge(name, parent, -Y, [(normal, fan, .12 * order, proud), (along, 5.5, 1.5 + .35 * order), (normal, 2.5, 2 + .5 * order)]))
    fins.append(limb("Tail", "Body", -Y, [(Z, 7, 6, .6), (X, 5, 3, 0)], bones=2))
    for part in fins:
        for b in part["bones"]:
            if b.get("slides"): b["slides"] = [(a, studs * SMALL, late, w) for a, studs, late, w in b["slides"]]
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), head=[(X, 2.5, 1.2), (Z, 3.5, .4)], lobes=None, seconds=2.1, beats=BEATS, bob=.45, roll=2, fins=fins)


m = StudModel("TheFirstTide", [("Navy", "20265C", True), ("Nebula", "3C4688", True), ("Gold", "F4B324", True), ("GoldDeep", "CC8413", True), ("GoldLight", "FFDA62", True), ("White", "FBF4EC", True), ("Cream", "DCCDBF", True),
    ("IceLight", "D6F5FF", False), ("Ice", "6FD6FF", False), ("IceDeep", "2FA2EA", False), ("PinkLight", "FFD3E8", True), ("Pink", "FF9ACB", True), ("PinkDeep", "EC6BAE", True), ("Grass", "63B545", True), ("GrassLight", "93D65A", True), ("Bark", "74432F", True)], OUT)
# Studs. The middle of the dome is at x 0, y 0, and the pool in the shell is at z 0.
T = lambda *p: Matrix.Translation(p); I = Matrix.Identity(4); BOTH = (I, MIRROR)
def box(part, at, size, name, f=I): m.grid(part, {(0, 0, 0): name}, size, f @ T(*[a - b / 2 for a, b in zip(at, size)]))
def bar(part, a, b, up, wide, thick, name, more=.4, f=I):
    """A long block from a to b, and a little further at both ends. up: the direction of its width."""
    a, b = Vector(a), Vector(b); d = b - a; box(part, (d.length / 2, 0, 0), (d.length + more, wide, thick), name, f @ frame(a, d, up))
def spun(degrees): return Matrix.Rotation(math.radians(degrees), 4, "Z")
def disc(part, r, low, top, name, long=1):
    """A round plate: three turned blocks. Each one is a hair thinner, so they don't flicker."""
    for n in range(3): box(part, (0, 0, (low + top) / 2), (2 * r * .92, 2 * r * .92, top - low - .12 * n), name, Matrix.Diagonal((1, long, 1, 1)) @ spun(30 * n))
def gem(part, f, size):
    """A gold star with an ice gem: two squares that stand on their corners, and four points."""
    f = f @ Matrix.Diagonal((.8, 1, 1, 1)) @ spun(45); box(part, (0, 0, 0), (size, size, .9), "GoldLight", f); box(part, (0, 0, .3), (size * .52, size * .52, .9), "Ice", f)
NAMES = {"n": "Navy", "N": "Nebula", "g": "Gold", "G": "GoldDeep", "l": "GoldLight", "w": "White", "c": "Cream"}

# ---- shell: a cream belly, a night-blue bowl with a round pool, and a gold crown around it
m.part("Shell", (0, 0, 0)); disc("Shell", 8.2, -6.7, -3.4, "White", 1.14); disc("Shell", 9.7, -4.3, -.5, "Navy", 1.06); disc("Shell", 9.4, -1.7, .1, "IceDeep"); box("Shell", (0, 0, -6.9), (6.4, 16, 1.5), "Cream")
RIM = 11.9; n = 12
for i in range(n): box("Shell", (RIM, 0, -.1), (2.3, 2 * RIM * math.tan(math.pi / n) + .7, 2.6 + .1 * (i % 2)), "Gold", spun(360 / n * (i + .5)))
for turn in (32, 58, 122, 148, 212, 238, 302, 328): box("Shell", (0, 0, 0), (3.3, 3.3, 1), "GoldLight", spun(turn) @ frame((RIM + .7, 0, 1.0), (0, 1, 0), (0, 0, 1)) @ spun(45))
for g in BOTH: gem("Shell", g @ frame((RIM + 1.3, 0, .2), (0, 1, 0), (.12, 0, 1)), 5)
gem("Shell", frame((0, RIM + 1.4, 1.7), (-1, 0, 0), (0, -.25, 1)), 4.4)
m.part("Tail", (0, -10.6, -1.4)); gem("Tail", frame((0, -13.2, .4), (1, 0, 0), (0, -.8, .6)), 4.2); bar("Tail", (0, -11, -2.2), (0, -15.6, -2.8), (1, 0, 0), 2.6, 1.4, "Navy")

# ---- neck and head: night blue above, cream below, under a gold helmet with a hooked beak
m.part("Head", (0, 12.5, -.4)); NECK = [(0, 9, -2.2), (0, 12.4, -1.6), (0, 15.6, -.7), (0, 18.8, .1)]
for i, (a, b) in enumerate(zip(NECK, NECK[1:])):
    w = 7 - .8 * i; bar("Head", a, b, (1, 0, 0), w, 3.6 - .2 * i, "Nebula" if i % 2 else "Navy", .5); d = Vector((0, 0, -2)); bar("Head", Vector(a) + d, Vector(b) + d, (1, 0, 0), w - 1.3, 2 - .1 * i, "Cream" if i % 2 else "White", .7)
m.part("Face", (0, 18, .6)); e, L, H = 1.25, 1.5, 1.2
m.grid("Face", slices([("001110", "gggggw"), ("013330", "ggggww"), ("033330", "ggnnww"), ("135553", "ggnnww"), ("355553", "ggnnww"), ("355553", "gnnnnw"), ("355553", "gnnnnw"), ("133330", "gnnnnw")], NAMES), (e, L, H), at_middle(e, 28.6, -3.2))
box("Face", (0, 28.3, -1.3), (1.05, 1.5, 1.7), "Gold")                                      # the hook of the beak
for side, g in (("Right", I), ("Left", MIRROR)):
    eye = g @ frame((2.85, 23.3, .45), (-.42, 1, -.3), (0, .3, 1)); box("Face", (0, 0, 0), (3.6, 1.7, 1.5), "Ice", eye); box("Face", (.35, .1, 0), (1.9, .85, 1.8), "IceLight", eye)
    bar("Face", (1.3, 27.6, 1.6), (3.7, 22.8, 2.5), (0, 0, 1), 1.0, 1.4, "GoldLight", .5, g); bar("Face", (3.5, 23, 2.2), (4.2, 18.2, 4.2), (0, 0, 1), 1.7, 1.2, "GoldLight", .5, g)
    m.part(side + "Horn", g @ Vector((3.2, 20.4, 3.4))); bar(side + "Horn", (3.2, 21, 3.4), (4.8, 18.4, 6), (0, 1, 1), 1.9, 1.3, "Gold", .4, g); bar(side + "Horn", (4.7, 18.6, 5.8), (5.4, 17.6, 8.2), (0, 1, 1), 1.1, 1, "GoldLight", .4, g)
m.part("Crest", (0, 20.6, 3.8)); bar("Crest", (0, 25, 3.7), (0, 20.4, 5.2), (1, 0, 0), 1.5, 1.4, "GoldLight"); bar("Crest", (0, 20.8, 5), (0, 18.2, 7.6), (1, 0, 0), 1, 1.1, "Gold")

# ---- wings: a curved gold edge around a window of night sky with a star, and long white feathers with pointed tips
def wing(name, at, along, up, k, edge, inner, sky, stars, quills, bones):
    """k: size. edge, inner: the gold lines, as (along, up, width). sky: (middle along, up, length, width). quills: (root along, root up, angle, length, width), outer one first."""
    f = frame(at, along, up); a_, u_, n = (Vector(f.col[i][:3]) for i in range(3)); reach = edge[-1][0]
    for side, g in (("Right", I), ("Left", MIRROR)):
        part = side + name; h = g @ f @ Matrix.Diagonal((k, k, 1, 1)); m.part(part, g @ Vector(at))
        for thick, line in ((1.7, edge), (1.5, inner)):
            for j, (a, b) in enumerate(zip(line, line[1:])): d = Vector((b[0] - a[0], b[1] - a[1], 0)); box(part, (d.length / 2, 0, 0), (d.length + .7, a[2], thick - .08 * j), "GoldLight" if line is edge and j % 2 else "Gold", g @ f @ T(a[0] * k, a[1] * k, 0) @ spun(math.degrees(math.atan2(d.y, d.x))) @ Matrix.Diagonal((k, k, 1, 1)))
        for c, u, long, wide in sky: box(part, (c, u, 0), (long, wide, 1.1), "Navy", h)
        c, u, size = stars; box(part, (c, u, 0), (size, size * .3, 1.75), "GoldLight", h); box(part, (c, u, 0), (size * .3, size, 1.83), "GoldLight", h)
        for i, (c, u, angle, long, wide) in enumerate(quills):
            a = math.radians(angle); way = a_ * math.cos(a) - u_ * math.sin(a); across = a_ * math.sin(a) + u_ * math.cos(a); foot = Vector(at) + (a_ * c + u_ * u) * k + n * (.3 - .12 * i); q = f"{side}Quill{name}{i + 1}"; m.part(q, g @ foot)
            w = wide * k; l = long * k; h2 = g @ frame(foot, way, across); shade = "Cream" if i % 2 else "White"; box(q, (l / 2 - .3, 0, 0), (l, w, .7), shade, h2); box(q, (0, 0, 0), (w / 2 ** .5, w / 2 ** .5, .62), "Gold" if i == 0 else shade, h2 @ T(l - .3, 0, 0) @ spun(45))
            flip = 1 if side == "Right" else -1; v = lambda p: p if flip > 0 else Vector((p.x, -p.y, -p.z)); FEATHERS.append((q, f"{side}{name}{min(bones, 1 + int(c / reach * bones))}", v(n), v(a_), i, -(3 + 5 * i)))
wing("Flipper", (7.4, 7.0, -2.4), (.78, -.34, -.52), (.05, .86, -.46), 1.0, [(-1, 1.6, 1.9), (3.6, 3.5, 1.8), (8.4, 3.2, 1.6), (12.4, 1.2, 1.4), (16, -2.2, 1)], [(-.5, -2.2, 1.2), (5.5, -2, 1.1), (11.8, 1, 1)],
    [(3.4, .6, 8.6, 4.8), (8.4, 1.4, 4, 3)], (4.8, .8, 3.6), [(13.4, -.2, 38, 9.5, 2.2), (11.2, -.2, 43, 10.5, 2.4), (8.8, -1, 48, 10.2, 2.6), (6.2, -1.6, 54, 9.4, 2.7), (3.4, -1.8, 61, 8, 2.7), (.8, -1.8, 70, 6, 2.5)], 3)
wing("BackFlipper", (6.6, -6.6, -2.4), (.66, -.6, -.46), (.3, .74, -.5), .82, [(-1, 1.4, 1.8), (4.4, 2.8, 1.7), (9, 1.4, 1.5), (13, -1.6, 1)], [(-.5, -1.8, 1.2), (7.5, -.8, 1)], [(3.6, .5, 8.4, 3.6)], (4.4, .6, 3),
    [(10.4, -.4, 32, 9.4, 2.4), (7.8, -.8, 40, 9.6, 2.7), (4.8, -1.4, 49, 8.6, 2.8), (1.8, -1.6, 60, 6.6, 2.7)], 2)

# ---- the crystal globe: six arched ribs with a bar across each, which open like petals
CORE = 1.0; BALL = 11.2
for i in range(6):
    a = math.radians(30 + 60 * i); out = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-out.y, out.x, 0)); at = lambda e, r=BALL: out * (r * math.cos(math.radians(e))) + Vector((0, 0, CORE + r * math.sin(math.radians(e))))
    name = f"Pane{i + 1}"; m.part(name, at(0)); stops = (-4, 16, 35, 54, 72, 87); PANES.append((name, side, .1 * (i % 2)))
    for j, (b, c) in enumerate(zip(stops, stops[1:])): bar(name, at(b), at(c), side, 1.15 - .1 * j, .75, "Ice" if j % 2 else "IceLight", .25)
    box(name, (0, 0, 0), (2 * BALL * math.cos(math.radians(44)) * math.tan(math.pi / 6) + .1, .7, .6), "Ice", frame(at(44, BALL * .985), side, (0, 0, 1)))

# ---- the ring that never stops: low at the front left, high at the back right
R_ = 15.6; low = math.radians(145); tilt = math.radians(17); RING_AXIS = Vector((math.cos(low) * math.sin(tilt), math.sin(low) * math.sin(tilt), math.cos(tilt)))
a_ = Vector((math.cos(low) * math.cos(tilt), math.sin(low) * math.cos(tilt), -math.sin(tilt))); hub = Vector((0, -.8, 7.5)); f = Matrix((a_, RING_AXIS.cross(a_), RING_AXIS)).transposed().to_4x4(); f.translation = hub
m.part("Ring", hub); n = 12
for i in range(n): box("Ring", (R_, 0, 0), (.9, 2 * R_ * math.tan(math.pi / n) + .25, .9), "Gold", f @ spun(360 * i / n))
for turn, size in ((13, 2.3), (105, 1.7), (193, 2.3), (285, 1.7)): box("Ring", (R_, 0, 0), (size, size, size), "GoldLight", f @ spun(turn))

# ---- the first island: grass on dark rock that narrows down. Its waterfalls reach deep into the pool, so they stay whole when it climbs
TOP = 4.2; m.part("Island", (0, 0, 0))
for w, d, h, name in ((12, 7.4, 1.5, "Grass"), (9.4, 10.6, 1.7, "Grass"), (6.5, 6.7, 2.0, "GrassLight")): box("Island", (0, 0, TOP - 1.5 + h / 2), (w, d, h), name)
for w, d, top, low in ((10.4, 8.6, TOP - 1.4, 1.2), (7.6, 6.4, 1.4, -.8), (4.4, 3.8, 0, -3.6)): box("Island", (0, 0, (top + low) / 2), (w, d, top - low), "Nebula" if w > 9 else "Navy")
for x, y, w, d in ((6.05, .4, .8, 2.6), (2.7, 5.35, 2, .8), (-1.6, -5.35, 2.4, .8)):
    for g in BOTH if x > 6 else (I,): box("Island", (x, y, 0), (w, d, 2 * TOP + .3), "IceLight", g)
box("Island", (0, .4, TOP - .7), (12.2, 1.7, 2.4), "Ice")                                  # the brook between the falls

# ---- the cherry tree: a bent trunk, and a heap of blossoms on every bough
FORK = Vector((0, 0, TOP + 2.2)); bar("Island", (.5, -.3, TOP - .6), (-.2, 0, TOP + 2.8), (0, 1, 0), 2, 1.9, "Bark"); bar("Island", (-.1, 0, TOP + 2.2), (3.2, .9, TOP + 4.6), (0, 1, 0), 1.1, 1.1, "Bark"); bar("Island", (-.1, 0, TOP + 2.2), (-3, -.9, TOP + 4.4), (0, 1, 0), 1.1, 1.1, "Bark")
def cloud(name, at, late, *puffs):
    """puffs: (offset from at, size, color)."""
    at = Vector(at); m.part(name, FORK); out = Vector((at.x, at.y, 0)); up = out.length < 1.5; axis = Vector((1, 0, 0)) if up else out.normalized().cross(Z_UP)
    for off, size, color in puffs: box(name, at + Vector(off), size, color)
    CLOUDS.append((name, axis if not up else axis * .3, Vector((0, 0, 1.4)) if up else out.normalized(), late))
cloud("Bough1", (0, -.2, TOP + 5.6), .2, ((0, 0, 0), (6.4, 6.2, 3.4), "Pink"), ((.3, .1, 1.9), (3.9, 3.7, 1.7), "PinkLight"))
for i, (x, y, z) in enumerate(((4.3, 2.4, 4.0), (-2.6, 3.9, 3.7), (-4.4, -2.3, 4.2), (2.4, -4.0, 3.6))):
    cloud(f"Bough{i + 2}", (x, y, TOP + z), .8 + .6 * i, ((0, 0, 0), (5.6, 5.2, 2.7), "PinkDeep" if i % 2 else "Pink"), ((-.12 * x, -.12 * y, 1.4), (3.9, 3.7, 1.9), "PinkLight" if i % 2 == 0 else "Pink"))

for name, (pivot, grids) in m.parts.items():
    m.parts[name] = (pivot * SMALL, [(cells, scale, Matrix.Diagonal((SMALL, SMALL, SMALL, 1)) @ f) for cells, scale, f in grids])
