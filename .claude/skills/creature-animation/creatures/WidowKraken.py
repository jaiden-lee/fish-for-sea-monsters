"""Widow Kraken, a charcoal squid-kraken with a red hourglass and barbed arms. Sheet 05-The-Abyss-800m/43-45.png, row 3."""
# Arms, from the top pair down: (out, forward, up) in studs, for the right side. They fan out, so each one shows from the front and the side.
ARMS = [[(1.4, 2.7, -2.2), (2.5, 3.9, -2.0), (3.6, 5.1, -1.1), (4.5, 6.3, -.5), (5.2, 7.4, -.7), (5.7, 8.3, -1.1), (6.0, 9.1, -1.0), (6.1, 9.9, -1.4)],
        [(1.1, 2.8, -2.4), (2.0, 4.1, -2.8), (3.0, 5.4, -2.6), (3.9, 6.6, -2.6), (4.5, 7.7, -2.9), (4.8, 8.7, -3.1), (4.9, 9.6, -2.9), (4.7, 10.5, -3.4)],
        [(.75, 2.8, -2.4), (1.3, 3.9, -3.2), (2.0, 5.1, -3.6), (2.6, 6.2, -3.9), (3.0, 7.2, -4.5), (3.2, 8.1, -4.8), (3.2, 8.9, -4.7), (3.0, 9.7, -5.2)],
        [(.5, 2.5, -2.5), (.7, 3.3, -3.6), (.95, 4.2, -4.5), (1.2, 5.2, -5.1), (1.35, 6.1, -5.8), (1.4, 7.0, -6.2), (1.3, 7.8, -6.2), (1.1, 8.5, -6.7)]]
def KIND(r):
    """It hangs level and drifts backward. The mantle sways softly, and long waves run down every arm, each a little after the one above it."""
    X, Y, Z = r["X"], r["Y"], r["Z"]; arms = []
    for i, path in enumerate(ARMS):
        for side, k, late in (("Right", 1, 0), ("Left", -1, .4)):
            arms.append(r["limb"](f"{side}Arm{i + 1}", "Head", Y, [(X, 3, 2.2, 0), (Z, (2.5, 2.5, 2, .8)[i] * k, (1.8, 1.8, 1.2, .5)[i] * k, 1.4)], bones=5, lag=.85, delay=i * .4 + late))
    return dict(spine=["Head", "Body", "Tail", "TailTip"], axis=X, wave=.45, turn=(1.5, 2, 9), lobes=None, seconds=3.0, bob=.22, roll=2, fins=arms)


m = StudModel("WidowKraken", [("Charcoal", "3A3350", True), ("CharcoalDeep", "2B263D", True), ("Purple", "4D3F72", True), ("PurpleLight", "66559A", True), ("Red", "FF1E48", True), ("RedDeep", "C4143F", True), ("Coral", "FF5A6E", True),
    ("Pink", "E8489F", True), ("Ink", "15101F", False), ("Glow", "FF1E48", False), ("Hot", "FF8C9C", False), ("White", "FFE9EC", False)], OUT)
def on(table, v):                         # read a value between two entries of a table
    return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])

# ---- mantle: almost half the length, wide behind a thin neck, then a long taper to a sharp point
c = .5
WIDE = [(-9.9, .12), (-8.6, .75), (-7, 1.5), (-5, 2.35), (-3.4, 2.9), (-2.2, 3.05), (-1.2, 2.8), (-.5, 2.2)]
TALL = [(-9.9, .12), (-8.6, .7), (-7, 1.3), (-5, 2.0), (-3.4, 2.45), (-2.2, 2.6), (-1.2, 2.35), (-.5, 1.8)]
def mantle_in(x, y, z):
    if y > -.5: return max(abs(x) / 1.5, abs(z) / 1.3, (abs(x) + abs(z)) / 2.1) <= 1             # the neck
    a, b = abs(x) / on(WIDE, y), abs(z) / on(TALL, y); return max(a, b, (a + b) / 1.5) <= 1
def mantle_skin(x, y, z):
    if y > -.5: return "CharcoalDeep"
    # two arrows wrap around it, with a point on each of the four faces that aims at the tip
    i, j, k = (math.floor(v / c) for v in (abs(x), y, abs(z))); m_ = k if abs(x) / on(WIDE, y) > abs(z) / on(TALL, y) else i
    if any(j - tip - m_ in (0, 1) for tip in (-13, -17)): return "Pink"
    return "CharcoalDeep" if z < -1.4 or y > -1 else "Charcoal"
mantle = solid(mantle_in, (-3.5, -8, -3), (3.5, 1, 3), c, mantle_skin)
torso = {b: v for b, v in mantle.items() if b[1] >= -9}; tail = {b: v for b, v in mantle.items() if b[1] < -9}
m.part("Head", (0, .4, -.3)); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, -4.5, 0))
def mark(part, cells, side, test, name):
    """A drawing in thin plates that follow the steps of the body, half the size of its blocks. side: "x" is both flanks, "z" is the top. test: (y, up or out)."""
    q = c / 2; high = {}; out = {}
    for i, j, k in cells:
        a, v = ((j, k), i) if side == "x" else ((j, i), k); high[a] = max(high.get(a, -99), v)
    for (j, b), v in high.items():
        for u in (0, 1):
            for w in (0, 1):
                if test((2 * j + u + .5) * q, (2 * b + w + .5) * q):
                    if side == "x": out[(v + 1) * 5, 2 * j + u, 2 * b + w] = name; out[-(v + 1) * 5 - 1, 2 * j + u, 2 * b + w] = name
                    else: out[2 * b + w, 2 * j + u, (v + 1) * 5] = name
    m.grid(part, out, (c / 5, q, q) if side == "x" else (q, q, c / 5))
def glass(y, v): return abs(v) < 1.5 and abs(y + 2.5) < .27 + .8 * max(0, abs(v) - .25)
for side in "xz": mark("Torso", torso, side, glass, "Red")
m.grid("Torso", torso, (c, c, c)); m.grid("Tail", tail, (c, c, c))
m.grid("Tail", solid(mantle_in, (-1.5, -10, -1.5), (1.5, -8, 1.5), c / 2, "Charcoal"), (c / 2,) * 3)

# ---- head: a dark face under a pointed hood. Its front edge dips between the eyes, so it scowls
h = .4
FACE = [(.4, -1.5, 1.2, 1.4), (1.0, -2.2, 1.6, 1.85), (2.0, -2.6, 1.6, 2.0), (2.8, -2.6, 1.0, 1.7), (3.4, -2.4, .3, 1.15), (3.8, -2.0, -.4, .6)]
face = hull(FACE, h, lambda x, y, z: "CharcoalDeep" if z < -1.8 else "Charcoal", power=2.5)
eyes(m, "Head", face, h, at=(1.4, 2.8, -.9), out=(.74, .67, 0), size=1.9, skin="CharcoalDeep", colors={"D": "Ink", "R": "Glow", "H": "Hot", "W": "White"},
     pattern=["D D D D D . . .", "D D D D D D D .", "D D R R R D D D", "D R R H H R R D", "D R R W H R R D", "D D R R R R D D", ". D D D D D D .", ". . D D D D . ."])
HOOD_W = [(.4, 2.1), (1.2, 2.4), (2.2, 2.15), (3.0, 1.65), (3.7, 1.15), (4.4, .45)]; HOOD_T = [(.4, 3.1), (1.2, 3.6), (2.0, 3.1), (3.0, 1.9), (3.7, 1.0), (4.4, .1)]
def brow(x, y): return -1.05 + .98 * abs(x) if y > 1.75 else -.2 if y < 1.3 else .2      # low between the eyes, high over them, and a flap behind
def hood_in(x, y, z):
    w, t = on(HOOD_W, y), on(HOOD_T, y); return .4 < y < 4.4 and z > brow(x, y) and z < t and abs(x) <= w * (1 - max(0, (z - .4) / (t - .4)) ** 1.15 if t > .4 else 1)
def hood_skin(x, y, z):
    i, k = math.floor(abs(x) / h), math.floor(z / h); level = k + i * 3 // 4
    if i < 1 and -1 <= k < 2 and y > 3 or y > 1.6 and (level == 3 and i < 4 or level == 5 and i < 3): return "Red"      # a mark over the beak, and two arrows above it
    return "PurpleLight" if z > 2.8 or z < brow(x, y) + h else "Purple"
hood = {b: v for b, v in solid(hood_in, (-3, .4, -1.5), (3, 4.8, 3.4), h, hood_skin).items() if b not in face}
m.grid("Head", {**face, **hood}, (h, h, h))

# ---- arms: dark, thinner toward a pointed red tip, with red spots on the inside and small barbs on top
e = .36
def arm(path, top, side):
    P = [Vector(p) / e for p in path]; walk = [0]
    for p, q in zip(P, P[1:]): walk.append(walk[-1] + (q - p).length)
    near, long, last = {}, walk[-1], None
    for n, (p, q) in enumerate(zip(P, P[1:])):
        steps = int((q - p).length * 4)
        for t in range(steps):
            o = p.lerp(q, t / steps); far = (walk[n] + (walk[n + 1] - walk[n]) * t / steps) / long; wide = 3 if far < .45 else 2 if far < .9 else 1
            lo = [round(v - wide / 2) for v in o]; stops = [lo]
            if wide == 1 and last:                                            # a thin tip moves one side at a time, so its blocks stay joined
                stops = [[lo[0] if d >= 0 else last[0], lo[1] if d >= 1 else last[1], lo[2] if d >= 2 else last[2]] for d in range(3)]
            for s_ in stops:
                for d in range(wide ** 3):
                    b = (s_[0] + d % wide, s_[1] + d // wide % wide, s_[2] + d // wide ** 2)
                    if b not in near: near[b] = (far, b[2] - s_[2] == wide // 2)
            last = lo
    cells = {}
    for b, (far, middle) in near.items():
        i, j, k = b; beat = far * long % 6
        if far > .82: v = "Red" if (i, j, k - 1) in near or far > .9 else "RedDeep"
        elif middle and far > .1 and beat < 2.4 and (i - 1, j, k) not in near: v = "Coral"
        else: v = top if (i, j, k + 1) not in near else "CharcoalDeep" if (i, j, k - 1) not in near else side
        cells[b] = v
    for q in range(1, int(long / 5)):
        want = (q + .7) * 5 / long
        if want < .8: b = min((b for b in near if (b[0], b[1], b[2] + 1) not in near), key=lambda b: abs(near[b][0] - want) - .002 * b[2]); cells[b[0], b[1], b[2] + 1] = "Red"
    return cells
for n, path in enumerate(ARMS):
    x, y, z = path[0]; cells = arm(path, *(("Purple", "Charcoal") if n % 2 else ("PurpleLight", "Purple")))      # every other arm is lighter, so they stay apart
    m.part(f"RightArm{n + 1}", (x, y, z)); m.grid(f"RightArm{n + 1}", cells, (e, e, e))
    m.part(f"LeftArm{n + 1}", (-x, y, z)); m.grid(f"LeftArm{n + 1}", mirrored(cells), (e, e, e))
