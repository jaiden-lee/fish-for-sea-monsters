"""Sunforge, a volcano mantis shrimp with two hammer fists. Sheet 09-Secret-and-Forgotten/76-78-Secret.png, row 3."""
S = 57
Y = lambda px: (870 - px) / S            # pixels of the side view at triple size, to studs
Z = lambda py: (560 - py) / S
# the back plates: front edge, back edge, and the part they ride on
PLATES = [(872, 1035, "Chassis"), (1035, 1195, "Chassis"), (1195, 1345, "Chassis"), (1345, 1475, "Abdomen"), (1475, 1590, "Abdomen")]


def KIND(r):
    """A stiff armored front and a tail end that curls. Legs paddle in a wave, feelers trail and each eye looks around on its own.
    Once per loop comes the forge strike: both fists rise high over the head and hold, then the right one slams down, then the left, and the whole
    front dips on each hit. The hits roll down the back as the plates lift off the lava, one after the other, and the tail fan spreads wide."""
    X, Y, Z, path, hinge, limb, pair, feather = (r[k] for k in ("X", "Y", "Z", "path", "hinge", "limb", "pair", "feather")); B = 5
    HITS = {"Right": 2.72, "Left": 3.24}
    brace = path(B, (.7, 0), (1.9, 1), (2.5, 1), (2.74, -1), (2.96, -.35), (3.26, -1.25), (3.6, .15), (4.1, 0))
    jolt = path(B, (2.74, 0), (2.88, .4), (3.08, .2), (3.24, .25), (3.44, 1), (3.9, .95), (4.5, 0))
    flare = path(B, (.3, 0), (2.4, -.25), (3.4, -.1), (4.0, 1), (4.45, 1), (5.0, .1))
    one = lambda part, name, parent, facing, moves: dict(part=part, shape="hinge", facing=facing, wave=math.sin, bones=[dict(name=name, parent=parent, moves=moves)])
    fins = [one("Torso", "Chassis", "Body", Y, [(X, 6.5, 0, brace), (X, 1.2, 0)]), hinge("Abdomen", "Chassis", -Y, [(X, 4, .9), (X, 5, .5, brace)]), hinge("Tail", "Abdomen", -Y, [(X, 7, 1.7)]),
            one("Head", "Face", "Chassis", Y, [(X, 6, .2, brace), (X, 2, .5), (Z, 2.5, 1)])]
    for side, k in (("Right", 1), ("Left", -1)):
        h = HITS[side]; swing = path(B, (.7, 0), (1.85, .98), (h - .4, 1), (h - .23, 1.06), (h, -.14), (h + .16, -.03), (h + .32, -.09), (h + 1.0, 0)); out = path(B, (.5, 0), (1.35, 1), (h - .14, 1), (h + .12, .1), (h + .5, 0)); idle = 0 if k > 0 else 1.3
        fins += [hinge(side + "Arm", "Chassis", Y, [(Z, -14 * k, 0, out), (X, 92, 0, swing), (X, 3, .3 + idle)]), hinge(side + "Forearm", side + "Arm", Y, [(Z, -27 * k, 0, out), (X, 18, 0, swing), (X, 4, .9 + idle), (Z, 3 * k, idle)], slides=[(Y, 1.1, 0, swing)]),
                 hinge(side + "Fist", side + "Forearm", Y, [(Z, 27 * k, 0, out), (X, -82, 0, swing), (X, 4, 1.6 + idle)], slides=[(Y, .6, 0, swing)])]
        for i in range(3):
            n = f"{side}Leg{i + 1}"; p = (2 - i) * 1.25 + (0 if k > 0 else math.pi); up = lambda x: feather(x + 2.9)
            fins.append(dict(part=n, shape="limb", facing=-Z, wave=math.sin, bones=[dict(name=n + "1", parent="Body", moves=[(X, 15, p), (Y, -13 * k, p, up)]), dict(name=n + "2", parent=n + "1", moves=[(X, 11, p + .7), (Y, 11 * k, p + .3, up)])]))
    fins += [hinge(f"Plate{i + 1}", q[2], -Y, [(X, -30, .8 * i, jolt), (X, -2, .7 * i, feather)], slides=[(Z, .75, .8 * i, jolt)]) for i, q in enumerate(PLATES)]
    look = {"Right": path(B, (.2, 0), (.5, 1), (1.3, 1), (1.6, -.6), (2.4, -.6), (2.7, .2), (3.6, .2), (3.9, -1), (4.6, -1)), "Left": path(B, (.6, 0), (.9, -1), (1.9, -.8), (2.2, .5), (3.0, .5), (3.3, 0), (4.2, .9), (4.7, .9))}
    tip = {"Right": path(B, (.4, 0), (.8, .8), (1.8, -.7), (2.6, 1), (3.4, 0), (4.4, -.6)), "Left": path(B, (.2, .5), (1.2, -.8), (2.0, .6), (2.8, 1), (3.7, -.7), (4.5, .3))}
    fins += [hinge(side + "Eye", "Face", Z, [(Z, 20, 0, look[side]), (X, 12, 0, tip[side])]) for side in ("Right", "Left")]
    fins += [*pair(hinge, "Mandible", "Face", -Z, [(Y, -10, 0, feather), (X, 5, 1)]),
             *[dict(part=side + "Feeler", shape="limb", facing=Z, wave=math.sin, bones=[dict(name=f"{side}Feeler{j + 1}", parent=f"{side}Feeler{j}" if j else "Face", moves=[
                 (X, 3 + 3 * j, .3 + .8 * j + late), (Y, k * (4 + 3 * j), 1.3 + .8 * j + late), (X, -6 - 3 * j, .5 + .5 * j, brace)]) for j in range(4)]) for side, k, late in (("Right", 1, 0), ("Left", -1, .5))],
             *pair(limb, "Whisker", "Face", Y, [(X, 7, 5, .8), (Z, 6, 5, 0)], bones=3, lag=.8),
             *pair(hinge, "FanA", "Tail", -Y, [(Z, 20, .1, flare), (X, 5, 1.8)]), *pair(hinge, "FanB", "Tail", -Y, [(Z, 40, .3, flare), (X, 7, 2.3), (Y, 12, .3, flare)])]
    return dict(spine=["Head", "Body"], beats=B, wave=0, turn=(0, 0, 0), lobes=None, seconds=1.4, bob=.14, roll=2, fins=fins,
        rise=(.8, 0, path(B, (.7, .5), (2.0, 1), (2.5, 1), (2.76, .1), (2.96, .4), (3.28, 0), (3.8, .6), (4.3, .5))))


m = StudModel("Sunforge", [("Night", "2B2138", True), ("Plum", "493459", True), ("PlumLight", "6A4B7C", True), ("Crimson", "A9203A", True), ("Red", "D8483F", True), ("Salmon", "EE6A50", True), ("Orange", "FF7A18", True),
    ("Yellow", "FFC90F", True), ("Lava", "FFE04A", True), ("Panel", "B02A1C", False), ("Anvil", "FFD61F", False), ("EyeRim", "F0521E", False), ("EyeGlow", "FFCF14", False), ("EyeHot", "FFF8B8", False)], OUT)
I4 = Matrix.Identity(4)


def bar(a, b, wide, n, color, deep=None, side=None):
    """A row of n blocks from a to b, with its frame. color: one name, or one per block. side: the way its width goes. deep: its thickness."""
    a, b = Vector(a), Vector(b); d = b - a; deep = deep or wide; side = Vector(side) if side else d.cross(Vector((0, 0, 1)) if abs(d.normalized().z) < .8 else Vector((0, 1, 0)))
    return {(i, 0, 0): color if isinstance(color, str) else color[i] for i in range(n)}, (d.length / n, wide, deep), frame(a, d, side) @ Matrix.Translation((0, -wide / 2, -deep / 2))


def on(table, v):                         # read a value between two entries of a table
    return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])


# ---- the line of the back, highest just behind the head, and half the width of the armor
ARCH = [(560, 318), (640, 272), (740, 226), (850, 204), (980, 206), (1100, 226), (1220, 262), (1345, 320), (1475, 402), (1590, 492), (1660, 550)]
WIDE = [(560, 1.5), (640, 2.5), (740, 3.2), (850, 3.6), (1050, 3.7), (1200, 3.4), (1345, 3.0), (1475, 2.5), (1590, 2.0), (1660, 1.6)]
def box(part, size, color, f): m.grid(part, {(0, 0, 0): color}, size, f @ Matrix.Translation([-x / 2 for x in size]))
def spike(part, at, out, wide, long, color):
    """One block that stands on its corner, half sunk in, so it ends in a sharp point. On both sides if it is off the middle."""
    f = Matrix.Translation(at) @ Vector((0, 0, 1)).rotation_difference(Vector(out)).to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, long / wide, 1)) @ Vector((1, 1, 1)).rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4()
    for g in (I4, MIRROR) if at[0] else (I4,): box(part, (wide,) * 3, color, g @ f)


def shell(part, front, back, lift, colors, drop=3.4, thick=.7):
    """One armor plate: a flat top and two slanted sides. It leans up toward its back edge, so the lava shows under it."""
    a, b = Vector((0, Y(front), Z(on(ARCH, front)))), Vector((0, Y(back), Z(on(ARCH, back)) + lift)); L = (b - a).length; w = on(WIDE, back); f = frame(a, b - a, (1, 0, 0)); t = .42 * w
    m.grid(part, {(0, 0, 0): colors[0]}, (L, 2 * t, thick), f @ Matrix.Translation((0, -t, -thick)))
    slope = Vector((0, w - t + .25, -drop)); s = f @ frame((0, t - .12, -.02), (1, 0, 0), slope)
    for g in (I4, MIRROR): m.grid(part, {(0, i, 0): colors[1 + i] for i in (0, 1)}, (L, slope.length / 2, thick), g @ s @ Matrix.Translation((0, 0, -thick)))
    return f, L, w


# ---- core: glowing lava that shows between and under the plates, and a dark belly in segments
m.part("Torso", (0, Y(1300), Z(560))); m.part("Abdomen", (0, Y(1345), Z(500)))
for n, (a, b, base) in enumerate(PLATES):
    part = "Torso" if base == "Chassis" else "Abdomen"; mid = (a + b) / 2; w, top, l = on(WIDE, mid), Z(on(ARCH, mid)), (b - a) / S; d = (3.9, 3.8, 3.5, 2.6, 1.9)[n]
    box(part, (1.9 * w, l + .3, 1.5), "Orange", Matrix.Translation((0, Y(mid), top - d))); box(part, (.95 * w, l + .2, d - .9), "Yellow", Matrix.Translation((0, Y(mid), top - (.3 if n else .85) - (d - .9) / 2)))
    box(part, (1.72 * w, l - .12 * (n % 2), 2.6 if n < 3 else 1.7), "Night" if n % 2 else "Plum", Matrix.Translation((0, Y(mid), top - d - (1.6 if n < 3 else 1.1))))
m.grid("Torso", {(i, 0, k): "Night" if k else "Plum" for i in (0, 1) for k in (0, 1)}, (2.5, 4.4, 2.1), Matrix.Translation((-2.5, -.2, -.9)))      # the chest
for z in (1.6, .1):                                                       # two burning chevrons on it
    for g in (I4, MIRROR): cells, scale, f = bar((-.15, 4.2, z - .9), (1.7, 4.2, z + .35), .55, 1, "Yellow", .3, (0, 0, 1)); m.grid("Torso", cells, scale, g @ f)

# ---- armor: a hood over the shoulders, then five plates with hooked tips that ride on the lava
shell("Torso", 600, 880, .25, ("Plum", "Night", "Plum"), 3.3); spike("Torso", (3.3, .4, 2.6), (.5, -.8, -.25), 1.2, 2.1, "PlumLight")
for n, (a, b, _) in enumerate(PLATES):
    p = f"Plate{n + 1}"; m.part(p, (0, Y(a), Z(on(ARCH, a)) - .6)); k = (1, 1, .95, .8, .65)[n]
    f, L, w = shell(p, a + 14, b - 26, (1.3, 1.3, 1.15, .8, .5)[n], (("PlumLight", "Plum", "Night"), ("Plum", "PlumLight", "Plum"))[n % 2], (2.9, 2.8, 2.5, 1.8, 1.2)[n])
    spike(p, f @ Vector((L - .15, 0, -.45)), (0, -.75, .7), 1.6 * k, 2.9 * k, "PlumLight" if n % 2 == 0 else "Plum")
    m.grid(p, {(0, 0, 0): "Yellow"}, (L * .6, .42, .2), f @ Matrix.Translation((.1, -.21, -.08)))                       # a glowing crack
    spike(p, f @ Vector((L - .15, .82 * w, -1.5 * k)), (.55, -.85, .3), 1.3 * k, 2.2 * k, "Plum" if n % 2 == 0 else "PlumLight")

# ---- head: a dark pointed shield, a burning beak and big slanted eyes that turn on their own
c = 1.32; m.part("Head", (0, Y(620), Z(385)))
m.grid("Head", slices([("010", ["Plum"] * 3), ("131", ["PlumLight", "Plum", "Night"]), ("131", ["PlumLight", "Plum", "Night"]), ("333", ["Plum", "Plum", "Night"])], {q: q for q in ("Plum", "PlumLight", "Night")}), (c, c, c), at_middle(c, 8.7, 1.35))
both_sides(m, "Mandible", (.55, Y(465), Z(410)), *bar((.75, 7.2, 2.5), (.45, 8.5, .1), .8, 2, ("Red", "Orange")))
spike("Head", (1.9, 5.6, 1.7), (.25, .3, -1), 1., 1.7, "Red")
at = Vector((2.2, Y(515), Z(322))); f = frame(at, (-.55, .8, .32), (.2, -.12, 1)); m.part("RightEye", at); m.part("LeftEye", (-at.x, at.y, at.z))
for wide, tall, low, deep, color in ((2.6, 1.9, -1.1, 1.7, "EyeRim"), (2., 1.2, .5, .25, "EyeGlow"), (.6, .6, .7, .16, "EyeHot")):
    for part, g in (("RightEye", I4), ("LeftEye", MIRROR)): m.grid(part, {(0, 0, 0): color}, (wide, tall, deep), g @ f @ Matrix.Translation((-wide / 2 - (.25 if wide < 1 else 0), -tall / 2, low)))
for part, g in (("RightEye", I4), ("LeftEye", MIRROR)): m.grid(part, {(0, 0, 0): "Night"}, (2.7, .45, 1.7), g @ f @ Matrix.Translation((-1.35, .62, -.75)))        # heavy brows


def line(name, pivot, points, wide, colors):
    """A bent line of straight pieces that get thinner, for feelers and legs."""
    P = [Vector(p) for p in points]
    for part, g in (("Right" + name, I4), ("Left" + name, MIRROR)):
        m.part(part, (pivot[0] * (1 if g is I4 else -1), *pivot[1:]))
        for n, (a, b) in enumerate(zip(P, P[1:])): w = wide * (1 - .17 * n); d = (b - a).normalized() * w * .3; cells, scale, f = bar(a - d, b + d, w, 1, colors[n]); m.grid(part, cells, scale, g @ f)


line("Feeler", (.8, 5.7, 4.6), [(.8, 5.7, 4.5), (1.6, 4.9, 7.0), (2.9, 2.9, 8.9), (4.6, -.1, 10.), (6.8, -3.6, 9.6)], .66, ("Crimson", "Red", "Orange", "Yellow"))
line("Whisker", (.6, 6.9, 4.4), [(.6, 6.9, 4.4), (1.9, 7.6, 6.2), (3.7, 7.7, 7.), (5.5, 7.3, 6.3)], .5, ("Crimson", "Orange", "Yellow"))

# ---- arms and hammer fists
SHOULDER, ELBOW, WRIST = Vector((2.6, 2.6, 1.9)), Vector((5.4, 1.5, .5)), Vector((4.9, 4.9, -1.3))
d = (WRIST - ELBOW).normalized(); both_sides(m, "Arm", SHOULDER, *bar(SHOULDER, ELBOW, 1.7, 2, ("Red", "Salmon"))); both_sides(m, "Forearm", ELBOW, *bar(ELBOW - d * .85, WRIST, 1.9, 2, ("Salmon", "Crimson")))
a = math.radians(20); OUTWARD = Vector((math.sin(a), math.cos(a), -.12)).normalized(); side_ = OUTWARD.cross(Vector((0, 0, 1))).normalized(); f = Matrix((side_, side_.cross(OUTWARD), OUTWARD)).transposed().to_4x4()
f.translation = WRIST; e = 1.5          # fist space: x to the side, y up, z out of the face
ROUND = [(i, j) for i in range(-2, 2) for j in range(-2, 2) if not (i in (-2, 1) and j in (-2, 1))]
fist = {(i, j, k): "PlumLight" if j == 1 else "Yellow" if k and j == -2 else "Orange" if k else "Plum" if j == 0 else "Night" for i, j in ROUND for k in (0, 1)}
both_sides(m, "Fist", WRIST, fist, (e, e, 1.9), f @ Matrix.Translation((0, 0, .6)))
for part, g in (("RightFist", I4), ("LeftFist", MIRROR)):                    # a dark cuff, and a red face with an anvil on it
    for wide, tall, low, z, deep, color in ((3.2, 3.2, -1.6, -.4, 1.1, "Night"), (4.7, 2.4, -1.2, 4.3, .2, "Panel"), (2.4, 4.7, -2.35, 4.3, .19, "Panel"), (3.5, .7, .5, 4.4, .3, "Anvil"), (1.1, .95, -.4, 4.4, .28, "Anvil"), (1.9, .5, -.85, 4.4, .3, "Anvil")):
        m.grid(part, {(0, 0, 0): color}, (wide, tall, deep), g @ f @ Matrix.Translation((-wide / 2, low, z)))

# ---- walking legs: a hot thigh, a dark shin and a red point
for n, (y, back) in enumerate(((-1.3, .3), (-3.9, -.6), (-6.5, -1.5))):
    line(f"Leg{n + 1}", (2.3, y, .6), [(2.2, y, .7), (4.6, y + back * .4, .1), (5.4, y + back, -2.4), (5.0, y + back * 1.5, -4.7)], 1.25, ("Salmon", "Plum", "Red"))

# ---- tail: a dark root and a wide fan of five burning blades
DOWN = -.62; m.part("Tail", (0, Y(1560), Z(535))); box("Tail", (3.2, 2.2, 1.5), "Plum", Matrix.Translation((0, Y(1600), .3)))
def blade(at, out, long, wide): d = Vector((out, -1, DOWN)).normalized(); return bar(at, Vector(at) + d * long, wide, 3, ("Crimson", "Orange", "Yellow"), .6, (1, out, 0))
m.grid("Tail", *blade((0, Y(1610), 0), 0, 5., 2.5))
for name, x, out, long in (("FanA", .8, .62, 4.9), ("FanB", 1.2, 1.5, 4.5)): both_sides(m, name, (x, Y(1605), Z(562)), *blade((x, Y(1605), -.1 if name == "FanA" else -.25), out, long, 2.2))
