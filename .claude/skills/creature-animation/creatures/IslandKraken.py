"""Island Kraken, a slate octopus that carries a mossy island with rocks and pine trees. Sheet 08-Unknown-5000m/67-69.png, row 3."""
# The arms, front to back, for the right side: tentacle number, direction in degrees (0 is right, 90 is forward), then its partner on the left.
ARMS = ((1, 61, 4), (2, 21, 3), (8, -19, 5), (7, -59, 6))


def KIND(r):
    """A slow, heavy Kraken. Every arm lifts and sways in line with the way it points, and one long wave runs around the ring,
    so neighbors always move almost together and never cross."""
    Z, fins = r["Z"], []
    for n, a, other in ARMS:
        for i, turn in ((n, a), (other, 180 - a)):
            d = Vector((math.cos(math.radians(turn)), math.sin(math.radians(turn)), 0)); late = math.radians(turn)
            fins.append(r["limb"](f"Tentacle{i}", "Body", d, [(d.cross(Z), 3, 3, late), (Z, 3, 1.5, late + 1.5)], bones=4, lag=.75))
    return dict(spine=["Head", "Body"], wave=.5, turn=(2, 1.5, 1.5), lobes=None, seconds=3.8, bob=.3, roll=1.5, fins=fins)


m = StudModel("IslandKraken", [("Slate", "6B7092", True), ("SlateDeep", "50546F", True), ("SlateLight", "868BAC", True), ("Moss", "86B81C", True), ("MossDeep", "648F1C", True), ("MossLight", "A5D42C", True),
    ("Rock", "786862", True), ("RockDeep", "5C4F50", True), ("RockLight", "9C8C86", True), ("Snow", "DDD2CC", True), ("Pine", "257A4B", True), ("PineDeep", "185A3B", True), ("Cream", "FEEAC8", False),
    ("Dark", "3B1D14", False), ("Eye", "FFDC22", False), ("EyeDeep", "F79A12", False)], OUT)
c = 1.15; s = (c, c, c); S = 12.5
Y = lambda px: (330 - px) / S            # sheet pixels to studs, side view. 0 is the middle of the arms, on the ground
Z = lambda py: (1000 - py) / S


def on(table, v): return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])


# ---- body: slate at the face, brown rock below the island
CHUNKS = [(4, 1, 8, 1), (7, -4, 13, 0), (8, -5, 8, 2), (6, -9, 11, 1), (8, -11, 14, 0), (3, -13, 9, 2), (5, -15, 13, 1), (2, -8, 5, 0), (6, -1, 11, 2), (1, -17, 13, 0)]
def skin(x, y, z):
    if y > 1.5 or y > -2.5 and z < 9: return "SlateDeep" if z < 7 or abs(x) < 1 and y < 6 else "Slate"
    return ("Rock", "RockDeep", "SlateDeep")[min(CHUNKS, key=lambda q: (abs(x) - q[0]) ** 2 + (y - q[1]) ** 2 + (z - q[2]) ** 2)[3]]
body = hull([(9, 5, 14.6, 2.8), (8, 3, 16, 4), (5.5, 0, 17, 5.2), (2, -1.4, 17, 5.8), (-2, -1.4, 17, 6.4), (-6, 1, 17, 7.4), (-10, 5.4, 17, 7.2), (-13, 9, 17, 6.2), (-15.6, 12, 16.6, 4.2), (-16.6, 14, 16, 2.6)], c, skin, power=2.6)

# ---- island: a moss cap over the rock. Its rim hangs down in stepped drips
WIDE = [(-19.4, 3), (-17.6, 6), (-14, 9.3), (-9, 10.6), (-5, 10.3), (-1.5, 8.6), (1.5, 6), (4.5, 3.8), (7, 2.4)]
TOP = [(-18, 16.4), (-14, 18), (-9, 19.4), (-4, 19.2), (0, 18.2), (4, 17), (9, 15.6)]
def edge(x, y): return abs(x) / on(WIDE, y) if -19.4 < y < 7 else 9
def height(x, y): return on(TOP, y) - 3.4 * edge(x, y) ** 2.4 * on([(-5, 1), (6, .4)], y)
DRIPS = [2, 4, 1, 5, 2, 4, 1, 5, 2, 4]
cap = {(i, j) for i in range(-11, 11) for j in range(-19, 9) if edge((i + .5) * c, (j + .5) * c) < 1}
island = {}
for i, j in cap:
    x, y = (i + .5) * c, (j + .5) * c; high = round(height(x, y) / c); rim = any((i + a, j + b) not in cap for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))); low = high - 2
    if rim:
        walk = math.atan2(abs(x), y + 6) / math.pi * len(DRIPS); part = walk % 1; low = high - 1 - round(DRIPS[int(walk) % len(DRIPS)] * (.55 if y > -3 else 1) * (1 - abs(2 * part - 1)) ** .7)      # shorter at the front, so the face shows
        if y > 4.8: low = high - (3 if abs(x) < 1 else 1)
    patch = (math.floor(abs(x) / 2 + y / 5) + math.floor(y / 3)) % 3
    for k in range(low, high): island[i, j, k] = "MossDeep" if rim and k < high - 1 and k > low else "Moss" if rim and k < high else ("Moss", "MossLight", "Moss")[patch]
body = {b: v for b, v in body.items() if b not in island and ((b[0], b[1]) not in cap or b[2] < round(height((b[0] + .5) * c, (b[1] + .5) * c) / c))}

# ---- face: angry eyes under heavy brows, and a long stone beak
m.part("Head", (0, 1, 11))
eyes(m, "Head", body, c, at=(3.8, 6.6, 11.6), out=(.68, .73, 0), size=4.2, skin="Dark", colors={"K": "Dark", "Y": "Eye", "O": "EyeDeep"},
     pattern=["K K K . . . . . . .", "K K K K K . . . . .", "K K Y Y K K K . . .", "K O Y Y Y Y K K K .", "K O Y Y Y Y Y Y K K", "K K O O Y Y Y O K K", ". K K K O O O K K .", ". . . K K K K K . ."])
m.grid("Head", {**body, **island}, s)
b = 1.
def plate(at, along, up, poly, color, thick):
    f = frame(at, along, up); cells = flat(poly, b, color, thick)
    for q in (f, MIRROR @ f): m.grid("Head", cells, (b, b, b), q)
plate((.2, 9.7, 14.4), (.62, -.66, .26), (-.2, .1, 1), [(0, -1), (0, 2), (3, 2), (7, 2), (7, 1), (6, 0), (3, -1)], lambda u, v: "SlateLight" if v > (1 if u > 3 else 0) else "Slate", 3)
beak = {}
for k in range(0, 13):
    z = (k + .5) * c; w = on([(-1, .7), (4, 1.6), (6, 2.4), (11, 3), (14, 1.8)], z); y = on([(0, 8.6), (8, 9.8), (14, 9.8)], z)
    for i in range(-3, 3):
        for j in range(4, 10):
            if abs(i + .5) * c < w and y - 3 < (j + .5) * c < y + .6 - c * (i not in (-1, 0)): beak[i, j, k] = "SlateLight" if i in (-1, 0) else "Slate"
m.grid("Head", {q: v for q, v in beak.items() if q not in body}, s)

# ---- on top: a snowy peak, boulders and pine trees
def ground(x, y): return round(height(x, y) / c) * c
peak = {}
for k in range(7):
    r = 4.5 - k * .56
    for i in range(-5, 5):
        for j in range(-5, 5):
            x, y = i + .5, j + .5
            if max(abs(x), abs(y), (abs(x) + abs(y)) / 1.45) < r: peak[i, j, k] = "Snow" if k > 3 or k == 3 and (i // 2 + j // 2) % 2 else "RockLight" if (i // 2 + j // 2) % 2 else "Rock"
m.grid("Head", peak, s, Matrix.Translation((0, -8, ground(0, -8) - 1)))
for x, y, r, h in ((3.9, -5.4, 2, 3), (-4.6, -11, 2, 3), (0, -1.5, 2, 2)):
    m.grid("Head", {(i, j, k): "RockLight" if k == h - 1 else "Rock" for i in range(-r, r) for j in range(-r, r) for k in range(h) if not (r > 1 and (i in (-r, r - 1)) and (j in (-r, r - 1)))}, s, Matrix.Translation((x, y, ground(x, y) - .8)))
def tree(x, y, t=1., tall=1):
    z = ground(x, y) - .1; cells = {(i, j, k): "Dark" for i in (-1, 0) for j in (-1, 0) for k in (0,)}
    for k, w in enumerate((2, 2, 1, 1) if tall else (2, 1, 1)):
        for i in range(-w, w):
            for j in range(-w, w):
                if not (k and w == 2 and i in (-2, 1) and j in (-2, 1)): cells[i, j, k + 1] = "PineDeep" if k % 2 == 0 else "Pine"
    m.grid("Head", cells, (t, t, t), Matrix.Translation((x, y, z)))
for x, y, tall in ((3.4, .6, 0), (-4, 0, 1), (6.4, -10, 1), (-7, -5.6, 1), (3.6, -14.6, 0)): tree(x, y, tall=tall)

# ---- eight long arms, half of the creature. Each is drawn flat, as (out, up, thickness), then tilted so its curl shows from the side and from the top
e = 1.52
def arm(path):
    dirs = [(Vector(p[:2]), Vector(q[:2]), p[2], q[2]) for p, q in zip(path, path[1:])]
    def color(x, y, z):
        q = Vector((x, y)); best = (9, 0)
        for a, d, ra, rb in dirs:
            v = d - a; t = min(1, max(0, (q - a).dot(v) / v.length_squared)); o = q - a - v * t; best = min(best, (o.length, (v.x * o.y - v.y * o.x) / v.length / (ra + (rb - ra) * t)))
        return "SlateLight" if best[1] > .45 else "Slate" if best[1] > -.4 else "SlateDeep"
    return tube([(a, b, 0, r) for a, b, r in path], e, color)
def suckers(path, first=9):
    """One row along the lower edge, each as wide as the arm allows, nearly touching the next: (place, size)."""
    out = []; walk = 0; want = first
    for p, q in zip(path, path[1:]):
        a, d = Vector(p[:2]), Vector(q[:2]) - Vector(p[:2]); n = d.length
        while want < walk + n and p[2] > 1.2:              # the thin tips stay bare, so the curls read
            t = (want - walk) / n; thick = p[2] + (q[2] - p[2]) * t; w = max(1.4, min(3, thick * 1.15)); out.append((a + d * t + Vector((d.y, -d.x)) / n * (thick - w * .5 - .1), w)); want += w * 1.68
        walk += n
    return out
LOW = [(0, 0, 3.8), (4.2, 0.6, 3.65), (8.6, -1.4, 3.25), (12.8, -4.8, 2.85), (17, -6.6, 2.45), (21.2, -5.8, 2.05), (24.8, -2.4, 1.7), (25.8, 2.2, 1.4), (23.4, 5.4, 1.15), (20.2, 4.6, 1), (19.8, 2.4, 0.9)]        # the front arms: down below the eyes, then far ahead
HIGH = [(0, 0, 3.8), (4, 3.2, 3.65), (8.4, 3.4, 3.25), (12.4, -0.4, 2.85), (16, -5, 2.45), (20, -6.6, 2.05), (23.8, -4, 1.7), (25, 0.6, 1.4), (22.8, 4, 1.15), (19.6, 3.4, 1), (19, 1.2, 0.9)]          # the others arch up first
for (n, a, other), path, r, z, lean, k, mid, u0 in zip(ARMS, (LOW, HIGH, HIGH, HIGH), (5, 3, 3, 3), (3, 3.2, 2.7, 2.8), (.55, .6, .6, .6), (1, 1, -1, -1), (.5, 1, -3, -6), (11, 6, 10, 6)):
    a = math.radians(a); d = Vector((math.cos(a), math.sin(a), 0)); at = Vector((d.x * r, d.y * r + mid, z)); way = Vector((-d.y, d.x, 0)) * k; f = frame(at, d, Vector((0, 0, 1)) + way * lean)
    cells = arm(path); top = {}                                      # a patch of moss on top, with stepped drips
    for i, j, q in cells:
        if (i + .5) * e < 20: top[i, q] = max(top.get((i, q), -99), j)
    for (i, q), j in top.items():
        if u0 < (i + .5) * e < u0 + 5:
            for depth in range(2 + (i + q) % 2): cells[i, j - depth, q] = ("MossLight", "Moss", "MossDeep")[depth]
    for name, flip in ((f"Tentacle{n}", False), (f"Tentacle{other}", True)):
        g = MIRROR @ f if flip else f; m.part(name, (-at.x if flip else at.x, at.y, at.z)); m.grid(name, cells, (e, e, e), g)
        for p, w in suckers(path):
            ks = [q[2] for q in cells if abs((q[0] + .5) * e - p.x) < .6 * e and abs((q[1] + .5) * e - p.y) < .6 * e]
            for face, sign in (((max(ks) + 1) * e, 1), (min(ks) * e, -1)):
                m.grid(name, {(0, 0, 0): "Cream"}, (w, w, .4), g @ Matrix.Translation((p.x - w / 2, p.y - w / 2, face - .2)))
                m.grid(name, {(0, 0, 0): "Rock"}, (w * .4, w * .4, .3), g @ Matrix.Translation((p.x - w * .2, p.y - w * .2, face + (0 if sign > 0 else -.3))))

# ---- the whole model a little smaller, to stay within 45 studs
SMALL = .705
for name, (pivot, grids) in m.parts.items():
    m.parts[name] = (pivot * SMALL, [(cells, scale * SMALL, Matrix.Translation(f.translation * SMALL) @ f.to_3x3().to_4x4()) for cells, scale, f in grids])
