"""Bellows, a giant lava clam with fangs and a glowing belly. Sheet 06-Volcanic-Trench-1500m/46-48.png, row 2."""


def KIND(r):
    """Clam, but the lid closes less, so the long teeth pass between each other. The lava inside heaves a little."""
    X, Y, Z, hinge = r["X"], r["Y"], r["Z"], r["hinge"]
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=2.4, bob=.2, roll=2,
        fins=[hinge("TopShell", "Body", Y, [(X, CLOSE, 0, r["clap"])]), hinge("Pearl", "Body", Z, [(X, 2, .6), (Y, 2, 1.8)])])


CLOSE = 9                                # degrees
m = StudModel("Bellows", [("Rock", "4B3850", True), ("RockDeep", "382A3C", True), ("Lip", "73537A", True), ("Lava", "FF4F0C", True), ("LavaLight", "FF8412", True),
    ("Yellow", "FFC41C", True), ("Flesh", "F0560E", True), ("Maw", "8C1A08", True), ("MawDeep", "5E0E0A", True), ("Tooth", "FDDBA5", False), ("ToothLight", "FFF0D2", False)], OUT)
c = .67; s = (c, c, c); S = 18.6; HINGE = 582
Y = lambda px: (383 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (577 - py) / S
PX = lambda y: 383 - y * S
def on(table, v):
    if v <= table[0][0]: return table[0][1]
    return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if v <= e), table[-1][1])
# read from the sheet, all in pixels along the side view: half width, then rim line and shell height for the lid and the bottom
WIDE = [(174, 12), (190, 44), (208, 74), (235, 102), (270, 124), (320, 138), (370, 140), (410, 130), (450, 112), (485, 88), (515, 66), (545, 44), (570, 26), (592, 18)]
RIM = {1: [(176, 62), (310, 64), (360, 54), (410, 36), (460, 18), (510, 7), (550, 0)], -1: [(176, 61), (290, 61), (350, 52), (410, 36), (460, 20), (510, 8), (550, 0)]}
HIGH = {1: [(176, 14), (195, 32), (225, 44), (270, 62), (330, 86), (400, 112), (470, 118), (515, 92), (550, 60), (575, 30), (592, 14)], -1: [(176, 12), (195, 28), (237, 44), (300, 58), (370, 74), (440, 90), (485, 88), (515, 70), (550, 46), (575, 26), (592, 12)]}
def lip(x, y, side): return on(RIM[side], PX(y)) / S - .035 * max(0, abs(x) - 2.6) ** 2       # both lips arch: they come closer together at the sides
RIB = math.radians(35)                   # ridges fan out from the hinge: one on top, then one every 35 degrees
def around(x, y, h, side):
    """Where a point is on the shell: the angle up from the rim, and how far out it is (1 is the skin). h: height above the rim."""
    px = PX(y); w, t = on(WIDE, px) / S, on(HIGH[side], px) / S; a = math.atan2(max(h, 0) / t, abs(x) / w)
    n = (math.pi / 2 - a) / RIB; groove = abs(n - round(n)) * 2
    size = 1.05 - .19 * groove ** 1.2
    return a, groove, math.hypot(abs(x) / w, max(h, 0) / t) / size
# lava cracks: (pixel along the side view, degrees up from the rim)
def zigzag(start, end, middle, swing, first=1): return [(px, middle + (swing if (n % 2 == 0) == (first > 0) else -swing)) for n, px in enumerate(range(start, end, 58))]
CRACKS = {1: [zigzag(222, 545, 90, 9), zigzag(250, 560, 57, 10, -1), zigzag(268, 560, 26, 9)], -1: [zigzag(230, 530, 90, 9), zigzag(240, 560, 42, 10)]}
def crack(px, a, x, side):
    a = math.degrees(a); r = (on(WIDE, px) + on(HIGH[side], px)) / 2 * math.pi / 180; best = 99
    for l in CRACKS[side]:
        v = 180 - a if x < 0 and l[0][1] > 80 else a                      # the middle one crosses the top. The others are the same on both sides
        for p, q in zip(l, l[1:]):
            p, q, o = (Vector((k[0], k[1] * r)) for k in (p, q, (px, v))); d = q - p; best = min(best, (o - p - d * min(1, max(0, (o - p).dot(d) / d.length_squared))).length)
    return best
NEAR = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
def shell(side):
    """A bowl two blocks thick. It is built facing up, and the bottom one is turned over afterward."""
    rim = lambda x, y: max(0, round(lip(x, y, side) / c)) * c
    full = set(solid(lambda x, y, z: z > rim(x, y) and around(x, y, z - rim(x, y), side)[2] <= 1, (-9, Y(592), 0), (9, Y(176), 12), c, "Rock"))
    top = lambda b: b[2] + .5 > rim((b[0] + .5) * c, (b[1] + .5) * c) / c
    hollow = full
    for _ in range(2): hollow = {b for b in hollow if all((b[0] + p, b[1] + q, b[2] + d) in hollow or not top((b[0] + p, b[1] + q, b[2] + d)) for p, q, d in NEAR)}
    hollow = {b for b in hollow if PX((b[1] + .5) * c) < 520 and (b[2] + .5) * c - rim((b[0] + .5) * c, (b[1] + .5) * c) < 2.6 * c}       # a shallow mouth hides fewer blocks
    cells = {}
    for b in full - hollow:
        x, y, z = ((q + .5) * c for q in b); a, groove, _ = around(x, y, z - rim(x, y), side); outside = any((b[0] + p, b[1] + q, b[2] + d) not in full and top((b[0] + p, b[1] + q, b[2] + d)) for p, q, d in NEAR)
        low = z - rim(x, y) < c
        if not outside: name = "Lip" if low and not any((b[0] + p, b[1] + q, b[2]) in hollow for p, q, _ in NEAR) else "MawDeep" if low or z - rim(x, y) > 2.8 * c else "Maw"
        elif low: name = "Lip"
        elif crack(PX(y), a, x, side) < (7.6 if a > .7 else 6.6): name = "LavaLight" if side > 0 and a > math.radians(38) else "Lava"
        else: name = "RockDeep" if groove > .58 else "Rock"
        cells[b] = name
    return cells, hollow

lid, _ = shell(1); bottom, room = shell(-1); bottom = {(i, j, -1 - k): v for (i, j, k), v in bottom.items()}; room = {(i, j, -1 - k) for i, j, k in room}
m.part("Torso", (0, 0, 0)); m.part("TopShell", (0, Y(HINGE), 0)); m.part("Pearl", (0, Y(400), Z(610)))
m.grid("TopShell", lid, s); m.grid("Torso", {b: v for b, v in bottom.items() if b not in lid}, s)

# ---- lava inside: a bright double lump in front, darker toward the hinge
def heat(x, y, z):
    q = math.hypot((PX(y) - 296) / 46, (abs(x) * S - 30) / 26, (Z(582) - z) * S / 40)
    return "Yellow" if q < .8 else "LavaLight" if q < 1.35 else "Lava" if q < 2.3 else "Flesh"
lava = {}
for px, x, py, r in [(322, 32, 606, (1.9, 2.7, 2.6)), (372, 48, 606, (2.6, 2.9, 2.2)), (430, 26, 600, (2.7, 3.2, 1.8)), (372, 0, 606, (2.0, 3.2, 1.9)), (300, 74, 624, (1.5, 1.8, 1.4))]:
    for k in (1, -1): lava.update(ball((k * x / S, Y(px), Z(py)), r, c, heat, power=2.3))
rimz = lambda b: -lip((b[0] + .5) * c, (b[1] + .5) * c, -1)
lava = {b: v for b, v in lava.items() if b in room or (b not in bottom and b not in lid and (b[2] + .5) * c > rimz(b) and (b[0], b[1], math.floor(rimz(b) / c) - 1) in room)}
m.grid("Pearl", lava, s)

# ---- teeth, evenly spread along the rim. The lower ones sit between the upper ones
EDGE = [(0.0, 176)] + [(on(WIDE, px) / S * .97, px) for px in range(184, 470, 3)]
def walk(side):
    """Points one block inside the rim, with the distance from the front."""
    pts = [Vector((max(0, x - (1.3 if px > 215 else 1.3 * (px - 176) / 39)), Y(px) - (1.3 if px < 215 else 1.3 * max(0, 1 - (px - 215) / 80)))) for x, px in EDGE]; far = [0]
    for a, b in zip(pts, pts[1:]): far.append(far[-1] + (b - a).length)
    return pts, far
pts, far = walk(1)
def tooth(part, side, d, wide, long):
    i = max(1, next(i for i, f in enumerate(far) if f >= d)); x, y = pts[i - 1].lerp(pts[i], (d - far[i - 1]) / (far[i] - far[i - 1])); z = side * max(0, round(lip(*((math.floor(q / c) + .5) * c for q in (x, y)), side) / c)) * c
    for k in ((1, -1) if d else (1,)):
        for n, w in enumerate((1, .74, .48, .24)):
            w *= wide; h = long / 4; low = n * h - (.2 if n == 0 else 0)
            m.grid(part, {(0, 0, 0): "ToothLight" if side < 0 else "Tooth"}, (w, w, (n + 1) * h - low), Matrix.Translation((k * x - w / 2, y - w / 2, z - side * low - (0 if side < 0 else (n + 1) * h - low))))
GAP = 2.5
for n in range(7): tooth("TopShell", 1, n * GAP, 1.6 - .1 * n, 2.3 - .2 * n)
for n in range(6): tooth("Torso", -1, (n + .5) * GAP, 1.55 - .1 * n, 2.2 - .25 * n)
