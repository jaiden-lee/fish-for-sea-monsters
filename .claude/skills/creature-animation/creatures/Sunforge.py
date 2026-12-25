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


m = StudModel("Sunforge", [("Night", "2B2138", True), ("Plum", "493459", True), ("PlumLight", "6A4B7C", True), ("Wine", "74223F", True), ("Crimson", "A9203A", True), ("Red", "D8483F", True), ("Salmon", "EE6A50", True), ("Orange", "FF7A18", True),
    ("Yellow", "FFC90F", True), ("Lava", "FFE04A", True), ("Panel", "B02A1C", False), ("Anvil", "FFD61F", False), ("EyeRim", "F0521E", False), ("EyeGlow", "FFCF14", False), ("EyeHot", "FFF8B8", False)], OUT)
I4 = Matrix.Identity(4)


def bar(a, b, wide, n, color, deep=None, side=None):
    """A row of n blocks from a to b, with its frame. color: one name, or one per block. side: the way its width goes. deep: its thickness."""
    a, b = Vector(a), Vector(b); d = b - a; deep = deep or wide; side = Vector(side) if side else d.cross(Vector((0, 0, 1)) if abs(d.normalized().z) < .8 else Vector((0, 1, 0)))
    return {(i, 0, 0): color if isinstance(color, str) else color[i] for i in range(n)}, (d.length / n, wide, deep), frame(a, d, side) @ Matrix.Translation((0, -wide / 2, -deep / 2))


def on(table, v):                         # read a value between two entries of a table
    return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])


# ---- core: solid lava, with dark plates below. ARCH is the line of the back, highest just behind the head
ARCH = [(560, 318), (640, 272), (740, 226), (850, 204), (980, 206), (1100, 226), (1220, 262), (1345, 320), (1475, 402), (1590, 492), (1660, 550)]
WIDE = [(560, 1.3), (640, 2.3), (740, 3.1), (850, 3.5), (1050, 3.5), (1200, 3.25), (1345, 2.8), (1475, 2.3), (1590, 1.8), (1660, 1.4)]     # half the width of the armor
m.part("Torso", (0, Y(1300), Z(560))); m.part("Abdomen", (0, Y(1345), Z(500)))
w, l, h = 1.75, 2.45, 3.1; y0 = 3.9
m.grid("Torso", {(i, -1 - j, k): ("Night", "Orange" if j % 2 and i else "Lava" if j else "Plum")[k] for i in (-1, 0, 1) for j in range(5) for k in range(2) if not (j == 4 and k and i)}, (w, l, h), Matrix.Translation((-w / 2, y0, -1.2)))
m.grid("Torso", {(0, 0, 0): "Yellow"}, (1.5, .5, 1.5), Matrix.Translation((0, y0 + .05, -.4)) @ Matrix.Rotation(math.radians(45), 4, "Y") @ Matrix.Translation((-.75, -.25, -.75)))      # the glow on its chest
m.grid("Abdomen", {(i, -1 - j, k): "Lava" if k or j else "Night" for i in (-1, 0, 1) for j in range(2) for k in range(2) if not (j and k)}, (1.35, 2.6, 2.1), Matrix.Translation((-.675, Y(1345) + .5, -1.)))


def shell(part, front, back, lift, colors, drop=1.6, sink=0.):
    """One armor plate: an arch of five blocks over the back. It leans up toward its back edge, so the lava shows under it."""
    a, b = Vector((0, Y(front), Z(on(ARCH, front)) + .1)), Vector((0, Y(back), Z(on(ARCH, back)) + lift)); q = 2 * (on(WIDE, back) + .55) / 3
    m.grid(part, {(0, i, k): colors[0] if k and not i else colors[1] if k else colors[2] for i in (-1, 0, 1) for k in (0, 1) if k or i and drop > 1.2}, ((b - a).length, q, drop), frame(a, b - a, (1, 0, 0)) @ Matrix.Translation((0, -q / 2, -1.75 * drop - sink)))


# ---- armor: a hood over the shoulders, then five plates that ride on the lava
shell("Torso", 610, 862, .5, ("PlumLight", "Plum", "Plum"), 1.7)
for n, (a, b, _) in enumerate(PLATES):
    m.part(f"Plate{n + 1}", (0, Y(a), Z(on(ARCH, a)) - .6)); shell(f"Plate{n + 1}", a + 22, b - 22, 1. if n < 3 else .25, (("PlumLight", "Plum", "Night"), ("Plum", "PlumLight", "Plum"))[n % 2], (1.6, 1.5, 1.4, 1.2, 1.1)[n], (0, 0, 0, .15, .8)[n])

# ---- head: a dark pointed shield, small red jaws and big glowing eyes that turn on their own
c = 1.45; m.part("Head", (0, Y(620), Z(385)))
m.grid("Head", slices([("01", ["Plum", "Crimson"]), ("13", ["PlumLight", "Night"]), ("33", ["Plum", "Night"])], {q: q for q in ("Plum", "Crimson", "PlumLight", "Night")}), (c, c, c), at_middle(c, 8.3, 2.2))
both_sides(m, "Mandible", (.55, Y(465), Z(410)), *bar((.75, 7.0, 2.7), (.55, 7.9, .9), .75, 1, "Red"))
at = Vector((2.35, Y(515), Z(322))); f = frame(at, (-.6, .8, 0), (0, 0, 1)); m.part("RightEye", at); m.part("LeftEye", (-at.x, at.y, at.z))
for size, low, deep, color in ((2.1, -1.1, 1.7, "EyeRim"), (1.5, .5, .25, "EyeGlow"), (.62, .7, .16, "EyeHot")):
    for part, g in (("RightEye", I4), ("LeftEye", MIRROR)): m.grid(part, {(0, 0, 0): color}, (size, size, deep), g @ f @ Matrix.Translation((-size / 2 + (.2 if size < 1 else 0), -size / 2 + (.2 if size < 1 else 0), low)))


def line(name, pivot, points, wide, colors):
    """A bent line of straight pieces, for feelers and legs."""
    P = [Vector(p) for p in points]
    for part, g in (("Right" + name, I4), ("Left" + name, MIRROR)):
        m.part(part, (pivot[0] * (1 if g is I4 else -1), *pivot[1:]))
        for n, (a, b) in enumerate(zip(P, P[1:])): d = (b - a).normalized() * wide * .3; cells, scale, f = bar(a - d, b + d, wide, 1, colors[n]); m.grid(part, cells, scale, g @ f)


line("Feeler", (.9, Y(565), Z(305)), [(.9, 5.6, 4.6), (2.3, 4.2, 7.0), (3.9, .9, 8.5), (5.4, -2.6, 8.0)], .62, ("Crimson", "Orange", "Yellow"))

# ---- arms and hammer fists
SHOULDER, ELBOW, WRIST = (2.2, Y(715), Z(430)), (4.6, Y(765), Z(545)), (4.2, Y(590), Z(655))
both_sides(m, "Arm", SHOULDER, *bar(SHOULDER, ELBOW, 1.75, 1, "Salmon")); d = (Vector(WRIST) - Vector(ELBOW)).normalized()
both_sides(m, "Forearm", ELBOW, *bar(Vector(ELBOW) - d * .85, WRIST, 1.8, 1, "Crimson"))
OUTWARD = Vector((math.sin(math.radians(26)), math.cos(math.radians(26)), -.12)).normalized(); side_ = OUTWARD.cross(Vector((0, 0, 1))).normalized(); f = Matrix((side_, side_.cross(OUTWARD), OUTWARD)).transposed().to_4x4()
f.translation = Vector(WRIST); e = 2.25
fist = {(i, j, k): ("Night" if j < 0 else "PlumLight") if k == 0 else "Yellow" if j < 0 else "Orange" for i in (-1, 0) for j in (-1, 0) for k in (0, 1)}
both_sides(m, "Fist", WRIST, fist, (e, e, 2.1), f @ Matrix.Translation((0, 0, -.1)))
for part, g in (("RightFist", I4), ("LeftFist", MIRROR)):                    # a red face with an anvil on it
    for wide, tall, low, z, deep, color in ((3.6, 3.6, -1.8, 4.0, .16, "Panel"), (3.1, .8, .4, 4.1, .2, "Anvil"), (1.7, .6, -.18, 4.1, .19, "Anvil"), (.9, .8, -.8, 4.1, .18, "Anvil"), (2., .5, -1.3, 4.1, .2, "Anvil")): m.grid(part, {(0, 0, 0): color}, (wide, tall, deep), g @ f @ Matrix.Translation((-wide / 2, low, z)))

# ---- walking legs: a hot thigh and a dark shin that ends in a red point
for n, (y, back) in enumerate(((-1.4, .2), (-3.9, -.6), (-6.3, -1.3))):
    line(f"Leg{n + 1}", (1.8, y, .7), [(1.9, y, .8), (3.8, y + back * .6, -1.2), (4.2, y + back, -4.4)], 1.15, ("Salmon", "Plum"))

# ---- tail: a dark root and a fan of five burning blades
DOWN = -.8; m.part("Tail", (0, Y(1560), Z(535))); m.grid("Tail", {(0, 0, 0): "Plum"}, (3., 2.2, 1.7), Matrix.Translation((-1.5, Y(1650), Z(560) - .75)))
def blade(at, out, long, wide): d = Vector((out, -1, DOWN)).normalized(); return bar(at, Vector(at) + d * long, wide, 2, ("Crimson", "Yellow"), .55, (1, out, 0))
m.grid("Tail", *blade((0, Y(1610), Z(560)), 0, 5.2, 2.3))
for name, x, out, long in (("FanA", .8, .5, 4.9), ("FanB", 1.2, 1.15, 4.3)): both_sides(m, name, (x, Y(1605), Z(562)), *blade((x, Y(1605), Z(566 if name == "FanA" else 574)), out, long, 2.1))
