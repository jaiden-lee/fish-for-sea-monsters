"""Locksmith, a grumpy hermit crab that wears a safe and carries gold keys. Sheet 09-Secret-and-Forgotten/73-75-Secret.png, row 3."""
LEGS = [[(1.9, -.1, 2.1), (3.9, .7, 2.75), (5.2, 1.3, 1.9), (5.75, 1.6, 0)], [(2.0, -2.4, 2.1), (4.2, -2.5, 2.75), (5.6, -2.6, 1.9), (6.2, -2.6, 0)],
        [(1.8, -4.4, 2.1), (3.8, -5.2, 2.75), (5.0, -6.0, 1.9), (5.5, -6.4, 0)]]                   # hip, knee, ankle, toe, right side
LEAN = math.radians(20); OUT_, UP_ = Vector((math.cos(LEAN), 0, math.sin(LEAN))), Vector((-math.sin(LEAN), 0, math.cos(LEAN)))      # the right door leans back with the dome: the way it looks, and its upright edge
DOOR = Vector((3.78, -3.1, 5.75)); R_DOOR = 2.65             # the middle of the right door, and its radius
KEY = Vector((-.26, .86, -.44)).normalized()                 # the way the right key points


def KIND(r):
    """Somebody cracks the safe. The dials turn one way, then back, then click to the number. The keys twist, both doors swing open,
    the treasure pops forward, and the doors slam shut so the handle rattles. The legs shuffle all the time."""
    X, Y, Z, hinge, limb, pair, feather = (r[k] for k in ("X", "Y", "Z", "hinge", "limb", "pair", "feather")); B = 5; flip = lambda v, k: Vector((v.x * k, v.y, v.z)); path = lambda *stops: r["path"](B, *stops)
    # beats: 0 to 2.2 the dial, 2.1 to 2.6 the keys, 2.6 to 4.2 open
    dial = path((.1, 0), (.85, -.62), (1.1, -.62), (1.75, .3), (1.95, .3), (2.2, .125), (4.45, .125), (4.95, 0))
    keys = path((1.75, 0), (2.0, -.16), (2.42, 1), (2.52, .94), (4.0, .94), (4.45, -.05), (4.7, 0))
    door = path((2.42, 0), (2.52, .05), (2.64, .03), (3.14, 1.06), (3.36, .97), (3.55, 1), (3.95, 1), (4.03, 1.03), (4.38, 0), (4.5, .06), (4.62, 0))
    gold = path((2.6, 0), (3.2, 1.1), (3.42, 1), (3.9, 1), (4.2, 0))
    proud = path((2.3, 0), (2.5, -.35), (3.1, 1), (3.95, 1), (4.38, -.5), (4.7, 0))        # crouch, stand tall, get knocked down by the slam
    clank = path((4.36, 0), (4.46, 1), (4.6, -.7), (4.76, .4), (4.92, -.18), (5.08, 0))
    lift = lambda x: feather(x + math.pi + .15) ** 1.4; deg = math.degrees; step = .62; fins = []
    for side, k, late in (("Right", 1, 0), ("Left", -1, math.pi)):
        for i, (hip, knee, ankle, toe) in enumerate(LEGS):
            d = Vector(((toe[0] - hip[0]) * k, toe[1] - hip[1], 0)); far = d.length; d.normalize(); up = d.cross(Z); p = i * math.tau / 3 + late; n = f"{side}%s{i + 1}"
            swing, reach = deg(step * Z.cross(d).y / far), deg(step * d.y / 2.3)
            fins += [hinge(n % "Leg", "Body", d, [(Z, swing, p), (up, reach * .5, p), (up, 7, p, lift)]), hinge(n % "Shin", n % "Leg", -Z, [(up, reach, p), (up, 9, p + .4, lift)])]
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, beats=B, seconds=1.55, bob=.03, roll=0,
        fins=[hinge("Shell", "Body", -Y, [(Y, 1.8, .5), (X, 1.0, 1.7), (X, -3.2, 0, proud)], slides=[(Z, .05, .9, lambda x: math.sin(2 * x)), (Z, .22, 0, proud)]),
              dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Body", moves=[(Z, 3.5, .3), (X, 2.2, 1.4), (X, 6, .1, proud)], slides=[(Y, .12, .9, math.sin)])]),
              *fins,
              *(hinge(n + "Door", "Shell", X * k, [(flip(UP_, k), -80 * k, 0, door)]) for n, k in (("Right", 1), ("Left", -1))), *(hinge(n + "Dial", n + "Door", X * k, [(flip(OUT_, k), 360 * k, 0, dial)]) for n, k in (("Right", 1), ("Left", -1))),
              *(hinge(n + "Treasure", "Shell", X * k, [(X, 3, .5)], slides=[(flip(OUT_, k), 1.35, 0, gold)]) for n, k in (("Right", 1), ("Left", -1))),
              hinge("Handle", "Shell", Z, [(Y, 9, 0, clank)]),
              *pair(hinge, "Claw", "Body", Y, [(X, 4.5, .4), (Z, 4, 1.5), (X, 7, 0, proud)]), 
              *(hinge(n + "Key", n + "Claw", Y, [(Vector((KEY.x * k, KEY.y, KEY.z)), 95 * k, 0, keys), (Vector((KEY.x * k, KEY.y, KEY.z)), 5 * k, 1.1), (X, 3, 1.2)]) for n, k in (("Right", 1), ("Left", -1))),
              *pair(limb, "Whisker", "Face", Z, [(X, 7, 6, .4), (Y, 5, 5, 1.7), (X, -9, 0, 0)], bones=2, lag=.85)])


m = StudModel("Locksmith", [("Brown", "744F36", True), ("BrownDeep", "50362A", True), ("BrownLight", "8E6545", True), ("Rim", "D79C4E", True), ("Gold", "F6B92C", True), ("GoldDeep", "D08E1E", True), ("GoldLight", "FFDC58", True), ("Plate", "F6B92C", False), ("Bolt", "FFDC58", False),
    ("Dial", "2C2B3B", False), ("Digit", "FFF3DA", False), ("Red", "CB5340", True), ("RedDeep", "8F382F", True), ("Tip", "E8C091", True), ("Ink", "171722", False), ("Cyan", "2FF3F3", False)], OUT)
I = Matrix.Identity(4); T = Matrix.Translation


def bar(a, b, wide, n, color, deep=None, side=None):
    """A row of n blocks from a to b, with its frame. color: one name, or one per block. side: the way its width goes. deep: its thickness."""
    a, b = Vector(a), Vector(b); d = b - a; deep = deep or wide; side = Vector(side) if side else d.cross(Vector((0, 0, 1)) if abs(d.normalized().z) < .8 else Vector((0, 1, 0)))
    return {(i, 0, 0): color if isinstance(color, str) else color[i] for i in range(n)}, (d.length / n, wide, deep), frame(a, d, side) @ T((0, -wide / 2, -deep / 2))


def box(at, size, color, f=I): return {(0, 0, 0): color}, size, f @ T([a - b / 2 for a, b in zip(at, size)])


def both(name, pivot, blocks):
    """The same part on both sides. blocks: rows of (cells, scale, frame) for the right side."""
    for side, g, k in (("Right", I, 1), ("Left", MIRROR, -1)):
        part = side + name if "%" not in name else name % side; m.part(part, (pivot[0] * k, *pivot[1:]))
        for cells, scale, f in blocks: m.grid(part, cells, scale, g @ f)


# ---- the safe: a stepped dome with a wide tan brim in front. One string per layer, bottom first: block widths from front to back
c, l, h = 1.1, 1.34, 1.15; FRONT, LOW = 1.35, 2.9; m.part("Shell", (0, -2.2, 3.4))
def skin(i, j, k):
    if j == 0: return "Rim"
    if j == 4: return "Gold"                                 # a hoop behind the doors
    return "BrownDeep" if k == 0 else "BrownLight" if k == 4 else "Brown"
m.grid("Shell", {(i, -j, k): skin(i, j, k) for k, row in enumerate(("777775", "777775", "555553", "355530", "033300")) for j, w in enumerate(map(int, row)) for i in range(-(w // 2), w // 2 + 1) if w}, (c, l, h), T((-c / 2, FRONT - l, LOW)))
m.part("Handle", (0, -2.67, 8.6)); top = LOW + 5 * h
for at, size, color in (((0, -1.62, top + .6), (.75, .62, 1.3), "Gold"), ((0, -3.72, top + .6), (.75, .62, 1.3), "Gold"), ((0, -2.67, top + 1.4), (.9, 3.1, .66), "GoldLight")): m.grid("Handle", *box(at, size, color))

# ---- doors, dials and treasure. In this frame, Z points out of the side of the safe and X points forward. Bars turned by 45 degrees make the round plates
F = Matrix((Vector((0, 1, 0)), UP_, OUT_)).transposed().to_4x4(); F.translation = DOOR
def disc(d, low, thick, color): return [box((0, 0, low + thick / 2), Vector((d, d * .4142, thick)), color, F @ Matrix.Rotation(math.radians(q), 4, "Z")) for q in (0, 45, 90, 135)]
def spoke(q, a, b, w, low, thick, color): return box(((a + b) / 2, 0, low + thick / 2), (b - a, w, thick), color, F @ Matrix.Rotation(math.radians(q), 4, "Z"))
for g in (I, MIRROR):
    for n, (cells, scale, f) in enumerate(disc(4.95, -1.2, 1.18, "BrownDeep")): m.grid("Shell", cells, scale - Vector((.03 * n, 0, .03 * n)), g @ f)
    for y in (1.05, -1.05): m.grid("Shell", *[q if n < 2 else g @ q for n, q in enumerate(box((-R_DOOR - .2, y, .1), (.8, .95, .95), "GoldLight", F))])
both("Door", F @ Vector((-R_DOOR + .1, 0, .1)), disc(2 * R_DOOR, 0, .5, "Plate"))
both("Dial", F @ Vector((0, 0, .4)), [*disc(4.1, .4, .22, "Dial"), *(spoke(q, -1.85, 1.85, .3, .55, .13, "Digit") for q in (0, 90)), *(spoke(q, -1.75, 1.75, .16, .55, .12, "Bolt") for q in (45, 135)),
    *(box((0, 0, .75), (1.45, 1.45, .6), "Plate", F @ Matrix.Rotation(math.radians(q), 4, "Z")) for q in (0, 45)), box((0, .42, 1.05), (.3, .8, .16), "Digit", F)])
both("Treasure", F @ Vector((0, 0, -.8)), [box((0, -.85, -.62), (3.2, 1.5, 1.), "GoldLight", F), box((.75, .45, -.6), (1.3, 1.3, 1.1), "Cyan", F @ Matrix.Rotation(.5, 4, "Z")), box((-.9, .3, -.66), (1.3, 1.1, 1.), "Red", F)])

# ---- body and head: dark sockets, glowing eyes, and a big red snout
m.part("Torso", (0, -2, 3)); m.grid("Torso", *box((0, -2.2, 2.3), (4.4, 6.2, 1.5), "RedDeep"))
m.part("Head", (0, .9, 4.4)); front = 3.2; e = 1.2
m.grid("Head", {(i, 0, k): ("RedDeep", "Red", "Ink", "Brown")[k] for k in range(4) for i in range(-1, 2)}, (e, 2.4, 1.), T((-e / 2, front - 2.4, 1.95)))
m.grid("Head", {(0, 0, 0): "Red"}, (1.5, .75, 1.5), T((-.75, front - .05, 2.3)))                                      # snout
for g in (I, MIRROR):
    m.grid("Head", {(0, 0, 0): "Cyan"}, (1.3, .4, .74), g @ frame((.36, front - .14, 3.98), (1, 0, .36), (0, 1, 0)))
    m.grid("Head", {(0, 0, 0): "Digit"}, (.42, .4, .32), g @ frame((.75, front - .06, 4.32), (1, 0, .34), (0, 1, 0)))
    m.grid("Head", {(0, 0, 0): "BrownLight"}, (2.3, 1.2, .6), g @ frame((.0, front - .85, 4.75), (1, 0, .36), (0, 1, 0)) @ T((0, 0, 0)))
both("Whisker", (.7, 2.1, 5.8), [bar((.7, 2.1, 5.7), (1.1, 2.7, 7.2), .5, 1, "RedDeep"), bar((1.08, 2.6, 7.1), (1.4, 3.9, 7.9), .46, 1, "Red"), box((1.42, 4.05, 7.95), (.75, .75, .75), "Red")])

# ---- legs: a thigh that arches out, then a shin with a pale point
for n, (hip, knee, ankle, toe) in enumerate(LEGS):
    H, K, A, E = map(Vector, (hip, knee, ankle, toe)); d = (A - K).normalized(); side = Vector((-d.y, d.x, 0)); low = A.lerp(E, .4); E.z = .0
    both(f"%sLeg{n + 1}", hip, [bar(H, K + (K - H).normalized() * .35, 1.25, 1, "RedDeep", side=side), bar(K - d * .3, A + d * .3, 1.4, 1, "Red", side=side)])
    both(f"%sShin{n + 1}", ankle, [bar(A - Vector((0, 0, -.3)), low, 1.1, 1, "RedDeep", side=side), bar(low + (A - low) * .15, E, .72, 1, "Tip", side=side)])

# ---- claws: a thick brown arm with a gold curl, and a big key in its grip
A, WRIST = Vector((2.0, 1.2, 3.1)), Vector((3.2, 3.9, 3.1)); axis = (WRIST - A).normalized()
arm = frame(A, axis, (axis.y, -axis.x, 0)); curl = {(i, j, 0): "Gold" for j, row in enumerate(("xx.", "x..", "xxx")) for i, ch in enumerate(row) if ch == "x"}
both("Claw", A, [bar(A - axis * .4, A + axis * 1.3, 1.6, 1, "RedDeep"), bar(A + axis * .9, WRIST + axis * .1, 2.2, 1, "Brown", 2.2),
    (curl, (.5, .5, .24), arm @ T((1.05, -.75, -1.28)))])
g = .74; K = frame(WRIST + KEY * .0, KEY, (-.5, 0, .87)); ring = {(i, j, 0): "Gold" for i in range(4) for j in range(4) if (i in (0, 3)) != (j in (0, 3))}
both("Key", WRIST, [(ring, (g, g, .7), K @ T((0, -2 * g, -.35))), box((4 * g + 1.25, 0, 0), (2.9, .8, .78), "GoldLight", K),
    box((4 * g + 1.35, -.75, 0), (.55, .9, .66), "Gold", K), box((4 * g + 2.35, -.85, 0), (.66, 1.1, .66), "Gold", K)])
