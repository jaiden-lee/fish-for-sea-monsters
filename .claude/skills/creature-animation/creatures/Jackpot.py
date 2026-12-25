"""Jackpot, a laughing red koi whose scales are big gold coins that chime in a row. Sheet 09-Secret-and-Forgotten/82-84-Secret.png, row 1."""
BEATS = 4


def KIND(r):
    """A lazy koi swim. Once per loop it laughs: the coins flip open one after another from head to tail, and then all of them jingle together."""
    X, Y, Z, path, hinge, limb, pair = r["X"], r["Y"], r["Z"], r["path"], r["hinge"], r["limb"], r["pair"]
    laugh = path(BEATS, (0, 0), (.3, 0), (.52, -.5), (.8, 1), (1.06, -.4), (1.32, 1), (1.58, -.4), (1.84, 1), (2.1, -.4), (2.36, 1), (2.62, -.4), (2.95, 1), (3.35, .85), (3.8, 0))
    nod = path(BEATS, (0, 0), (.25, 0), (.5, -.4), (.9, 1), (1.3, .6), (1.7, 1), (2.1, .6), (2.5, 1), (3.1, .9), (3.8, 0))
    # one coin: a tiny dip, a big pop, a bounce, and later the jingle of all coins together
    pop = path(BEATS, (0, 0), (.12, -.06), (.36, 1), (.54, .97), (.84, .0), (.98, .2), (1.14, 0), (BEATS, 0))
    def jingle(late): return path(BEATS, (0, 0), (2.95 + late, 0), (3.1 + late, 1), (3.26 + late, .1), (3.4 + late, .7), (3.55 + late, 0), (3.68 + late, .3), (3.8 + late, 0))
    coins = []
    for part, bone, t, n, at, order in COINS:
        late = math.tau * (.55 + 1.35 * order); ring = jingle(.1 * (order * 7 % 1)); lift = n.cross(t)
        coins.append(hinge(part, bone, n, [(lift, 84, late, pop), (lift, 26, 0, ring), (lift, 2.2, 1 + 4 * order, math.sin), (t, 9, late + .5, pop)], slides=[(n, .3, late, pop), (n, .08, 0, ring)]))
    f = r["KINDS"]["Fish"]
    return dict(spine=["Head", "Body", "Spine1", "Spine2", "Tail", "TailTip"], wave=.95, turn=(4, 7, 34), lobes=(.55, .8), seconds=1.6, beats=BEATS, bob=.12, roll=3,
        fins=[dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Head", moves=[(X, 7, 0, nod), (Z, 1.5, 2)])]),
              hinge("Jaw", "Face", Y, [(X, -20, 0, laugh)]),
              *pair(limb, "Whisker", "Face", X, [(Z, 7, 6, .4), (Y, 6, 5, 1.3), (X, 4, 5, .2)], bones=4, lag=.8),
              r["ripple"]("DorsalFin", "Spine1", Z, (5, 11, 19), lag=.9), *r["paddles"]("Fin", "Body", row=20, twist=22),
              *pair(limb, "Pelvic", "Body", -Z, [(X, 9, 7, .5), (Y, -7, -5, 1.2)], bones=2), *pair(limb, "RearPelvic", "Spine2", -Z, [(X, 9, 7, 1.6), (Y, -7, -5, 2.2)], bones=2), *coins])


m = StudModel("Jackpot", [("Red", "D3222B", True), ("RedDeep", "A5161F", True), ("Gold", "FFD21F", True), ("GoldLight", "FFE45C", True), ("Amber", "F2A20C", True), ("Cream", "FFEBCB", True), ("CreamDeep", "F0D3A6", True),
    ("Mouth", "8E1420", False), ("Tongue", "FD787A", False), ("Ink", "2A1C28", False), ("Skin", "FFEBCB", False), ("Swirl", "F28C0F", False), ("Petal", "FFE07A", False), ("Hole", "7E0F18", False), ("Rim", "D98A0A", True)], OUT)
S = 44; c = .27; s = (c, c, c)
PX, PY = lambda y: 330 - y * S, lambda z: 280 - z * S
Y, Z = lambda px: (330 - px) / S, lambda py: (280 - py) / S            # sheet pixels to studs, side view
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
def on(table, v): return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])

# ---- body: (pixel along the side view, top, bottom, half width in studs)
ROWS = [(158, 260, 314, .45), (165, 247, 324, .85), (180, 229, 337, 1.28), (200, 215, 350, 1.68), (225, 205, 361, 1.95), (255, 196, 369, 2.05), (290, 187, 373, 2.02), (330, 184, 370, 1.9), (370, 196, 358, 1.6), (410, 217, 332, 1.2), (445, 234, 308, .82), (480, 243, 296, .6)]
TOP, LOW, WIDE = ([(r[0], r[n]) for r in ROWS] for n in (1, 2, 3)); POWER = 2.25
NECK = lambda py: 290 - .0016 * (py - 285) ** 2          # the back edge of the mask, a soft curve
EYE_AT = (1.42, Y(214), Z(262))
def skin(x, y, z):
    px, py = PX(y), PY(z)
    if px < 296:
        if py > on([(158, 262), (185, 266), (262, 266), (296, 290)], px): return "Cream"
        return "Cream" if (abs(x) - EYE_AT[0]) ** 2 + (y - EYE_AT[1]) ** 2 + (z - EYE_AT[2] + .05) ** 2 < .87 ** 2 else "Red"
    if py > on([(296, 346), (365, 342), (460, 298)], px): return "Cream"
    return "RedDeep" if py < on(TOP, px) + 9 or px > 440 else "Red"
body = hull([(Y(a), Z(b), Z(t), w) for a, t, b, w in ROWS], c, skin, power=POWER)
at = lambda b: (PX((b[1] + .5) * c), PY((b[2] + .5) * c), abs(b[0] + .5) * c)
head = {b: v for b, v in body.items() if at(b)[0] < NECK(at(b)[1])}; torso = {b: v for b, v in body.items() if b not in head}
torso = {b: v if v != "Red" or at(b)[0] > NECK(at(b)[1]) + 9 else "RedDeep" for b, v in torso.items()}

# ---- the laughing mouth: a hole in the front, with a jaw that carries the lower lip and the tongue
LIP = [(150, 272), (180, 274), (212, 280)]; CHIN = [(150, 311), (185, 308), (202, 303), (214, 292)]
def hole(px, py, x): return px < 214 and on(LIP, px) < py < on(CHIN, px) + 6 * max(0, 1 - x)
jaw = {}
for b in list(head):
    px, py, x = at(b)
    if hole(px, py, x):
        if px > 186 and x < on(WIDE, px) - .42: head[b] = "Mouth"      # red inside
        else: del head[b]
    elif px < 214 and py > 280: jaw[b] = head.pop(b)
for cells in (head, jaw):
    for b in list(cells):
        px, py, x = at(b)
        if any(hole(*at((b[0], b[1], b[2] + k))) for k in (1, -1)) and x < on(WIDE, px) - (.55 if cells is jaw else .4) and px > 166: cells[b] = "Mouth"
m.part("Head", (0, Y(284), Z(285))); m.part("Jaw", (0, Y(212), Z(284))); m.part("Torso", (0, 0, 0))
m.grid("Jaw", jaw, s)
m.grid("Jaw", ball((0, Y(186), Z(303)), (.62, .6, .34), c * .8, "Tongue", 2.6), (c * .8,) * 3)

# ---- face: happy closed eyes, swirls on the cheeks, a gold flower on the forehead
eyes(m, "Head", head, c, at=EYE_AT, out=(.72, .67, .2), size=.84, skin="Cream", colors={"C": "Skin"},
     pattern=[". C C I I I I I C C .", "C C I I I I I I I C C", "C I I I C C C I I I C", "I I I C C C C C I I I", "I I C C C C C C C I I", "I I C C C C C C C I I", ". C C C C C C C C C ."])
SWIRL = [". . . O O O O .", ". . O O . . O O", ". . O . . . . O", "O . O . O O . O", "O . O O O . . O", "O O . . . . O O", ". O O O O O O ."]
sticker(m, "Head", head, c, at=(1.9, Y(262), Z(301)), out=(1, .22, -.05), pattern=SWIRL, colors={"O": "Swirl"}, size=.145)
FLOWER = [". . . . . O . . . . .", ". . . . O O O . . . .", ". . . . O O O . . . .", ". . . . . O . . . . .", ". O O . . . . . O O .", "O O O O . . . O O O O", ". O O . . . . . O O .", ". . . . . O . . . . .", ". . . . O O O . . . .", ". . . . O O O . . . .", ". . . . . O . . . . ."]
def on_top(px, x=0., p=POWER):
    """The skin of the hull at pixel px: a point and the way it faces. x: 0 on top, up to 1 at the side."""
    y = Y(px); a, b, w = Z(on(TOP, px)), Z(on(LOW, px)), on(WIDE, px); mid, h = (a + b) / 2, (a - b) / 2
    def spot(px, k):
        a, b, w = Z(on(TOP, px)), Z(on(LOW, px)), on(WIDE, px); return Vector((w * k, Y(px), (a + b) / 2 + (1 if up else -1) * (a - b) / 2 * max(0, 1 - abs(k) ** p) ** (1 / p)))
    up = x >= 0; k = min(.97, abs(x)); q = spot(px, k); u = spot(px - 6, k) - spot(px + 6, k); v = spot(px, k + .02) - spot(px, k - .02); n = u.cross(v)
    return q, (n if n.dot(q - Vector((0, y, mid))) > 0 else -n).normalized()
def decal(part, px, pattern, size, name, x=0.):
    q, n = on_top(px, abs(x)); q.x, n.x = (q.x, n.x) if x >= 0 else (-q.x, -n.x); u = Vector((1, 0, 0)); u = (u - n * u.dot(n)).normalized(); f = Matrix((u, n.cross(u), n)).transposed().to_4x4(); f.translation = q + n * .04
    rows = [r.split() for r in pattern]; h, w = len(rows), len(rows[0])
    m.grid(part, {(i, h - 1 - r, 0): name for r, row in enumerate(rows) for i, ch in enumerate(row) if ch != "."}, (size, size, .3), f @ Matrix.Translation((-w * size / 2, -h * size / 2, -.16)))
decal("Head", 208, FLOWER, .135, "Petal")
DIAMOND = [". . O . .", ". O O O .", "O O O O O", ". O O O .", ". . O . ."]
decal("Torso", 447, DIAMOND, .13, "Petal")
for k in (1, -1): decal("Head", 254, DIAMOND, .135, "Petal", k * .5)
for k in (1, -1): m.grid("Head", ball((k * .52, Y(166), Z(261)), (.6, .42, .28), c * .85, "Cream", 2.4), (c * .85,) * 3)      # a plump upper lip in two halves
m.grid("Head", head, s); m.grid("Torso", torso, s)
core = hull([(Y(a), Z(b) + .22, Z(t) - .22, w - .22) for a, t, b, w in ROWS if 255 <= a <= 330], c * 2, "RedDeep", power=POWER)       # a dark neck inside the mask, so a nod never opens a gap
m.grid("Torso", core, (c * 2,) * 3)

# ---- fins: pleated gold fans with a red border on the outer edge
def fan(cells, poly, foot, step, base=1):
    """Colors a fin: amber creases that fan out from `foot`, and a red border one block wide. The last `base` edges of the outline sit on the body: no border there."""
    edges = [(Vector(u), Vector(v)) for u, v in list(zip(poly, poly[1:] + poly[:1]))[-base:]]; seen = {b[:2] if AXES == (0, 1) else b[1:] for b in cells}
    def color(q):
        p = Vector(((q[0] + .5) * c, (q[1] + .5) * c)); near = min((p - u - (v - u) * min(1, max(0, (p - u).dot(v - u) / (v - u).length_squared))).length for u, v in edges)
        if near > .3 and any((q[0] + i, q[1] + j) not in seen for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))): return "Red"
        d = p - Vector(foot); k = (math.degrees(math.atan2(d.y, d.x)) / step + .5) % 1 - .5; return "Amber" if abs(math.radians(k * step)) * d.length < c * .55 else "Gold"
    return {b: color(b[:2] if AXES == (0, 1) else b[1:]) for b in cells}
AXES = (1, 2)
def fin(name, pivot, poly, foot, step, base=1): m.part(name, pivot); m.grid(name, fan(upright(poly, c, "Gold"), poly, foot, step, base), s)
fin("DorsalFin", (0, Y(350), Z(205)), P((306, 200), (258, 134), (290, 106), (300, 108), (340, 88), (376, 100), (386, 109), (424, 142), (430, 154), (444, 194), (405, 219), (380, 214)), (Y(345), Z(236)), 18, 2)
fin("Tail", (0, Y(462), Z(269)), P((450, 246), (484, 176), (530, 128), (566, 150), (564, 176), (590, 212), (580, 250), (592, 269), (580, 292), (590, 330), (564, 362), (562, 386), (526, 402), (484, 362), (450, 292)), (Y(424), Z(269)), 16)
AXES = (0, 1)
side = [(a * 1.42, b * 1.5) for a, b in [(0, -.35), (-.1, .4), (.95, 1.0), (1.5, .95), (1.75, .5), (2.05, .2), (1.95, -.35), (2.0, -.75), (1.5, -1.0), (.9, -.95)]]
both_sides(m, "Fin", (1.75, Y(288), Z(318)), fan(flat(side, c, "Gold", 1), side, (-.9, 0), 15), (c, c, .28), frame((1.62, Y(296), Z(324)), (.78, -.46, -.42), (0, .4, .92)))
small = [(0, -.4), (0, .4), (.8, .8), (1.2, .7), (1.35, .3), (1.6, 0), (1.35, -.35), (1.15, -.75), (.8, -.8)]; rear = [(a * 1.15, b * 1.15) for a, b in small]
both_sides(m, "Pelvic", (.9, Y(240), Z(355)), fan(flat(small, c, "Gold", 2), small, (-.6, 0), 24), (c, c, .2), frame((.85, Y(240), Z(351)), (.42, -.3, -.85), (0, 1, -.2)))
both_sides(m, "RearPelvic", (.75, Y(385), Z(340)), fan(flat(rear, c, "Gold", 2), rear, (-.6, 0), 21), (c, c, .2), frame((.7, Y(383), Z(334)), (.4, -.72, -.6), (0, .6, -.8)))

# ---- whiskers: thin lines of short tilted blocks, so they bend cleanly. They start at the corners of the mouth and bend out and down in an S.
# As in the art, one reaches forward and the other hangs lower, so both show from the side
def curve(pts, n=40):
    """A smooth line through the points, as n + 1 evenly spaced points."""
    Q = [Vector(p) for p in pts]; Q = [Q[0] * 2 - Q[1], *Q, Q[-1] * 2 - Q[-2]]; fine = []
    for a, b, d, e in zip(Q, Q[1:], Q[2:], Q[3:]):
        for k in range(40): t = k / 40; fine.append(.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3))
    fine.append(Q[-2]); walk = [0]
    for a, b in zip(fine, fine[1:]): walk.append(walk[-1] + (b - a).length)
    out = []; k = 0
    for i in range(n + 1):
        w = walk[-1] * i / n
        while k < len(fine) - 2 and walk[k + 1] < w: k += 1
        out.append(fine[k].lerp(fine[k + 1], min(1, (w - walk[k]) / (walk[k + 1] - walk[k] or 1))))
    return out
for name, pts in (("RightWhisker", [(1.0, 180, 272), (1.55, 160, 266), (2.15, 142, 274), (2.45, 134, 296), (2.35, 134, 320), (2.5, 124, 340), (3.0, 108, 346), (3.35, 98, 338)]),
                  ("LeftWhisker", [(-1.0, 180, 272), (-1.55, 172, 268), (-2.1, 162, 280), (-2.4, 156, 304), (-2.3, 160, 332), (-2.4, 164, 358), (-2.85, 156, 376), (-3.25, 144, 374)])):
    line = curve([(x, Y(a), Z(b)) for x, a, b in pts], 22); m.part(name, line[0])
    for i, (a, b) in enumerate(zip(line, line[1:])):
        w = .19 if i < 17 else .15; d = b - a; m.grid(name, {(0, 0, 0): "Cream"}, (d.length + .05, w, w), frame(a, d, (0, 1, .3)) @ Matrix.Translation((-.025, -w / 2, -w / 2)))

# ---- coins. (pixel along the side view, how far around: 0 top to 1 side, negative below the middle, radius in studs)
COLUMNS = [(310, (1.0, 2.05, 3.1), .74), (341, (1.5, 2.55), .71), (371, (.92, 1.9, 2.85), .66), (400, (1.25, 2.1), .58), (426, (.75, 1.5), .5)]
def around(px, far):
    """The point on the body that is `far` studs down from the ridge, measured over the skin, and the way it faces."""
    def spot(px, t): a, b, w = Z(on(TOP, px)), Z(on(LOW, px)), on(WIDE, px); return Vector((w * math.sin(t) ** (2 / POWER), Y(px), (a + b) / 2 + math.copysign(abs(math.cos(t)) ** (2 / POWER), math.cos(t)) * (a - b) / 2))
    t = .001; walk = 0
    while walk < far: walk += (spot(px, t + .01) - spot(px, t)).length; t += .01
    n = (spot(px - 6, t) - spot(px + 6, t)).cross(spot(px, t + .03) - spot(px, t - .03)); q = spot(px, t); return q, (n if n.dot(q - Vector((0, q.y, Z(278)))) > 0 else -n).normalized()
def coin():
    """A stepped disk with a dark gold rim, a bright face and a square hole."""
    n = 8; o = n / 2; cells = {}
    for i in range(n):
        for j in range(n):
            a, b = abs(i + .5 - o), abs(j + .5 - o); d = math.hypot(a, b)
            if d < o + .2: cells[i, j, 0] = "Hole" if max(a, b) < 1 else "Rim" if d > o - .95 else "Gold"
    return cells, n
bones = ["Body", "Spine1", "Spine2"]; HY, TY = Y(284), Y(462); COINS = []
def bone_at(y): return bones[min(2, max(0, int((HY - y) / (HY - TY) * 3)))]
def add_coin(name, q, n, radius, order, lean=15):
    t = Vector((0, 1, 0)); t = (t - n * t.dot(n)).normalized(); b = n.cross(t); k = math.radians(lean); t, n = t * math.cos(k) - n * math.sin(k), n * math.cos(k) + t * math.sin(k)      # like a scale: front edge in, back edge out
    cells, count = coin(); e = 2 * radius / count; mid = q + n * .16; f = Matrix((t.cross(n), t, n)).transposed().to_4x4(); f.translation = mid
    foot = mid + t * radius * .92 - n * .12; m.part(name, foot); m.grid(name, cells, (e, e, .2), f @ Matrix.Translation((-radius, -radius, -.1)))
    COINS.append((name, bone_at(mid.y), t, n, foot, order))
order = lambda px: (px - 310) / 116
for i, (px, fars, radius) in enumerate(COLUMNS):
    for j, far in enumerate(fars):
        q, n = around(px, far)
        for name, k in (("Right", 1), ("Left", -1)): add_coin(f"{name}Coin{i + 1}{'ABC'[j]}", Vector((q.x * k, q.y, q.z)), Vector((n.x * k, n.y, n.z)), radius, order(px + 7 * j))
q, n = on_top(434); add_coin("TopCoin", q, n, .46, 1.05, lean=12)
