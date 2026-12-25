"""Wreckbite, a ghost shark that wears a pirate wreck. Sheet 09-Secret-and-Forgotten/76-78-Secret.png, row 2."""
RIBS = [(4.35, "Body"), (2.65, "Body"), (.95, "Spine1"), (-.75, "Spine1")]     # where each pair of ribs hangs
RAKE = Vector((0, -math.sin(math.radians(11)), math.cos(math.radians(11))))  # the mast leans back a little
YARD = Matrix.Rotation(math.radians(55), 3, RAKE) @ Vector((1, 0, 0))        # the yard is turned, so the sail shows from the side, the front and 3/4
ROLL = YARD * math.cos(math.radians(15)) - RAKE * math.sin(math.radians(15))    # the yard's back end is higher, as in the art


def KIND(r):
    """A shark swim with a stiff wooden middle and a strong tail. Once per loop the sail rolls up and the mast folds down along the back.
    Then it swings up, the sail drops open and billows, and the skull takes one huge bite."""
    X, Y, Z, path, hinge, limb, pair, ripple, feather = (r[k] for k in ("X", "Y", "Z", "path", "hinge", "limb", "pair", "ripple", "feather")); B = 5
    mast = path(B, (.5, 0), (.75, -.07), (1.55, 1.03), (1.8, .97), (2.3, 1), (2.5, 1.05), (3.05, -.13), (3.4, .06), (3.75, -.02), (4.05, 0))
    turn = path(B, (.6, 0), (1.4, 1), (2.45, 1), (3.1, 0))
    furl = path(B, (.3, 0), (1.15, 1), (2.65, 1), (3.3, 0))
    belly = path(B, (0, .35), (.3, .35), (1.0, 0), (2.7, 0), (3.2, .1), (3.55, 1.6), (4.1, .7), (4.5, .9))
    lift = path(B, (2.5, 0), (2.8, -.35), (3.4, 1), (3.55, 1), (3.75, -.45), (4.2, .1), (4.6, 0))
    jaw = path(B, (0, .3), (.7, 0), (1.4, .35), (2.0, .1), (2.75, .55), (3.4, -1.35), (3.55, -1.4), (3.74, 1), (3.95, .8), (4.4, .1))
    flare = path(B, (2.7, 0), (3.45, 1), (3.7, 1), (4.3, 0))
    ribs = [f for i, (_, bone) in enumerate(RIBS) for f in pair(hinge, f"Rib{i + 1}", bone, -Z, [(Y, -7, i * .8, feather), (Y, -11, i * .5, flare)])]
    sail = dict(part="Sail", shape="limb", facing=-Z, wave=math.sin, bones=[dict(name=f"Sail{j + 1}", parent=f"Sail{j}" if j else "Yard", moves=[
        (ROLL, (30, 62, 72, 74, 74)[j], 0, furl), (ROLL, (17, 4, -9, -13, -13)[j], .25 * j, belly), (ROLL, (1, 2, 4, 5, 6)[j], 1.0 * j)]) for j in range(5)])
    return dict(spine=["Head", "Body", "Spine1", "Spine2", "Tail", "TailTip"], beats=B, wave=.95, turn=(5, 6, 36), lobes=(.55, .8), seconds=1.45, bob=.16, roll=3,
        rise=(.8, 0, path(B, (2.5, .5), (2.9, .1), (3.5, 1), (3.8, .35), (4.5, .5))),
        fins=[dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Head", moves=[(X, 21, 0, lift), (X, 1.5, .8)])]),
              hinge("Jaw", "Face", Y, [(X, 17, 0, jaw)]), *ribs,
              hinge("Mast", "Spine1", Z, [(X, 67, 0, mast), (Y, 1.5, .5)]), hinge("Yard", "Mast", Z, [(RAKE, -55, 0, turn), (RAKE, 3, 1.2)]), sail,
              limb("Tatter", "Sail1", -YARD, [(RAKE, 9, 9, 0), (YARD, 4, 4, .8)], bones=3, lag=1.1, delay=.6),
              ripple("DorsalFin", "Body", Z, (5, 13, 22)), ripple("BellyFin", "Spine2", -Z, (10, 20), delay=1.7), *r["paddles"]("Fin", "Body", row=17, twist=22, lift=8, bend=(12, 20)),
              *pair(limb, "Pelvic", "Body", -Z, [(X, 9, 7, .5), (Y, -6, -4, 1.2)], bones=2), *pair(limb, "RearPelvic", "Spine2", -Z, [(X, 8, 7, 1.6), (Y, -6, -5, 2.2)], bones=2)])


m = StudModel("Wreckbite", [("Bone", "F3E8DC", True), ("BoneDeep", "D3C1B2", True), ("Wood", "93602F", True), ("WoodDeep", "6A4122", True), ("WoodLight", "B47C44", True), ("Cyan", "26F0DE", True), ("Teal", "12BDB4", True), ("TealDeep", "077A80", True),
    ("Ghost", "B4FFF3", True), ("Sail", "EFE2CC", True), ("SailDeep", "D2BFA5", True), ("Dark", "06424C", False), ("Glow", "35FFF0", False), ("Emblem", "55331F", True)], OUT)


def bar(a, b, wide, n, color, deep=None, side=None):
    """A row of n blocks from a to b, with its frame. color: one name, or one per block. side: the way its width goes. deep: its thickness."""
    a, b = Vector(a), Vector(b); d = b - a; deep = deep or wide; side = Vector(side) if side else d.cross(Vector((0, 0, 1)) if abs(d.normalized().z) < .8 else Vector((0, 1, 0)))
    return {(i, 0, 0): color if isinstance(color, str) else color[i] for i in range(n)}, (d.length / n, wide, deep), frame(a, d, side) @ Matrix.Translation((0, -wide / 2, -deep / 2))


NAMES = {"b": "Bone", "d": "BoneDeep", "w": "Wood", "W": "WoodDeep", "l": "WoodLight", "c": "Cyan", "t": "Teal", "T": "TealDeep", "g": "Ghost", "s": "Sail", "S": "SailDeep", "E": "Emblem", "D": "Dark", "G": "Glow"}

# ---- the ghost inside: a glowing core with a round belly, then the wooden stern
cx, cy, cz = 1.45, 2.2, 1.12; m.part("Torso", (0, 0, 0))
m.grid("Torso", slices([("1331", "TgcT"), ("3331", "TcgT"), ("3331", "TgcT"), ("3331", "wwWW"), ("3310", "wwWW")], NAMES), (cx, cy, cz), Matrix.Translation((-cx / 2, 5.2, -2.45)))
v = .72; m.grid("Torso", {(i, -j, 0): "BoneDeep" if j % 2 else "Bone" for j in range(5) for i in ((0,) if j % 2 else (-1, 0, 1))}, (v, .98, .55), Matrix.Translation((-v / 2, 4.2, 1.95)))      # the backbone

# ---- ribs: each hangs from the rail in a curve and creaks open on its own. White in front, wood behind
for n, (y, _) in enumerate(RIBS):
    k = (.9, 1., 1.03, 1.)[n]; top = Vector((2.3 * k, y, 2.0)); P = [top, Vector((2.95 * k, y - .15, .55)), Vector((2.0 * k, y - .4, -1.9))]; col = ("Bone", "Bone", "Wood", "WoodLight")[n]
    for part, g in ((f"RightRib{n + 1}", Matrix.Identity(4)), (f"LeftRib{n + 1}", MIRROR)):
        m.part(part, g @ top)
        for a, b in zip(P, P[1:]): d = (b - a).normalized() * .22; cells, scale, f = bar(a - d, b + d, .8, 1, col, .55, (0, 1, 0)); m.grid(part, cells, scale, g @ f)

# ---- the ship: curved rails, a rear deck, a cabin with lit windows and a railing on its roof
for g in (Matrix.Identity(4), MIRROR):
    for a, b, n, col in (((2.05, 6.1, 2.95), (2.8, 2.1, 2.6), 2, "Wood"), ((2.8, 2.4, 2.65), (3.0, -2.2, 1.9), 2, "WoodLight"), ((3.0, -1.8, 1.9), (2.75, -6.7, 2.2), 1, "Wood")):
        cells, scale, f = bar(a, b, .85, n, col, .75, (1, 0, 0)); m.grid("Torso", cells, scale, g @ f)
    m.grid("Torso", {(0, 0, 0): "WoodDeep"}, (.6, .6, 1.4), g @ Matrix.Translation((1.7, -6.4, 4.1)))
m.grid("Torso", {(0, 0, 0): "Wood"}, (5.25, 4.3, .4), Matrix.Translation((-2.625, -6.7, 1.95)))
m.grid("Torso", {(0, j, 0): "Wood" for j in (0, 1)}, (3.9, 1.35, 1.75), Matrix.Translation((-1.95, -6.2, 2.3)))
for y in (-4.45, -5.7): m.grid("Torso", {(0, 0, 0): "Glow"}, (4.1, .75, .8), Matrix.Translation((-2.05, y - .1, 2.8)))
m.grid("Torso", {(i, 0, 0): "WoodLight" for i in (-1, 0, 1)}, (1.6, 3.4, .45), Matrix.Translation((-.8, -6.6, 3.9)))
m.grid("Torso", {(0, 0, 0): "Wood"}, (3.6, .32, .32), Matrix.Translation((-1.8, -6.26, 4.85)))

# ---- the skull: a long pointed snout, dark sockets, slanted glowing eyes and swept-back spikes
hx, hy, hz = .88, 1.12, .85; m.part("Head", (0, 5.9, .6))
skull = slices([("001", "b"), ("033", "b"), ("033", "b"), ("135", "b"), ("355", "b"), ("355", "bbd")], NAMES)
for i in (2, -2): skull[i, -5, 1] = skull[i, -6, 1] = "Dark"
m.grid("Head", skull, (hx, hy, hz), Matrix.Translation((-hx / 2, 11.6, .3)))
for g in (Matrix.Identity(4), MIRROR):
    m.grid("Head", {(0, 0, 0): "Glow"}, (1., 1.25, .6), g @ frame((1.4, 6.5, 1.22), (1, -.08, .22), (.08, 1, 0)))
    for a, b, w, n in (((.7, 8.6, 2.05), (2.5, 5.1, 2.85), .85, 1), ((1.9, 5.6, 2.3), (2.75, 3.6, 3.35), .7, 1), ((2.2, 6.0, .7), (2.5, 4.8, -2.0), .95, 1)): cells, scale, f = bar(a, b, w, n, "Bone", .6); m.grid("Head", cells, scale, g @ f)
m.grid("Head", {(0, 0, 0): "TealDeep"}, (3.6, 2.2, 2.9), Matrix.Translation((-1.8, 4.6, -2.3)))                             # the throat
def tooth(part, x, y, z, up, color, wide=.6, long=1.):
    """One block that stands on its corner, half sunk into the bone, so it ends in a sharp point."""
    f = Matrix.Diagonal((1, 1, long / wide, 1)) @ Vector((1, 1, 1)).rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4() @ Matrix.Translation((-wide / 2,) * 3)
    for g in (Matrix.Translation((x, y, z)), MIRROR @ Matrix.Translation((x, y, z))): m.grid(part, {(0, 0, 0): color}, (wide,) * 3, g @ f)
for x, y, l in ((.55, 9.85, 1.55), (.8, 8.75, 1.75), (1.5, 7.6, 1.5), (1.65, 6.5, 1.75)): tooth("Head", x, y, .5, False, "Ghost", .72, l)
A, B = Vector((0, 5.2, -1.9)), Vector((0, 10.4, -3.7)); down = frame(A, B - A, (1, 0, 0)); JL = (B - A).length / 4
m.part("Jaw", (0, 5.4, -1.5)); m.grid("Jaw", {(j, i, 0): "Bone" for j, w in enumerate((5, 3, 3, 1)) for i in range(-(w // 2), w // 2 + 1)}, (JL, .9, 1.1), down @ Matrix.Translation((0, -.45, -.6)))
for x, t, l in ((.7, .69, 1.35), (.8, .44, 1.2), (1.6, .14, 1.3)): q = A.lerp(B, t); tooth("Jaw", x, q.y, q.z + .55, True, "Cyan", .72, l)

# ---- mast, yard and sail. The skull and crossbones are painted onto the sail's blocks
BASE = Vector((0, -.2, 1.5)); HIGH = BASE + RAKE * 6.3; NORMAL = RAKE.cross(YARD)
m.part("Mast", BASE); m.grid("Mast", *bar(BASE - RAKE * .3, BASE + RAKE * 7.5, .8, 1, "WoodDeep")); m.grid("Mast", *bar(BASE + RAKE * 7.3, BASE + RAKE * 7.9, 1.15, 1, "Wood"))
g_ = Matrix((YARD, NORMAL, YARD.cross(NORMAL))).transposed().to_4x4(); g_.translation = HIGH + NORMAL * .6; lay = g_ @ Matrix.Rotation(math.radians(15), 4, "Y")      # sail space: x along the yard, z up. The yard's back end is higher
m.part("Yard", HIGH); m.grid("Yard", {(i, 0, 0): "WoodLight" for i in range(1)}, (7.5, .6, .6), lay @ Matrix.Translation((-3.75, -.3, 0)))
q = .68; m.part("Sail", HIGH + NORMAL * .6)
m.grid("Sail", {(i - 4, 0, -1 - n): NAMES[ch] for n, row in enumerate(["sssssssss", "ssEEEEEss", "ssEsEsEss", "ssEEEEEss", "sssEsEsss", "sEsssssEs", "ssEEsEEss", "sssEEEsss", "ssEEsEEss", ".Ess.ssE."]) for i, ch in enumerate(row) if ch != "."}, (q, .3, .54), lay @ Matrix.Translation((-q / 2, -.15, .1)))
m.part("Tatter", lay @ Vector((-4.4 * q, 0, -1.6))); m.grid("Tatter", {(-i, 0, -n): "SailDeep" for n, row in enumerate(["xxx.", ".xxx"]) for i, ch in enumerate(row) if ch == "x"}, (.95, .26, 1.), lay @ Matrix.Translation((-4.5 * q - .8, -.13, -1.3)))

# ---- ghost fins: a dark root and a bright, ragged edge
f = .95
def fin(name, pivot, rows, front, top, size=f, thick=.7): m.part(name, pivot); m.grid(name, drawn(rows, NAMES), (thick, size, size), Matrix.Translation((-thick / 2, front, top)))
fin("Tail", (0, -5.5, .6), ["......c", ".....cc", "....tcc", "...ttc.", "TTTtc..", "TTTtc..", "...ttc.", "....tcc", "......c"], -5.2, 6.2, 1.02)
fin("DorsalFin", (0, 3.4, 2.4), ["...c", "..cc", ".tc.", "Ttcc"], 5.0, 5.9)
both_sides(m, "Fin", (2.0, 3.6, -1.6), drawn_flat(["Ttc..", "Tttc.", ".Tttc"], NAMES), (1.2, .95, .5), frame((2.0, 4.1, -1.45), (.62, -.66, -.42), (.15, .5, 1)) @ Matrix.Translation((0, -.3, -.25)))
for name, x, y, z, d in (("Pelvic", 1.1, 5.0, -1.8, (.25, -.45, -.9)), ("RearPelvic", 1.5, -2.8, -1.5, (.45, -.72, -.5))):
    at = Vector((x, y, z)); d = Vector(d); both_sides(m, name, at, *bar(at - d * .3, at + d * 2.3, 1., 1, "Cyan", .45, (.1, .8, -.4)))
