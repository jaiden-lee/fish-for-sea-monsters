"""The First Tide, a star turtle that carries the first island and its cherry tree in a glass flower on its back.
Sheet 09-Secret-and-Forgotten/85-87-Forgotten.png, row 2."""
BEATS = 4
SMALL = .95                                            # everything below is written a little bigger, then scaled to 42 studs
RISE = 3.9                                             # studs the island climbs
FEATHERS, CLOUDS, PANES = [], [], []


def KIND(r):
    """Slow wing strokes. Once per loop the world wakes: the glass opens like a flower, the island climbs out, the tree lifts its boughs,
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
    for name, axis, late in PANES: fins.append(hinge(name, "Body", Z, [(axis, 10 if name == "Pane2" else 16, late, open_), (axis, .8, late * 3)]))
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
def diamond(part, f, size, deep):
    """A gold star with an ice gem: a square that stands on its corner."""
    f = f @ Matrix.Rotation(math.pi / 4, 4, "Z"); box(part, (0, 0, 0), (size, size, deep), "GoldLight", f); box(part, (0, 0, .25), (size * .5, size * .5, deep), "Ice", f)
NAMES = {"n": "Navy", "N": "Nebula", "g": "Gold", "G": "GoldDeep", "l": "GoldLight", "w": "White", "c": "Cream", "i": "IceDeep"}

# ---- shell: a cream belly, a star-blue bowl with a pool on top, and a gold crown around it
X_, Y_ = 4.3, 4.5; bowl = {}
for i in range(-2, 3):
    for j in range(-2, 3):
        if abs(i) + abs(j) > 3: continue
        edge = max(abs(i), abs(j)) == 2
        bowl[i, j, 1] = ("Navy" if (i + j) % 2 else "Nebula") if edge else "Ice" if (i + j) % 2 else "IceDeep"
        if edge: bowl[i, j, 2] = "GoldLight" if not (i + j) % 2 else "Gold"
        else: bowl[i, j, 0] = "Cream" if j == 0 else "White"
m.part("Shell", (0, 0, 0)); m.grid("Shell", bowl, (X_, Y_, 3), T(-X_ / 2, -Y_ / 2, -6))
for g in BOTH: diamond("Shell", g @ frame((10.8, 0, -.2), (0, 1, 0), (0, 0, 1)), 4.4, .9)
diamond("Shell", frame((0, 11.4, 2.6), (-1, 0, 0), (0, 0, 1)), 4, .9)
m.part("Tail", (0, -10.6, -1.4)); box("Tail", (0, -12.8, -1.6), (3.2, 5, 1.8), "Gold")

# ---- neck and head: night blue above, cream below, under a gold helmet that comes down to the beak
m.part("Head", (0, 12.5, -.4)); m.grid("Head", {(0, j, k): ("Navy" if j else "Nebula") if k else "White" for j in (0, 1) for k in (0, 1)}, (6.6, 4.6, 3.1), T(-3.3, 9, -4.4))
m.part("Face", (0, 18, .6)); e, L, H = 2.9, 2.7, 2.6
face = slices([("110", "ggw"), ("333", "lnw"), ("333", "lnw"), ("330", "gNw")], NAMES); face.update({(i, j, 1): "Gold" for i, j, k in list(face) if k == 1 and i == 0 and j > -3})
face.update({(i, j, 2): "Gold" for i, j, k in list(face) if k == 2 and i})
m.grid("Face", face, (e, L, H), at_middle(e, 27, -2.7))
for side, g in (("Right", I), ("Left", MIRROR)):
    box("Face", (3.55, 23.35, 1.1), (1.9, 2.1, 1.4), "Ice", g)
    box("Face", (0, 0, 0), (5.4, 1.5, 1.1), "Gold", g @ frame((3.7, 22.8, 2.6), (.5, -.82, .3), (0, 0, 1)))
    m.part(side + "Horn", g @ Vector((3.2, 20.6, 3.8))); d = Vector((3.4, -5.6, 4)); box(side + "Horn", (d.length / 2, 0, 0), (d.length, 1.6, 1.6), "GoldLight", g @ frame((3.2, 20.6, 4), d, (0, 0, 1)))
m.part("Crest", (0, 20.6, 5)); d = Vector((0, -5.4, 4.6)); box("Crest", (d.length / 2 - .6, 0, 0), (d.length + 1, 2, 1.4), "GoldLight", frame((0, 20.8, 4.9), d, (0, 0, 1)))

# ---- wings: a gold arm with a window of night sky, and long white feathers behind it
def wing(name, at, along, up, q, rows, k, quills, bones):
    """q: block size of the arm. k: size of the feathers. quills: (where it grows on the arm, angle, length, width), outer one first."""
    f = frame(at, along, up); a_, u_, n = (Vector(f.col[i][:3]) for i in range(3)); both_sides(m, name, at, drawn_flat(rows, NAMES), (q, q, 1.5), f @ T(-1, -q * .8, -.75))
    for i, (root, angle, long, wide) in enumerate(quills):
        a = math.radians(angle); way = a_ * math.cos(a) - u_ * math.sin(a); side = a_ * math.sin(a) + u_ * math.cos(a); foot = Vector(at) + a_ * root[0] * k + u_ * root[1] * k + n * (.25 - .35 * i); part = f"Quill{name}{i + 1}"
        both_sides(m, part, foot, {(0, 0, 0): "Cream" if i == 1 else "White"}, (long * k, wide * k, .8), frame(foot, way, side) @ T(0, -wide * k / 2, -.4))
        parent = f"{name}{min(bones, 1 + int(root[0] / 12 * bones))}"; fan = -(5 + 7 * i)
        FEATHERS.append(("Right" + part, "Right" + parent, n, a_, i, fan)); FEATHERS.append(("Left" + part, "Left" + parent, Vector((n.x, -n.y, -n.z)), Vector((a_.x, -a_.y, -a_.z)), i, fan))
wing("Flipper", (7.2, 7.2, -2.2), (.76, -.38, -.54), (.05, .85, -.48), 3.7, ["ggg.", "nlng"], 1.12, [((7, -.4), 26, 11.6, 4.0), ((4.4, -1.2), 34, 10.4, 4.0), ((1.6, -1.6), 46, 8.6, 4.0)], 3)
wing("BackFlipper", (6.8, -6.0, -2.2), (.64, -.6, -.48), (.3, .72, -.5), 3.2, ["gg", "nl"], .8, [((5, -.4), 28, 11.8, 4.6), ((2, -1), 44, 9.4, 4.6)], 2)

# ---- the glass flower: six crystal panes that lean together into a dome, open at the top
for i in range(6):
    a = math.radians(30 + 60 * i); out = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-out.y, out.x, 0)); foot = out * 9.6; d = Vector((0, 0, 11)) - out * 2.6
    name = f"Pane{i + 1}"; m.part(name, foot); box(name, (d.length / 2 - .5, 0, 0), (d.length, 1.7, .8), "IceLight" if i % 2 else "Ice", frame(foot, d, side)); PANES.append((name, side, .1 * (i % 2)))

# ---- the ring that never stops: low at the front left, high at the back right
R_ = 14.5; low = math.radians(145); tilt = math.radians(17); RING_AXIS = Vector((math.cos(low) * math.sin(tilt), math.sin(low) * math.sin(tilt), math.cos(tilt)))
a_ = Vector((math.cos(low) * math.cos(tilt), math.sin(low) * math.cos(tilt), -math.sin(tilt))); hub = Vector((0, -.8, 7.5)); f = Matrix((a_, RING_AXIS.cross(a_), RING_AXIS)).transposed().to_4x4(); f.translation = hub
m.part("Ring", hub); n = 10
for i in range(n): box("Ring", (R_, 0, 0), (1.1, 2 * R_ * math.tan(math.pi / n) + .35, 1.1), "Gold", f @ Matrix.Rotation(math.tau * i / n, 4, "Z"))
for turn in (18, 198): box("Ring", (R_ * 1.05, 0, 0), (2.4, 2.4, 2.4), "GoldLight", f @ Matrix.Rotation(math.radians(turn), 4, "Z"))

# ---- the first island: grass on dark rock. Its waterfalls reach deep into the pool, so they stay whole when it climbs
i_ = 3.9; TOP = 4.4; m.part("Island", (0, 0, 0))
m.grid("Island", {(i, j, 0): "Ice" if j == 0 and i else "GrassLight" if (i + j) % 2 else "Grass" for i in (-1, 0, 1) for j in (-1, 0, 1)}, (i_, i_, 1.7), T(-i_ / 2, -i_ / 2, TOP - 1.7))
box("Island", (0, 0, .4), (8, 8, 5), "Nebula")
for g in BOTH: box("Island", (5.7, 0, .05), (.9, 2.6, 8.4), "IceLight", g)

# ---- the cherry tree: a heap of blossoms on every bough
box("Island", (0, 0, TOP + 2.4), (2.4, 2.4, 5.4), "Bark"); FORK = Vector((0, 0, TOP + 3.7))
def cloud(name, at, size, late, color):
    at = Vector(at); m.part(name, FORK); box(name, at, size, color); out = Vector((at.x, at.y, 0)); up = out.length < 1.5; axis = Vector((1, 0, 0)) if up else out.normalized().cross(Z_UP)
    CLOUDS.append((name, axis if not up else axis * .3, Vector((0, 0, 1.6)) if up else out.normalized(), late))
cloud("Bough1", (0, -.2, 11.7), (7, 7, 4.6), .2, "PinkLight")
for i in range(4): a = math.radians(45 + 90 * i); cloud(f"Bough{i + 2}", (4.6 * math.cos(a), 4.6 * math.sin(a), (8.9, 9.7)[i % 2]), (5.8, 5.8, 3.8), .8 + .6 * i, ("Pink", "PinkDeep")[i % 2])

for name, (pivot, grids) in m.parts.items():
    m.parts[name] = (pivot * SMALL, [(cells, scale * SMALL, T(*(f.translation * SMALL)) @ f.to_3x3().to_4x4()) for cells, scale, f in grids])
