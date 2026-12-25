"""Locksmith, a grumpy hermit crab that wears a safe and carries gold keys. Sheet 09-Secret-and-Forgotten/73-75-Secret.png, row 3."""
LEGS = [[(1.9, -.1, 2.2), (3.8, .9, 2.5), (5.0, 1.6, 1.75), (5.45, 1.9, 0)], [(2.0, -2.2, 2.2), (4.1, -2.3, 2.5), (5.3, -2.4, 1.75), (5.8, -2.4, 0)],
        [(1.8, -4.2, 2.2), (3.7, -5.0, 2.5), (4.8, -5.7, 1.75), (5.25, -6.0, 0)]]                   # hip, knee, ankle, toe, right side
DOOR = (3.75, -3.6, 5.6); R_DOOR = 2.5                      # the middle of the right door, and its radius
KEY = Vector((-.3, .86, -.42)).normalized()                  # the way the right key points


def KIND(r):
    """Somebody cracks the safe. The dials turn one way, then back, then click to the number. The keys twist, both doors swing open,
    the treasure pops forward, and the doors slam shut so the handle rattles. The legs shuffle all the time."""
    X, Y, Z, hinge, limb, pair, feather = (r[k] for k in ("X", "Y", "Z", "hinge", "limb", "pair", "feather")); B = 5; path = lambda *stops: r["path"](B, *stops)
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
              *pair(hinge, "Door", "Shell", X, [(Z, -76, 0, door)]), *pair(hinge, "Dial", "RightDoor", X, [(X, 360, 0, dial)]),
              *(hinge(n + "Treasure", "Shell", X * k, [(X, 3, .5)], slides=[(X * k, 1.15, 0, gold)]) for n, k in (("Right", 1), ("Left", -1))),
              hinge("Handle", "Shell", Z, [(Y, 9, 0, clank)]),
              *pair(hinge, "Claw", "Body", Y, [(X, 4.5, .4), (Z, 4, 1.5), (X, 7, 0, proud)]), 
              *(hinge(n + "Key", n + "Claw", Y, [(Vector((KEY.x * k, KEY.y, KEY.z)), 95 * k, 0, keys), (Vector((KEY.x * k, KEY.y, KEY.z)), 5 * k, 1.1), (X, 3, 1.2)]) for n, k in (("Right", 1), ("Left", -1))),
              *pair(limb, "Whisker", "Face", Z, [(X, 7, 6, .4), (Y, 5, 5, 1.7), (X, -9, 0, 0)], bones=2, lag=.85)])


m = StudModel("Locksmith", [("Brown", "744F36", True), ("BrownDeep", "50362A", True), ("BrownLight", "8E6545", True), ("Rim", "D79C4E", True), ("Gold", "F6B92C", True), ("GoldDeep", "D08E1E", True), ("GoldLight", "FFDC58", True), ("Plate", "F6B92C", False), ("Bolt", "FFDC58", False),
    ("Dial", "2C2B3B", False), ("Digit", "FFF3DA", False), ("Red", "CB5340", True), ("RedDeep", "8F382F", True), ("Tip", "E8C091", True), ("Ink", "171722", False), ("Cyan", "2FF3F3", False)], OUT)


def bar(a, b, wide, n, color, deep=None, side=None):
    """A row of n blocks from a to b, with its frame. color: one name, or one per block. side: the way its width goes. deep: its thickness."""
    a, b = Vector(a), Vector(b); d = b - a; deep = deep or wide; side = Vector(side) if side else d.cross(Vector((0, 0, 1)) if abs(d.normalized().z) < .8 else Vector((0, 1, 0)))
    return {(i, 0, 0): color if isinstance(color, str) else color[i] for i in range(n)}, (d.length / n, wide, deep), frame(a, d, side) @ Matrix.Translation((0, -wide / 2, -deep / 2))


def both(name, pivot, blocks):
    """The same part on both sides. blocks: rows of (cells, scale, frame) for the right side."""
    for side, g, k in (("Right", Matrix.Identity(4), 1), ("Left", MIRROR, -1)):
        part = side + name if "%" not in name else name % side; m.part(part, (pivot[0] * k, *pivot[1:]))
        for cells, scale, f in blocks: m.grid(part, cells, scale, g @ f)


# ---- the safe: a big box with a gold brim in front and a dark hole behind each door
c = 1.92; m.part("Shell", (0, -2.2, 3.4))
def skin(i, j, k): return "Rim" if j == 3 else "BrownDeep" if k == 0 or i in (0, 3) and k < 2 and j in (1, 2) else "BrownLight" if k == 2 and j == 1 else "Brown"
m.grid("Shell", {(i, j, k): skin(i, j, k) for i in range(4) for j in range(4) for k in range(3) if not (k == 2 and i in (0, 3) and j in (0, 3))}, (c, 2.02, c), Matrix.Translation((-2 * c, -6.85, 2.95)))
m.part("Handle", (0, -2.8, 8.6)); m.grid("Handle", {(0, j, k): "GoldLight" if k else "Gold" for j in range(3) for k in range(2) if k or j != 1}, (.8, 1., .75), Matrix.Translation((-.4, -4.3, 8.65)))

# ---- doors, dials and treasure. In this frame, Z points out of the side of the safe
F = Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))).to_4x4(); F.translation = (2 * c + .02, DOOR[1], DOOR[2])
at = lambda x, y, z, turn=0: F @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation((x, y, z))
def block(w, h, thick, color, low, turn=0): return {(0, 0, 0): color}, (w, h, thick), at(-w / 2, -h / 2, low, turn)
both("Door", (DOOR[0], DOOR[1] - R_DOOR + .1, DOOR[2]), [block(5.1, 3.1, .42, "Plate", 0), block(3.1, 5.1, .45, "Plate", 0), *(block(.7, .7, .2, "Bolt", .36, q)[:2] + (at(0, 0, 0, q) @ Matrix.Translation((-.35, 1.78, .36)),) for q in (45, 135, 225, 315))])
both("Dial", DOOR, [block(3.9, 2.4, .2, "Dial", .36), block(2.4, 3.9, .22, "Dial", .36), block(.36, 3.4, .12, "Digit", .52), block(3.4, .36, .1, "Digit", .52), block(1.25, 1.25, .5, "Gold", .5, 45)])
both("Treasure", (2.5, *DOOR[1:]), [({(i, j, 0): COIN for j, row in enumerate([("GoldDeep", "Gold", "GoldLight"), ("Cyan", "Red")]) for i, COIN in enumerate(row)}, (1.2, 1.2, .95), at(-1.8, -1.5, -1.05))])

# ---- body and head
m.part("Torso", (0, -2, 3)); m.grid("Torso", {(i, j, 0): "RedDeep" for i in (0, 1) for j in (0, 1)}, (2.3, 3.2, 1.6), Matrix.Translation((-2.3, -5.4, 1.45)))
h = 1.16; m.part("Head", (0, .9, 4.4)); front = 3.
m.grid("Head", {(i, j, k): "Brown" if k == 2 else "Ink" if k == 1 and j == 1 else "RedDeep" for i in range(3) for j in (1,) for k in range(3)}, (h, 1.9, h), Matrix.Translation((-1.5 * h, front - 3.8, 2.7)))
m.grid("Head", {(0, 0, 0): "Red"}, (1.3, .8, 1.5), Matrix.Translation((-.65, front - .1, 2.45)))                                      # muzzle
for g in (Matrix.Identity(4), MIRROR):
    m.grid("Head", {(0, 0, 0): "Cyan"}, (.95, .3, .5), g @ frame((.35, front - .14, 3.95), (1, 0, .35), (0, 1, 0)))
    m.grid("Head", {(0, 0, 0): "BrownLight"}, (2., 1., .5), g @ frame((.0, front - .55, 5.12), (1, 0, .38), (0, 1, 0)) @ Matrix.Translation((0, 0, -.5)))
both("Whisker", (.6, 1.9, 5.8), [bar((.65, 1.9, 5.8), (1.15, 2.9, 7.5), .6, 2, ("RedDeep", "Red"))])

# ---- legs: a thick thigh, and a shin with a pale point
for n, (hip, knee, ankle, toe) in enumerate(LEGS):
    K = Vector(ankle) + Vector((0, 0, .7)); T = Vector(toe); T.z = 0
    both(f"%sLeg{n + 1}", hip, [bar(Vector(hip).lerp(K, .1), K, 1.3, 1, "RedDeep")])
    both(f"%sShin{n + 1}", ankle, [({(0, 0, 1): "Red", (0, 0, 0): "Tip"}, (1.05, 1.05, 1.3), Matrix.Translation((T.x - .75, T.y - .52, 0)))])

# ---- claws: a brown arm with a gold band, and a key in its grip
A, WRIST = Vector((1.8, 1.5, 3.2)), Vector((3.05, 3.8, 3.05)); axis = (WRIST - A).normalized()
both("Claw", A, [bar(A, WRIST, 1.9, 3, ("BrownDeep", "Gold", "Brown"))])
key = drawn_flat(["ggg....", "l.lllll", "ggg.g.."], {"g": "Gold", "l": "GoldLight"}); g = .74
both("Key", WRIST - KEY * .15, [(key, (g, g, .62), frame(WRIST - KEY * .3, KEY, (-.5, 0, .87)) @ Matrix.Translation((0, -g / 2, -.31)))])
