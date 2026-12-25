"""Ripper, a purple sea scorpion with pincers, oar legs and a spade tail. Sheet 05-The-Abyss-800m/43-45.png, row 1."""
LEGS = [(272, .45), (314, .02), (362, -.42), (410, -.98)]            # where each oar starts along the side view, and how far it leans forward
LEAN = [Vector((.8, y, -.72)).normalized() for _, y in LEGS]
CLAW_UP = Vector((.85, -.15, -.43))                                 # the big half of each claw is outside and below
CLAW_ALONG = Vector((-.15, .8, -.53)).normalized()
CLAW_TURN = CLAW_ALONG.cross(CLAW_UP).normalized()
def KIND(r):
    """A lobster whose legs row like oars. The stroke runs from the back pair to the front pair, and each blade turns edge-on to come back."""
    X, Y, Z = r["X"], r["Y"], r["Z"]; fins = []
    for side, m, late in (("Right", 1, 0), ("Left", -1, .35)):
        A = lambda v: Vector((v[0], m * v[1], m * v[2]))              # the same turn on the other side of the body
        F = lambda v: Vector((m * v[0], v[1], v[2]))
        for i, d in enumerate(LEAN):
            leg = r["limb"](f"{side}Leg{i + 1}", "Body" if i < 2 else "Spine1", F(X), [(A(Z), 11, 4, 0), (A(Y), 5, 3, 1.4), (A(d), 0, 22, 1.5)], bones=2, lag=.6, delay=(3 - i) * .75 + late)
            leg["wave"] = r["stroke"]; fins.append(leg)
        fins += [r["limb"](side + "Claw", "Body", Y, [(A(X), 4, 3, .6), (A(Z), 5, 4, 0)], bones=2, delay=late), r["hinge"](side + "Pincer", side + "Claw2", Y, [(A(CLAW_TURN), 15, .5 + late, r["feather"])])]
    return dict(spine=["Head", "Body", "Spine1", "Tail", "TailTip"], axis=X, wave=.55, turn=(1.5, 3, 17), lobes=None, seconds=1.7, bob=.12, roll=2, fins=fins)


m = StudModel("Ripper", [("Purple", "9A50CE", True), ("PurpleLight", "B06AE2", True), ("PurpleDeep", "7D3BAC", True), ("Violet", "5B2F84", True), ("VioletDeep", "452368", True), ("Pink", "D835B0", True), ("PinkDeep", "AE2790", True),
    ("Cyan", "2FEFFA", True), ("Dark", "1C0F33", False), ("Glow", "2FEFFA", False), ("Teal", "118CA6", False), ("White", "E9FFFF", False), ("Fang", "F29BDD", False)], OUT)
c = .36; s = (c, c, c); S = 38
Y = lambda px: (345 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (265 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
def on(table, v):                         # read a value between two entries of a table
    return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])
def slab(poly, c, color, half):
    """A flat shape that gets thicker in steps toward its middle, on both faces. color: (along, up) -> name."""
    r = [range(math.floor(min(p[k] for p in poly) / c), math.ceil(max(p[k] for p in poly) / c)) for k in (0, 1)]
    on = {(i, j) for i in r[0] for j in r[1] if in_polygon(((i + .5) * c, (j + .5) * c), poly)}; layer, cells = on, {}
    for h in range(half):
        for i, j in layer:
            for k in (-1 - h, h): cells[i, j, k] = color((i + .5) * c, (j + .5) * c) if callable(color) else color
        layer = {(i, j) for i, j in layer if all((i + a, j + b) in layer for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    return cells

# ---- body: four overlapping plates on a pink belly. Each plate is widest at its back edge
PLATES = [(243, 312), (312, 380), (380, 435), (435, 484)]
TOP = [(243, 204), (285, 198), (320, 200), (373, 209), (416, 220), (457, 231), (484, 238)]
WIDE = [(243, 1.85), (285, 2.05), (330, 2.0), (373, 1.75), (416, 1.45), (457, 1.1), (484, .85)]
SKIRT = [(243, 262), (373, 264), (416, 266), (484, 266)]             # the lower edge of the plates
def plate(px): return next((i for i, (a, b) in enumerate(PLATES) if px < b), 3)
def flare(px): a, b = PLATES[plate(px)]; return (px - a) / (b - a)
def shell(x, y, z):
    px = 345 - y * S; f = flare(px); low = Z(on(SKIRT, px) - (10 if f < .3 else 0)); top = Z(on(TOP, px)) + .3 * f; w = on(WIDE, px) - .3 + .5 * f
    return px < 484 and z >= low and (abs(x) / w) ** 3 + ((z - low) / (top - low)) ** 3 <= 1
def shell_skin(x, y, z):
    """Dark seams between the plates, and a glowing arrow head on each flank that points forward."""
    px = 345 - y * S; n = plate(px); col = math.ceil(Y(PLATES[n][0]) / c - .5) - 1 - math.floor(y / c); row = abs(math.floor(z / c) - ROW[n])
    if abs(x) > on(WIDE, px) * .68 and col in ARROWS[n].get(row, ()): return "Cyan"
    f = flare(px); return "Violet" if col < 1 and n else "PurpleDeep" if z < Z(250) else "PurpleLight" if f > .75 and abs(x) > .9 else "Purple"
ROW = [math.floor(Z(v) / c) for v in (230, 232, 238, 246)]             # the arrows: which blocks light up in each row, from the middle row out
ARROWS = [{0: (1, 2), 1: (2, 3), 2: (3, 4)}, {0: (1, 2), 1: (2, 3), 2: (3, 4)}, {0: (1, 2), 1: (2, 3)}, {0: (1,), 1: (2,)}]
torso = solid(shell, (-2.6, Y(484), Z(270)), (2.6, Y(243), Z(170)), c, shell_skin)
def belly_skin(x, y, z):
    n = math.floor((y - Y(243)) / c) % 4; return "VioletDeep" if n == 3 else "PinkDeep" if z < Z(292) else "Pink"
belly = hull([(Y(a), Z(b), Z(235), w) for a, b, w in [(232, 296, 1.3), (262, 308, 1.6), (330, 306, 1.6), (380, 300, 1.35), (430, 290, 1.0), (484, 279, .72)]], c, belly_skin, power=3)
torso = {**belly, **torso}

# ---- head: a smooth hood over a dark jaw
HOOD = [(172, 268), (190, 246), (215, 222), (243, 200), (262, 196)]
def head_in(x, y, z):
    px = 345 - y * S; w = on([(172, .75), (190, 1.15), (215, 1.5), (243, 1.85), (262, 1.95)], px); top = Z(on(HOOD, px)); low = Z(on([(172, 280), (184, 288), (205, 304), (262, 306)], px)); h = (top - low) / 2
    return h > 0 and (abs(x) / w) ** 2.7 + (abs(z - low - h) / h) ** 2.7 <= 1
def head_skin(x, y, z):
    px = 345 - y * S
    if z < Z(278) and px < 190: return "Pink"
    a = math.floor(abs(x) / c)
    if a < 3 and math.floor(Y(208) / c) - math.floor(y / c) - a in (0, 1) and z > Z(on(HOOD, px)) - .75: return "Cyan"
    if z > Z(on([(172, 276), (200, 262), (225, 252), (262, 256)], px)): return "PurpleLight" if px > 240 else "Purple"
    return "Violet" if z > Z(290) else "VioletDeep"
head = solid(head_in, (-2.2, Y(262), Z(310)), (2.2, Y(170), Z(190)), c, head_skin)
torso = {b: v for b, v in torso.items() if b not in head}
m.part("Head", (0, Y(250), Z(262))); m.part("Torso", (0, 0, Z(262)))
EYEBALL = [". . D D D D . .", ". D D D D D D .", "D D T C C T D D", "D D C W W C D D", "D D C W W C D D", "D D T C C T D D", ". D D D D D D .", ". . D D D D . ."]
eyes(m, "Head", head, c, at=(1.35, Y(203), Z(267)), out=(.76, .64, .05), size=1.5, pattern=EYEBALL, colors={"D": "Dark", "C": "Glow", "T": "Teal"}, skin="Violet")
for sx in (-1, 1): spike(m, "Head", (sx * .5, Y(178), Z(282)), (0, .1, -1), .4, .8, "Fang", steps=3)
m.grid("Head", head, s); m.grid("Torso", torso, s)

# ---- a hooked blade on the back of each plate
BLADES = [(["......XX", "....XXXX", "...XXXX.", "..XXXXX.", ".XXXXXX.", "XXXXXX.."], 247, 208), ([".....XX", "...XXXX", "..XXXX.", ".XXXXX.", "XXXXX..", "XXXXX.."], 316, 214),
          (["....XX", "..XXXX", ".XXXX.", "XXXXX.", "XXXX.."], 384, 223), (["...XX", ".XXXX", "XXXX.", "XXX.."], 438, 236)]
for rows, px, py in BLADES:                # drawn from the front (left) to the back, sitting on the block row at py
    front, low = math.floor(Y(px) / c), math.floor(Z(py) / c); on_ = {(front - i, low + len(rows) - 1 - r) for r, row in enumerate(rows) for i, ch in enumerate(row) if ch == "X"}
    inner = {(j, k) for j, k in on_ if all((j + a, k + b) in on_ for a, b in ((1, 0), (-1, 0), (0, 1))) and k < low + 3}
    m.grid("Torso", {(i, j, k): "PurpleLight" for j, k in on_ for i in ((-2, -1, 0, 1) if (j, k) in inner else (-1, 0)) if (i, j, k) not in torso}, s)

# ---- tail: a pink ring, a dark stalk and a spade with four edges, so it's a spade from the side and from the top
SPADE = [(512, 0), (522, 14), (548, 52), (577, 70), (586, 54), (600, 32), (624, 8)]      # pixel, half height
GEM = [(534, 0), (572, 42), (582, 36), (604, 6), (605, 0)]
def tail_in(x, y, z):
    px = 345 - y * S; x, z = abs(x), abs(z - Z(261))
    if px < 508: return (x / .72) ** 2.6 + (z / .62) ** 2.6 <= 1
    r = on(SPADE, px) / S; core = on([(508, .58), (560, .42), (605, .4), (622, .3)], px)
    return max(x, z) < core or max(x, z) < r and min(x, z) < .37
def tail_skin(x, y, z):
    px = 345 - y * S; r = max(abs(x), abs(z - Z(261))) * S
    if px < 508: return "Pink" if z > Z(268) else "PinkDeep"
    if px > 550 and r < on(GEM, px): return "Cyan"
    return "Violet" if r < 14 and px < 560 else "Purple" if (z - Z(261)) * S > -14 else "PurpleDeep"
tail = {b: v for b, v in solid(tail_in, (-2, Y(622), -2), (2, Y(482), 2), c, tail_skin).items() if b not in torso}
m.part("Tail", (0, Y(486), Z(261))); m.grid("Tail", tail, s)

# ---- oar legs: a thin stem and a leaf-shaped blade, turned so it shows from the side and the front
b = .3
for n, ((px, _), d) in enumerate(zip(LEGS, LEAN), 1):
    at = Vector((1.35 if n < 4 else 1.1, Y(px), Z(286))); long = 4.4 if n < 4 else 4.0; f = frame(at, d, (-.45, 1, 0))
    stem = {(i, j, k): "Violet" if i > 1 else "VioletDeep" for i in range(-1, 7) for j in (-1, 0) for k in (-1, 0)}
    blade = slab([(1.4, -.3), (1.9, -.65), (2.5, -.95), (3.1, -.9), (3.7, -.55), (long, 0), (3.7, .55), (3.1, .9), (2.5, .95), (1.9, .65), (1.4, .3)], b, lambda u, v: "Cyan" if 2.3 < u < 3.7 and abs(v) < .3 else "Violet" if u < 2.1 and abs(v) < .3 else "Purple", 1)
    both_sides(m, f"Leg{n}", at, {**stem, **blade}, (b, b, b * .8), f)

# ---- claws: a jointed arm, a big hooked half and a small one that snips
e = .32; ROOT = Vector((1.1, Y(222), Z(300))); WRIST = Vector((2.65, Y(172), Z(298)))
arm = {}
for t, r, color in ((0, .5, "VioletDeep"), (.3, .45, "Violet"), (.6, .5, "VioletDeep"), (1, .6, "Violet")): arm.update(ball(ROOT.lerp(WRIST, t), r, e, color, power=3))
BIG = [(-.3, -.5), (-.3, .6), (.3, 1.15), (1.2, 1.4), (2.2, 1.15), (3.0, .5), (3.6, -.5), (3.85, -1.3), (3.2, -.85), (2.4, -.35), (1.5, -.2), (.6, -.45)]
SMALL = [(.3, -.3), (.3, -1.0), (.9, -1.55), (1.6, -1.75), (2.5, -1.6), (1.9, -1.15), (1.3, -.7), (.9, -.2)]
def claw_skin(u, v):
    if u < .15: return "Violet"
    mid = on([(.7, .7), (1.8, .55), (3.2, -.4)], u)
    return "Cyan" if .9 < u < 3.1 and abs(v - mid) < .36 - .08 * abs(u - 1.8) else "PurpleLight" if v > mid + .35 else "Purple"
f = frame(WRIST, CLAW_ALONG, CLAW_UP)
both_sides(m, "Claw", ROOT, arm, (e, e, e), Matrix.Identity(4))
big = slab(BIG, .3, claw_skin, 2)
m.grid("RightClaw", big, (.3, .3, .3), f); m.grid("LeftClaw", big, (.3, .3, .3), MIRROR @ f)
both_sides(m, "Pincer", f @ Vector((.6, -.5, 0)), slab(SMALL, .3, "Violet", 1), (.3, .3, .34), f)
