"""Eclipse Kraken, a lavender kraken with a dark face, a gold crescent crown and the phases of the moon. Sheet 07-The-Void-3000m/61-63.png, row 2."""


def KIND(r):
    """It swims head first. The body sways softly, and long waves run down the trailing arms, each pair a little after the one above it."""
    X, Y, Z = r["X"], r["Y"], r["Z"]; arms = []
    for i in range(4):
        for side, k, late in (("Right", 1, 0), ("Left", -1, .5)):
            arms.append(r["limb"](f"{side}Arm{i + 1}", "Body", -Y, [(X, 3, (2.6, 2.4, 2.4, 2)[i], 0), (Z, 2.5 * k, (2, 2.2, 2, .8)[i] * k, 1.4)], bones=5, lag=.85, delay=.5 + i * .55 + late))
    return dict(spine=["Head", "Body", "Tail", "TailTip"], axis=X, wave=.45, turn=(1.5, 1.5, 6), head=[(Z, 2, .3)], lobes=None, seconds=2.8, bob=.3, roll=2.5, fins=arms)


m = StudModel("EclipseKraken", [("Lavender", "B47CF0", True), ("LavenderLight", "C99BFA", True), ("LavenderDeep", "9660D6", True), ("Purple", "6A3C9E", True), ("PurpleDeep", "4C2878", True), ("Face", "3B2160", True),
    ("Gold", "FFC928", True), ("GoldLight", "FFE066", True), ("GoldDeep", "F0A416", True), ("Moon", "FCE7B4", False), ("Ink", "160C28", False), ("Yellow", "FFD21F", False), ("Amber", "F5A300", False)], OUT)
c = .7; s = (c, c, c); S = 16
Y = lambda px: (335 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (560 - py) / S
def on(table, v): return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])

# ---- head and mantle: (pixel, top, bottom, half width in pixels)
ROWS = [(106, 574, 612, 9), (124, 560, 628, 23), (150, 541, 636, 36), (180, 512, 636, 49), (215, 490, 626, 58), (260, 480, 614, 65), (310, 482, 606, 69), (360, 488, 594, 65), (410, 499, 580, 53), (460, 512, 566, 37), (505, 524, 553, 21), (546, 532, 545, 7)]
PANEL = [(212, 566), (236, 526), (276, 498), (340, 496), (420, 508), (490, 528), (420, 546), (360, 556), (290, 566)]
def skin(x, y, z):
    px, py, a = 335 - y * S, 560 - z * S, abs(x) * S
    if px < 170 and py > 548 - (px - 104) * .1: return "Lavender" if px > 152 and a > 14 else "Face"      # the dark face, inside a lavender cheek guard
    if px < 196 and py > 600: return "Lavender" if px > 152 else "Face"
    wide = on([(r[0], r[3]) for r in ROWS], px)
    if a > .5 * wide and in_polygon((px, py), PANEL): return "Purple"
    if px > 322 and py < 535 and a < min(27, (px - 322) * .8, wide * .55): return "Purple"
    if py > 588 - max(0, px - 300) * .12: return "PurpleDeep"
    if py > 566 - max(0, px - 300) * .1: return "Lavender"
    return "LavenderLight" if a < 26 and px < 322 or abs(a - (px - 290) * .5) < 6 and px < 330 else "Lavender"
body = hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in ROWS], c, skin, power=2.1)
HEAD, TAIL = 215, 420; at = lambda b: 335 - (b[1] + .5) * c * S
head = {b: v for b, v in body.items() if at(b) < HEAD}; torso = {b: v for b, v in body.items() if HEAD <= at(b) < TAIL}; tail = {b: v for b, v in body.items() if at(b) >= TAIL}
m.part("Head", (0, Y(HEAD), 0)); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, Y(TAIL), Z(538)))
EYEBALL = [". D D D . . . . . . .", "D A A A D D . . . . .", "D Y Y Y Y Y D D D . .", "D Y Y Y Y Y Y Y Y D D", ". D Y Y Y Y Y Y Y D .", ". . D D Y Y Y D D . .", ". . . . D D D . . . ."]
eyes(m, "Head", head, c, at=(1.9, Y(136), Z(583)), out=(.7, .71, -.02), size=2.1, pattern=EYEBALL, colors={"D": "Ink", "Y": "Yellow", "A": "Amber"}, skin="Ink")


# ---- flat drawings set into the body
def runs(part, test, w, q, deep, f, color, both=True):
    """Draws test(u, v) with one long block per run, which saves triangles. color: a name, or (u, v) -> name."""
    n = math.ceil(w / q)
    for j in range(-n, n):
        row = {i: color((i + .5) * q, (j + .5) * q) if callable(color) else color for i in range(-n, n) if test((i + .5) * q, (j + .5) * q)}
        for a in [i for i in row if row.get(i - 1) != row[i]]:
            b = a
            while row.get(b) == row[a]: b += 1
            for g in ((Matrix.Identity(4), MIRROR) if both else (Matrix.Identity(4),)): m.grid(part, {(0, 0, 0): row[a]}, ((b - a) * q, q, deep), g @ f @ Matrix.Translation((a * q, j * q, -deep)))
def moon(part, cells, p, out, r, phase=0, size=c, q=.27, both=True, ahead=(0, 1, 0)):
    """phase 0 is a full moon. 1 and -1 are crescents with their horns backward or forward."""
    n = Vector(out).normalized(); p = Vector(p); u = Vector(ahead); u = (u - n * u.dot(n)).normalized(); v = n.cross(u)
    near = [d.dot(n) for b in cells for k in range(8) for d in [Vector((b[0] + (k & 1), b[1] + (k >> 1 & 1), b[2] + (k >> 2))) * size - p] if abs(d.dot(u)) < r * .8 and abs(d.dot(v)) < r * .8]
    f = Matrix((u, v, n)).transposed().to_4x4(); f.translation = p + n * ((max(near) if near else 0) + .1)
    runs(part, lambda a, b: math.hypot(a, b) < r and (not phase or math.hypot(a + phase * r * .62, b) > r * .84), r, q, .75, f, "Moon", both)
for px, py, r, phase in ((242, 541, .85, 1), (275, 532, 1.1, 1), (322, 527, 1.45, 0), (370, 526, 1.1, -1), (404, 527, .85, -1)):
    moon("Torso", torso, (on([(q[0], q[3]) for q in ROWS], px) / S, Y(px), Z(py)), (1, -.1 if px > 340 else 0, .08), r, phase)
for px, r, phase in ((352, .95, 1), (386, 1.3, 0), (424, .95, -1), (452, .75, -1)):
    moon("Torso" if px < TAIL else "Tail", torso if px < TAIL else tail, (0, Y(px), Z(on([(q[0], q[1]) for q in ROWS], px))), (0, -.08, 1), r, phase, both=False)
m.grid("Head", head, s); m.grid("Torso", torso, s); m.grid("Tail", tail, s)

# ---- crown: one big crescent that leans back from a point between the eyes
lean = Vector((0, -.73, .69)); K = 1.32         # K: how much longer it is than it looks from the front
def crescent(u, v):
    u, v = u * S, v * S / K; return math.hypot(u, v - 77) < 77 and math.hypot(u, v - 110) > 54 or -26 < v < 30 and abs(u) < (v + 26) * .55
def gilded(u, v):
    u, v = abs(u) * S, v * S / K; return "GoldDeep" if math.hypot(u, v - 77) > 70 and v < 110 and v > 14 else "GoldLight" if math.hypot(u, v - 110) < 65 else "Gold"
g = .5; plan = {(i, j) for i in range(-11, 11) for j in range(-5, 28) if crescent((i + .5) * g, (j + .5) * g)}; crown = {}
plan = {(i, j) for i, j in plan if sum((i + a, j + b) in plan for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) > 1}
for i, j in plan:                                # thick at the bottom, thin at the tips, and the tips bend up
    up = -round((max(0, j - 3) / 24) ** 2.2 * 9); inside = all((i + a, j + b) in plan for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    for k in range(-1 if inside else 0, 3 if j < 16 else 2): crown[i, j, k + up] = gilded((i + .5) * g, (j + .5) * g)
m.grid("Head", crown, (g, g, g), frame((0, Y(112), Z(554)), (1, 0, 0), lean))

# ---- jagged jaw: a dark point in the middle and a lavender fang on each side
spike(m, "Head", (0, Y(124), Z(618)), (0, .25, -1), 1.7, 3.6, "Face", steps=4)
for k in (1, -1):
    spike(m, "Head", (k * 2.1, Y(158), Z(612)), (k * .12, .4, -1), 2.3, 5, "Lavender", steps=4)

# ---- arms: (pixel along the side view, pixel down, pixels out from the middle), then a curl
e = .75
def curl(start, down, size):
    """The hook at the end of an arm. down: which way it rolls, as (out, down)."""
    px, py, x = start; return [(px + a * size, py + b * size * down[1], x + b * size * down[0]) for a, b in ((26, 3), (46, 18), (54, 42), (42, 64), (18, 70), (-2, 60), (0, 40))]
ARMS = [[(388, 510, 42), (416, 478, 64), (440, 450, 82), (468, 438, 92)], [(322, 584, 50), (376, 582, 88), (430, 562, 112), (474, 540, 124), (502, 536, 126)],
        [(262, 604, 46), (312, 614, 74), (362, 610, 92), (400, 606, 100), (424, 607, 102)], [(222, 616, 22), (254, 652, 36), (290, 684, 46), (318, 696, 50)]]
ROLL = [((.25, .97), 1.25), ((.93, .37), 1.2), ((.25, .97), 1.2), ((.3, -.95), 1.05)]
FACE = [(1, 0, 0), (0, 0, 1), (0, 0, 1), (1, 0, 0)]          # where the moons on each arm look
def arm(path):
    P = [Vector((x / S / e, Y(a) / e, Z(b) / e)) for a, b, x in path]; walk = [0]; near = {}
    for p, q in zip(P, P[1:]): walk.append(walk[-1] + (q - p).length)
    for n, (p, q) in enumerate(zip(P, P[1:])):
        steps = max(2, int((q - p).length * 3))
        for i in range(steps):
            o = p.lerp(q, i / steps); far = (walk[n] + (walk[n + 1] - walk[n]) * i / steps) / walk[-1]; wide = 3 if far < .5 else 2; lo = [round(v - wide / 2) for v in o]
            for d in range(wide ** 3): near.setdefault((lo[0] + d % wide, lo[1] + d // wide % wide, lo[2] + d // wide ** 2), (far, d // wide ** 2 - wide / 2 + .5))
    return {b: "PurpleDeep" if h < -.6 and far < .5 or (b[0], b[1], b[2] - 1) not in near else "LavenderLight" if (b[0], b[1], b[2] + 1) not in near and far > .1 else "Lavender" for b, (far, h) in near.items()}
for n, path in enumerate(ARMS):
    a, b, x = path[0]; root = (x / S, Y(a), Z(b)); cells = arm(path + curl(path[-1], *ROLL[n])); name = f"Arm{n + 1}"
    m.part("Right" + name, root); m.part("Left" + name, (-root[0], root[1], root[2]))
    for k, (t, r, phase) in enumerate(((1.1, .95, 0), (1.75, .9, -1))[:(2, 1, 0, 2)[n]]):
        i = int(t); p, q = path[i], path[i + 1]; o = [u + (v - u) * (t - i) for u, v in zip(p, q)]
        for side in (1, -1):
            f = Vector((o[2] / S * side, Y(o[0]), Z(o[1]))); moon(("Right" if side > 0 else "Left") + name, cells if side > 0 else mirrored(cells), f, (FACE[n][0] * side, 0, FACE[n][2]), r, phase, size=e, q=.28, both=False)
    m.grid("Right" + name, cells, (e, e, e)); m.grid("Left" + name, mirrored(cells), (e, e, e))
