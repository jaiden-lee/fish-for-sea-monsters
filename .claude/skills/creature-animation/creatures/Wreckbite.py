"""Wreckbite, a ghost shark that wears a pirate wreck. Sheet 09-Secret-and-Forgotten/76-78-Secret.png, row 2."""
S = 78
Y = lambda px: (900 - px) / S            # pixels of the side view at triple size, to studs
Z = lambda py: (520 - py) / S
RIBS = [(505, "Body"), (605, "Body"), (717, "Body"), (829, "Spine1"), (941, "Spine1"), (1053, "Spine2")]     # where a rib can hang. Three pairs are modeled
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

# ---- hull: a wooden rail on top, the glowing ghost in the middle, a keel below, and the cabin at the back. One grid
cx, cy, cz = 1.85, 1.56, 1.6; m.part("Torso", (0, 0, 0))
torso = slices([("0333", "blgT"), ("0333", "blct"), ("0333", "blgT"), ("0333", "blcW"), ("0333", "blgW"), ("3331", "WwwW"), ("3331", "WwwW")], NAMES)
for j in (-1, -2, -3): torso[0, j, 2] = "Bone" if j % 2 else "BoneDeep"
for i in (1, -1): torso[i, -6, 3] = "Glow"
m.grid("Torso", torso, (cx, cy, cz), Matrix.Translation((-cx / 2, 5.1, -2.5)))
m.grid("Torso", {(0, 0, 0): "WoodLight"}, (6.3, 3.6, .5), Matrix.Translation((-3.15, -6.05, 3.85)))             # the cabin's roof

# ---- ribs: each hangs from the rail and creaks open on its own
for n in (0, 2, 4):
    w = 1.5 * cx; y = (4.35, 1.95, -1.15)[n // 2]; top = 1.3
    both_sides(m, f"Rib{n + 1}", (w, y, top), {(0, 0, k): (("BoneDeep", "Bone") if n < 2 else ("WoodDeep", "Wood"))[k] for k in (0, 1)}, (.75, .95, 2.), Matrix.Translation((w - .25, y - .47, top - 4.)))

# ---- the skull, with dark sockets and slanted glowing eyes
hx, hy, hz = 1.55, 1.62, 1.15; m.part("Head", (0, Y(440), Z(470)))
skull = slices([("01", "bb"), ("13", "bb"), ("33", "bb"), ("33", "bd")], NAMES); skull[1, -3, 1] = skull[-1, -3, 1] = "Dark"
m.grid("Head", skull, (hx, hy, hz), Matrix.Translation((-hx / 2, 11.1, .2)))
for g in (Matrix.Identity(4), MIRROR):
    m.grid("Head", {(0, 0, 0): "Glow"}, (1.0, 1.15, 1.05), g @ Matrix.Translation((1.5, 6.55, 1.62)))
    m.grid("Head", {(0, 0, 0): "Bone"}, (1.95, 1.1, .5), g @ frame((.75, 7.2, 1.98), (1, -.05, .17), (.05, 1, 0)))                       # an angry brow
m.grid("Head", {(0, 0, 0): "Dark"}, (3.3, 2.4, 2.2), Matrix.Translation((-1.65, 4.6, -1.9)))                             # the throat
def tooth(part, x, y, z, up, color, wide=.72, long=1.15):
    for q in (x, -x): m.grid(part, {(0, 0, 0): color}, (wide, wide, long), Matrix.Translation((q - wide / 2, y - wide / 2, z - .15 if up else z - long + .15)))
tooth("Head", .42, 10.55, .2, False, "Ghost"); tooth("Head", 1.75, 9.0, .2, False, "Ghost"); tooth("Head", 1.75, 7.2, .2, False, "Ghost")
A, B = Vector((0, 4.7, -1.5)), Vector((0, 10.1, -3.5)); down = frame(A, B - A, (1, 0, 0)); JL = (B - A).length / 3
m.part("Jaw", (0, Y(485), Z(530))); m.grid("Jaw", {(j, i, 0): "Bone" if j else "BoneDeep" for j in range(3) for i in ((-1, 0, 1) if j < 2 else (0,))}, (JL, 1.45, 1.), down @ Matrix.Translation((0, -.72, -.5)))
for x, t in ((.38, .9), (1.65, .52)): q = A.lerp(B, t); tooth("Jaw", x, q.y, q.z + .5, True, "Cyan", .62)

# ---- mast, yard and sail. The skull on the sail is painted onto its blocks
BASE = Vector((0, Y(915), Z(400))); HIGH = BASE + RAKE * 5.2; NORMAL = RAKE.cross(YARD)
m.part("Mast", BASE); m.grid("Mast", *bar(BASE - RAKE * .3, BASE + RAKE * 6.6, .95, 2, "WoodDeep"))
g_ = Matrix((YARD, NORMAL, YARD.cross(NORMAL))).transposed().to_4x4(); g_.translation = HIGH + NORMAL * .6; lay = g_ @ Matrix.Rotation(math.radians(15), 4, "Y")      # sail space: x along the yard, z up. The yard's back end is higher
m.part("Yard", HIGH); m.grid("Yard", {(i, 0, 0): "WoodLight" for i in range(2)}, (3.67, .62, .62), lay @ Matrix.Translation((-3.67, -.31, 0)))
q = .86; m.part("Sail", HIGH + NORMAL * .6)
m.grid("Sail", {(i - 3, 0, -1 - n): NAMES[ch] for n, row in enumerate(["sEEEEEs", "sEsEsEs", "sEEEEEs", "ssEsEss", "sssssss"]) for i, ch in enumerate(row)}, (q, .3, .98), lay @ Matrix.Translation((-q / 2, -.15, .1)))
m.part("Tatter", lay @ Vector((-3.4 * q, 0, -2))); m.grid("Tatter", {(-i, 0, -n): "SailDeep" for n, row in enumerate(["xx.", "xxx"]) for i, ch in enumerate(row) if ch == "x"}, (1.0, .26, 1.0), lay @ Matrix.Translation((-3.5 * q - .95, -.13, -1.6)))

# ---- ghost fins: a dark root and a bright edge
f = 1.55
def fin(name, pivot, rows, front, top): m.part(name, pivot); m.grid(name, drawn(rows, NAMES), (.8, f, f), Matrix.Translation((-.4, front, top)))
fin("Tail", (0, Y(1330), Z(495)), ["...c", "..tc", "TTt.", "..tc", "...c"], -5.3, 4.3)
fin("DorsalFin", (0, Y(600), Z(380)), [".c", "tc"], 4.7, 5.0)
both_sides(m, "Fin", (2.0, Y(600), Z(660)), drawn_flat(["Ttc.", ".Ttc"], NAMES), (f, 1.35, .55), frame((2.0, Y(600) + .3, Z(645)), (.62, -.66, -.42), (.15, .5, 1)) @ Matrix.Translation((0, -.3, -.27)))
for name, x, px, py, d in (("Pelvic", 1.4, 450, 660, (.35, -.45, -.8)), ("RearPelvic", 1.3, 1100, 640, (.45, -.72, -.5))):
    at = Vector((x, Y(px), Z(py))); both_sides(m, name, at, *bar(at - Vector(d) * .3, at + Vector(d) * 1.9, 1.2, 1, "Cyan", .5, (.1, .8, -.4)))
