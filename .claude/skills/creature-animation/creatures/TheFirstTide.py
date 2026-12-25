"""The First Tide, a star turtle that carries the first island and its cherry tree in a glass flower on its back.
Sheet 09-Secret-and-Forgotten/85-87-Forgotten.png, row 2."""
BEATS = 4
SMALL = .95                                            # everything below is written a little bigger, then scaled to 42 studs
RISE = 3.9                                             # studs the island climbs
FEATHERS, CLOUDS, PANES, FALLS, PETALS = [], [], [], [], []


def KIND(r):
    """Slow wing strokes. Once per loop the world wakes: the glass opens like a flower, the island climbs out, the tree lifts its boughs,
    and the crown and the feathers spread wide. The gold ring never stops turning."""
    X, Y, Z, limb, hinge, path, smooth = (r[k] for k in ("X", "Y", "Z", "limb", "hinge", "path", "smooth"))
    open_ = path(BEATS, (.3, 0), (.62, -.05), (1.45, 1), (2.35, 1), (3.3, -.03), (3.65, 0))          # glass, first
    climb = path(BEATS, (.4, 0), (.75, -.07), (1.75, 1.04), (2.0, 1), (2.4, 1), (3.5, -.03), (3.8, 0))
    lift = path(BEATS, (.7, 0), (1.0, -.25), (1.75, 1), (2.45, .9), (3.05, -.22), (3.6, 0))             # boughs, late, with a sway after
    proud = path(BEATS, (.5, 0), (.8, -.12), (1.5, 1), (2.4, 1), (3.2, -.08), (3.6, 0))               # crown, feathers and head
    def steady(f): f.steady = True; return f

    fins = [hinge("Shell", "Body", Z, []), hinge("Face", "Head", Y, [(X, 13, .2, proud), (X, 2.5, .8), (Z, 5, .3), (Y, 2.5, 1.2)])]
    for side, m in (("Right", 1), ("Left", -1)):
        fins.append(hinge(side + "Horn", "Face", -Y, [(Z, 20 * m, 0, proud), (X, -10, 0, proud), (Z, 2 * m, 1.6)]))
    fins.append(hinge("Crest", "Face", -Y, [(X, -20, .3, proud), (X, 2, 1.8)]))

    # the world on its back
    fins.append(hinge("Island", "Body", Z, [(Y, 1.2, .5), (X, 1.2, 2)], slides=[(Z, RISE, 0, climb), (Z, .14, .9, math.sin)]))
    for name, axis, out, late in CLOUDS:
        fins.append(hinge(name, "Island", Z, [(axis, 12, late * .35, lift), (axis, 2.6, late), (Z, 2.5, late * 1.3 + 1)], slides=[(Vector(out), .55, late * .35, lift)]))
    for name, axis, late in PANES: fins.append(hinge(name, "Body", Z, [(axis, 10 if name in ("Pane2", "Pane3") else 16, late, open_), (axis, .8, late * 3)]))
    fins.append(hinge("Ring", "Body", Z, [(RING_AXIS, 360, 0, r["spin"](BEATS, 1))]))

    def drop(x):                                       # how far the water falls now, from the lip into the pool
        return LIP + RISE * climb(x) + .5
    def belt(shift, axis):
        """A piece of water on a closed track: down the fall, in under the pool, up inside the rock and out again. Only the way down shows."""
        def wave(x):
            t = (x / math.tau + shift) % 1; deep = drop(x)
            down = t / .7 if t < .7 else 1 if t < .8 else 1 - (t - .8) / .12 if t < .92 else 0
            back = 0 if t < .7 else (t - .7) / .1 if t < .8 else 1 if t < .92 else 1 - (t - .92) / .08
            return -deep * down ** 1.25 if axis == "down" else back
        return steady(wave)
    for name, m, shift, inward in FALLS:
        fins.append(hinge(name, "Island", Z, [], slides=[(Z, 1, 0, belt(shift, "down")), (X, -m * inward, 0, belt(shift, "back"))]))
    for side, m in (("Right", 0), ("Left", 1.7)): fins.append(hinge(side + "Foam", "Shell", Z, [(X, 3, m * 2)], slides=[(Z, .16, m, math.sin)]))

    def fall(shift, start, land, what):
        """A petal on a closed track: out of the blossoms, drifting down to the pool, then back up inside the rock and the trunk."""
        def wave(x):
            t = (x / math.tau / BEATS * 2 + shift) % 1; up = RISE * climb(x); low = Vector((land[0], land[1], -.7 - up)); core = Vector((0, 0, -.7 - up)); top = Vector((0, 0, start[2])); s = Vector(start)
            if t < .74:
                k = t / .74; p = s.lerp(low, k); p.z = s.z + (low.z - s.z) * k ** 1.15; e = math.sin(math.pi * k); a = math.tau * 1.6 * k
                p += Vector((land[1], -land[0], 0)).normalized() * math.sin(a) * e * .9
            elif t < .83: p = low.lerp(core, (t - .74) / .09)
            elif t < .93: p = core.lerp(top, (t - .83) / .1)
            else: p = top.lerp(s, (t - .93) / .07)
            return (p - s)[what]
        return steady(wave)
    for name, shift, start, land in PETALS:
        fins.append(hinge(name, "Island", Z, [(Y, 60, shift * 7), (X, 45, shift * 5)], slides=[(a, 1, 0, fall(shift, start, land, i)) for i, a in enumerate((X, Y, Z))]))

    # wings: a slow, deep stroke that runs out to the tip. The feathers follow late, and fan out when the world wakes
    fins += r["pair"](limb, "Flipper", "Body", X, [(Y, -17, -6, 0), (X, 5, 2, 1.4), (Z, 5, 1.5, .8)], lag=.7)
    fins += [limb("RightBackFlipper", "Body", X, [(Z, 8, 4, 0), (Y, -7, -4, 1)], bones=2), limb("LeftBackFlipper", "Body", -X, [(Z, 8, 4, 0), (Y, 7, 4, 1)], bones=2)]
    for name, parent, normal, along, order, fan in FEATHERS:
        fins.append(hinge(name, parent, -Y, [(normal, fan, .12 * order, proud), (along, 5.5, 1.5 + .35 * order), (normal, 2.5, 2 + .5 * order)]))
    fins.append(limb("Tail", "Body", -Y, [(Z, 7, 6, .6), (X, 5, 3, 0)], bones=2))
    for part in fins:
        for b in part["bones"]:
            if b.get("slides"): b["slides"] = [(a, studs * SMALL, late, w) for a, studs, late, w in b["slides"]]
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), head=[(X, 2.5, 1.2), (Z, 3.5, .4)], lobes=None, seconds=2.1, beats=BEATS, bob=.45, roll=2, fins=fins)


m = StudModel("TheFirstTide", [("Navy", "20265C", True), ("Nebula", "3C4688", True), ("Gold", "F4B324", True), ("GoldDeep", "CC8413", True), ("GoldLight", "FFDA62", True), ("White", "FBF4EC", True), ("Cream", "DCCDBF", True),
    ("IceLight", "D6F5FF", False), ("Ice", "6FD6FF", False), ("IceDeep", "2FA2EA", False), ("PinkLight", "FFD3E8", True), ("Pink", "FF9ACB", True), ("PinkDeep", "EC6BAE", True), ("Grass", "63B545", True), ("GrassLight", "93D65A", True), ("Bark", "74432F", True)], OUT)
# Studs. The middle of the dome is at x 0, y 0, and the pool in the shell is at z 0.
T = lambda *p: Matrix.Translation(p)
def on(table, v): return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])
def rnd(*k): return math.sin(sum((v + 3.7) * w for v, w in zip(k, (12.9898, 78.233, 37.719, 11.13)))) * 43758.5453 % 1


def sweep(path, e, color):
    """Square steps along a path of (x, y, z, blocks thick). color: a function of how far along it is, 0 to 1."""
    cells = {}; pts = [(Vector(p[:3]), p[3]) for p in path]; total = sum((b[0] - a[0]).length for a, b in zip(pts, pts[1:])); done = 0
    for (a, na), (b, nb) in zip(pts, pts[1:]):
        long = (b - a).length; steps = max(2, int(long / e * 4))
        for t in range(steps + 1):
            t /= steps; n = max(1, round(na + (nb - na) * t)); lo = [round(v / e - n / 2) for v in a.lerp(b, t)]
            for i in range(n):
                for j in range(n):
                    for k in range(n): cells[lo[0] + i, lo[1] + j, lo[2] + k] = color((done + long * t) / total)
        done += long
    return cells


def star(part, at, along, up, wide, tall, e, gem=.4, layers=1, sides=(0,)):
    """A four-pointed gold star with an ice gem, lying flat on a surface. e: block size."""
    f = frame(at, along, up); cells = {}; n = lambda v: math.ceil(v / e)
    for i in range(-n(wide), n(wide)):
        for j in range(-n(tall), n(tall)):
            u, v = abs(i + .5) * e / wide, abs(j + .5) * e / tall; d = u ** .68 + v ** .68
            if d > 1.03: continue
            if u + v < gem:
                cells[i, j, 0] = "IceLight" if (i + j) % 2 and u + v < gem * .5 or i < 0 and j >= 0 else "Ice" if i < 0 or j >= 0 else "IceDeep"; continue
            tone = "GoldLight" if (j >= 0) == (i < 0) else "Gold"
            for k in range(layers): cells[i, j, k] = tone if u + v >= gem + .1 or k < layers - 1 else "Gold"
    for s in sides: m.grid(part, cells, (e, e, .7), MIRROR @ f if s else f)


# ---- shell: a star-blue bowl with a pool on top, a cream belly, and a gold crown with eight peaks, one behind each pane of glass
c = 1.2; s = (c, c, c); RX, RY = 10.4, 11.2
STARS = [(9, 5, -1.5), (9.5, -5, -2.5), (7.5, 8.5, -2.5), (6.5, -8.5, -1.5), (3.5, -10.5, -2.5)]
def bowl(x, y, z):
    q = math.hypot(x / RX, y / RY)
    if .96 < q <= 1.09:
        a = math.degrees(math.atan2(y / RY, abs(x) / RX)); peak = 1 - abs(((a + 90) % 45) - 22.5) / 22.5      # 1 at a peak, 0 at a dip
        return -3.7 + 2.4 * peak < z < .5 + 4.6 * max(0, peak - .2)
    return z < 0 and q <= max(0, 1 - (-z / 6.6) ** 2.3) ** .5
def shell(x, y, z):
    q = math.hypot(x / RX, y / RY)
    if q > .93 and z > -3.4 and (q > .96 or z > 0):
        a = math.degrees(math.atan2(y / RY, abs(x) / RX)); peak = 1 - abs(((a + 90) % 45) - 22.5) / 22.5
        if abs(y) < 3.8 and abs(x) > 8 and -3 < z < 2.2 and bowl(x, y, z + c): return "Navy"                      # a dark field, so the big star stands out
        return "GoldLight" if z > 2.2 and not bowl(x, y, z + c) else "GoldDeep" if not bowl(x, y, z - c) and z < 0 else "Navy" if peak > .55 and 0 < z < 2.2 and bowl(x, y, z + c) else "Gold"
    if z > -c:
        w = math.hypot(x, y * .95); return "IceLight" if 7.2 < w < 8 and rnd(round(math.atan2(y, x) * 3)) > .45 else "Ice" if w < 7 or w > 8.9 and rnd(round(math.atan2(y, x) * 4), 2) > .6 else "IceDeep"
    if z < -3.1: return "Cream" if (y + 33) % 4.4 < 1.1 else "White"
    if any(abs(abs(x) - a) < .6 and abs(y - b) < .6 and abs(z - d) < .6 for a, b, d in STARS): return "GoldLight"
    return "Nebula" if math.sin(y * .7 + abs(x) * .5) + math.sin(z * 1.3 - y * .4) > .75 else "Navy"
m.part("Shell", (0, 0, 0)); m.grid("Shell", solid(bowl, (-13, -14, -7), (13, 14, 6), c, shell), s)
star("Shell", (10.75, 0, -.5), (0, 1, 0), (0, 0, 1), 3.5, 5.0, .7, gem=.42, sides=(0, 1))
star("Shell", (0, 12.0, 2.7), (-1, 0, 0), (0, -.93, .36), 3.1, 3.8, .75, gem=.5)
# the pool's edge, where the glass grows out of the gold
for side, q in (("Right", 1), ("Left", -1)):
    m.part(side + "Foam", (q * 7.1, 0, 0)); cells = {}
    for y in (-2.4, 2.4):
        for i, j, k, h in ((0, -1, 0, 2), (0, 0, 0, 1), (0, 1, 0, 2), (1, 0, 0, 1)):
            for t in range(h + 1): cells[i, j + round(y / .8), t - 1] = "IceLight"
    m.grid(side + "Foam", cells, (.8, .8, .45), T(6.75, 0, -.05) if q > 0 else MIRROR @ T(6.75, 0, -.05))

tail = flat([(0, -2.4), (0, 2.4), (1.6, 2.2), (3, 1.3), (5.2, 0), (3, -1.3), (1.6, -2.2)], .7, lambda a, b: "Navy" if abs(b) < .75 and a < 2.6 else "GoldLight" if a > 3.6 else "Gold", 1)
m.part("Tail", (0, -10.6, -1.4)); m.grid("Tail", tail, (.7, .7, .7), frame((0, -10.8, -1.1), (0, -1, -.16), (1, 0, 0)))

# ---- neck: night blue above, cream plates below, a gold ribbon down each side
n_ = 1.05
def hide(x, y, z):
    a = abs(x); line = on([(8, -1.6), (12, -1.4), (16, -.2), (20, .5)], y)
    if z < line - .9: return "Cream" if (z + y * .35 - a * .6 + 40) % 2.8 < .85 else "White"
    if z < line: return "Gold"
    if rnd(round(a / n_), round(y / n_), round(z / n_)) > .945: return "GoldLight"
    return "Nebula" if math.sin(y * .9 + a) + math.sin(z * 1.6 - y * .5) > .8 else "Navy"
m.part("Head", (0, 12.5, -.4)); m.grid("Head", hull([(9, -4.7, .4, 4.6), (11, -4.9, 1.1, 4.7), (14, -4.1, 1.7, 3.9), (17, -2.8, 2.5, 3.2), (20, -1.4, 3, 2.7)], n_, hide), (n_, n_, n_))

# ---- head: a calm, noble face under a gold helmet that comes down to the beak
e = .84; E3 = (e, e, e)
ROWS = [(16.4, -1.4, 3.8, 2.6), (18.6, -2.3, 5.2, 3.9), (21, -2.6, 5.6, 4.4), (23, -2.2, 5.0, 4.0), (24.8, -1.5, 3.9, 2.9), (26.4, -.6, 2.6, 1.6)]
def lip(y): return on([(17, 1.2), (18.6, .5), (20.5, -.3), (24, -.4), (25.6, .5)], y)
def face(x, y, z):
    a = abs(x)
    if z < lip(y) - .4: return "White" if z > lip(y) - 1.3 or y > 25 else "Cream"
    if rnd(round(a / e), round(y / e), round(z / e)) > .955 and (y < 20 or z < 0): return "GoldLight"
    return "Nebula" if math.sin(y * 1.5 + a) + math.sin(z * 2) > 1 else "Navy"
skull = hull(ROWS, e, face, power=2.8)
m.part("Face", (0, 18, .6))
ALMOND = ["D D D . . . .", "D B B D D D .", "D B L W B B D", ". D B L W B D", ". . D D D D ."]      # back to front, drawn for the right eye
eyes(m, "Face", skull, e, at=(3.2, 22.7, 1.5), out=(.8, .6, .04), size=2.6, pattern=[" ".join(q.split()[::-1]) for q in ALMOND], colors={"D": "IceDeep", "B": "Ice", "L": "IceLight", "W": "White"})
m.parts["Face"] = (m.parts["Face"][0], [({b: v for b, v in q.items() if b[2] == 0}, Vector((k.x, k.y, .5)), f @ T(0, 0, .1 - .5)) for q, k, f in m.parts["Face"][1]])      # one deep block per pixel
def helm(x, y, z):
    a = abs(x); brow = on([(16, 4.3), (18.5, 3.4), (20.5, 3.3), (23, 3.2), (25, 2.5), (27, 1.0)], y)
    if y > 23: brow = min(brow, on([(0, -.2), (.8, .5), (1.6, 2.2)], a) + (27 - y) * .55)
    if z < brow or y < 17 + a * .35: return None
    if 18.2 < y < 22.8 and z > brow + 1 and 1 < a < 3.2: return None              # a window of night sky on each side of the ridge
    return "GoldLight" if a < 1 and y < 23.6 else "GoldDeep" if z < brow + .75 and a > 1.5 else "Gold"
over = hull([(17, 0, 4.7, 3.4), (18.6, -1, 6.0, 4.7), (21, -1.2, 6.4, 5.2), (23, -1, 5.8, 4.8), (24.8, -.8, 4.7, 3.7), (26.4, -.4, 3.4, 2.4), (27.2, .2, 2.6, 1.6)], e, helm, power=2.8)
m.grid("Face", {**skull, **over}, E3)
star("Face", (0, 24.1, 4.75), (-1, 0, 0), (0, -.86, .5), 1.7, 2.6, .5, gem=.5)
gild = lambda t: "GoldDeep" if t < .12 else "Gold" if t < .6 else "GoldLight"
horn = {**sweep([(3.6, 21, 4.0, 2), (4.6, 18.6, 4.9, 2), (5.6, 16.8, 6.0, 2), (6.7, 15.6, 7.4, 1)], .8, gild)}
for side, q in (("Right", 1), ("Left", -1)): m.part(side + "Horn", (q * 3.2, 20.6, 3.8)); m.grid(side + "Horn", horn if q > 0 else mirrored(horn), (.8, .8, .8))
m.part("Crest", (0, 20.6, 5)); m.grid("Crest", {(i, j, k): v for (_, j, k), v in upright([(21.8, 5.8), (20.2, 7.2), (18, 8.1), (15.2, 10), (16.4, 7.2), (17.6, 5.2), (19.5, 4.6)], .72, lambda y, z: "GoldLight" if z > 6 + (21 - y) * .52 else "Gold").items() for i in (0,)}, (.9, .72, .72), T(-.45, 0, 0))

# ---- wings: a gold arm with a window of night sky, and long white feathers behind it
w_ = 1.13
def smoothline(pts, n=6):
    """A soft curve through the points."""
    P = [Vector(p) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; out = []
    for a, b, d, f in zip(P, P[1:], P[2:], P[3:]): out += [tuple(.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - f) * t * t + (3 * b - a - 3 * d + f) * t ** 3)) for t in (i / n for i in range(n))]
    return out + [tuple(P[-2])]
def wing(name, at, along, up, k, quills, bones):
    """k: size. quills: (where it grows on the arm, angle, length, width), outer one first."""
    f = frame(at, along, up); a_, u_, n = (Vector(f.col[i][:3]) for i in range(3))
    lead = smoothline([(-1, .4), (.6, 2.6), (3.4, 3.7), (7, 3.0), (10.2, 1.0), (13.2, -2.0)]); rear = smoothline([(13.2, -2.0), (9.6, -.7), (7.2, -.9), (4.6, -2.2), (2, -2.2), (-1, -1.6)])
    poly = [(x * k, y * k) for x, y in lead + rear]
    def edge(a, b): return min((Vector((a, b)) - Vector(p)).dot(Vector((a, b)) - Vector(p)) for p in fine) ** .5
    fine = [Vector(p).lerp(Vector(q), t / 4) for p, q in zip(poly, poly[1:]) for t in range(4)]
    def color(a, b):
        d = edge(a, b); top = b > on([(0, 0), (4, .9), (8, .8), (13, -1.6)], a / k) * k
        return ("Gold" if top else "GoldDeep") if d < (1.25 if top else .8) * (.7 + .3 * k) else "GoldLight" if rnd(round(a / w_), round(b / w_)) > .93 else "Nebula" if math.sin(a * 1.1) + math.sin(b * 1.7 + a) > .9 else "Navy"
    arm = flat(poly, w_, color, 1)
    while True:                                                                   # no stray blocks at the thin end
        loose = [q for q in arm if sum((q[0] + i, q[1] + j, 0) in arm for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))) < 2]
        if not loose: break
        for q in loose: del arm[q]
    both_sides(m, name, at, arm, (w_, w_, .9), f)
    mark = {(i, j, 0): "GoldLight" for i in range(-3, 4) for j in range(-3, 4) if abs(i) + abs(j) < 4 and (i * j == 0 or abs(i) == abs(j) == 1)}; z = .47 * k
    for h in (.85, .05):                                                        # a star on both faces
        q = f @ T(4.4 * k - z / 2, .9 * k - z / 2, h - .2)
        for sd, h_ in (("Right", q), ("Left", MIRROR @ q)): m.grid(sd + name, mark, (z, z, .4), h_)
    for i, (root, angle, long, wide) in enumerate(quills):
        a = math.radians(angle); way = a_ * math.cos(a) - u_ * math.sin(a); side = a_ * math.sin(a) + u_ * math.cos(a); foot = at_ = Vector(at) + a_ * root[0] * k + u_ * root[1] * k + n * (.3 - .3 * i)
        L, W = long * k, wide * k
        shape = smoothline([(0, W * .34), (L * .3, W * .5), (L * .7, W * .34), (L, -W * .3)], 5) + smoothline([(L, -W * .3), (L * .8, -W * .5), (L * .45, -W * .56), (0, -W * .36)], 5)
        def plume(p, q, L=L, W=W):
            low = on([(0, -.36), (.45, -.56), (.8, -.5), (1, -.3)], p / L) * W
            if p > L * .58 and q < low + 1.05 or p > L - 1.3: return "Gold"
            return "Cream" if q < low + 1.05 else "White"
        cells = flat(shape, w_, plume, 1); part = f"Quill{name}{i + 1}"; both_sides(m, part, foot, cells, (w_, w_, .5), frame(foot, way, side))
        parent = f"{name}{min(bones, 1 + int(root[0] / 12 * bones))}"; fan = -(5 + 7 * i)
        FEATHERS.append(("Right" + part, "Right" + parent, n, a_, i, fan)); FEATHERS.append(("Left" + part, "Left" + parent, Vector((n.x, -n.y, -n.z)), Vector((a_.x, -a_.y, -a_.z)), i, fan))
wing("Flipper", (7.2, 7.2, -2.2), (.76, -.38, -.54), (.05, .85, -.48), 1.12, [((6.5, .8), 24, 12.4, 4.6), ((4.6, -.2), 31, 11.2, 4.7), ((2.8, -.8), 40, 9.8, 4.7), ((1.2, -1), 53, 7.6, 4.4)], 3)
wing("BackFlipper", (6.8, -6.0, -2.2), (.64, -.6, -.48), (.3, .72, -.5), .8, [((6.5, .6), 24, 12, 5), ((4, -.2), 34, 10.6, 5), ((1.6, -.8), 48, 8.6, 5)], 2)

# ---- the glass flower: eight crystal panes that lean together into a dome, open at the top
p_ = .78; DOME = 11.5
for i in range(8):
    a = math.radians(22.5 + 45 * i); out = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-out.y, out.x, 0)); q = 1 / math.hypot(out.x / RX, out.y / RY) - .5; cells = {}
    bow = lambda z: round(q * (1 - min(1, max(0, z) / DOME) ** 3.3) ** (1 / 3.3) / p_)
    for h in range(-1, 13):
        z = (h + .5) * p_; wide = 1 if z < 4 else 0
        for u in range(-wide, wide + 1):
            for d in range(min(bow(z), bow(z + p_) + 1), bow(z) + 1): cells[d, u, h] = "Ice" if u == 0 and z < 6 else "IceLight"
    f = Matrix((out, side, Z_UP)).transposed().to_4x4() @ T(-p_, -p_ / 2, 0); m.part(f"Pane{i + 1}", out * (q - .2)); m.grid(f"Pane{i + 1}", cells, (p_, p_, p_), f); PANES.append((f"Pane{i + 1}", side, .1 * (i % 2)))

# ---- the ring that never stops: low at the front left, high at the back right
R_ = 14.5; low = math.radians(145); tilt = math.radians(17); RING_AXIS = Vector((math.cos(low) * math.sin(tilt), math.sin(low) * math.sin(tilt), math.cos(tilt)))
a_ = Vector((math.cos(low) * math.cos(tilt), math.sin(low) * math.cos(tilt), -math.sin(tilt))); hub = Vector((0, -.8, 7.5)); f = Matrix((a_, RING_AXIS.cross(a_), RING_AXIS)).transposed().to_4x4(); f.translation = hub
b_ = 1.05; hoop = {(i, j, 0): "Gold" for i in range(-20, 20) for j in range(-20, 20) if abs(math.hypot(i + .5, j + .5) * b_ - R_) < .5}
m.part("Ring", hub); m.grid("Ring", hoop, (b_, b_, b_), f @ T(0, 0, -b_ / 2))
for turn, size in ((20, 1.), (85, .75), (165, 1.), (250, .85)):
    q = .86 * size; cells = {(i, j, k): "GoldLight" if k == 1 else "GoldDeep" if k == -1 else "Gold" for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if abs(i * j * k) < 1}
    m.grid("Ring", cells, (q, q, q), f @ Matrix.Rotation(math.radians(turn), 4, "Z") @ T(R_ - q / 2, -q / 2, -q / 2))

# ---- the first island: grass, dark rock with hanging points, four waterfalls
i_ = 1.05; TOP = 3.4; LIP = 3.4
def shore(x, y): a = math.atan2(y, x); return 6.1 + .35 * math.sin(3 * a + 1) + .3 * math.sin(5 * a)
land = {}; m.part("Island", (0, 0, 0))
STREAM = [(2.4, 1.2), (4, 2.4), (7, 2.4)]
def wet(x, y):
    p = Vector((abs(x), abs(y)))
    for a, b in zip(STREAM, STREAM[1:]):
        d = Vector(b) - Vector(a); t = min(1, max(0, (p - Vector(a)).dot(d) / d.length_squared))
        if (p - Vector(a) - d * t).length < .55: return True
for i in range(-10, 10):
    for j in range(-10, 10):
        x, y = (i + .5) * i_, (j + .5) * i_; q = math.hypot(x, y) / shore(x, y)
        if q > 1: continue
        chunk = rnd(i // 3, j // 3); deep = min(8, 1.6 + 7 * (1 - q ** 1.4) + chunk); hill = 1 if q < .55 else 0
        for k in range(-round(deep / i_), hill + 1):
            z = k
            if k == hill or k == 0 or k == -1 and q > .8 and rnd(i, j, 5) > .45: v = "Ice" if wet(x, y) and k == hill else "GrassLight" if rnd(i // 2, j // 2, 9) > .52 else "Grass"
            else: v = "Nebula" if rnd(i // 2, j // 2, k // 3) > .42 else "Navy"
            land[i, j, k] = v
m.grid("Island", land, (i_, i_, i_), T(0, 0, TOP - i_ + .02))
for q in (1, -1):
    for y in (2.4, -2.4):
        edge_ = 6.35; flip = T(0, 0, 0) if q > 0 else MIRROR
        m.grid("Island", {(0, j, k): "Ice" if j else "IceDeep" for j in (-1, 0, 1) for k in range(-2, 0)}, (.5, .6, 3.6), flip @ T(edge_ - .25, y - .3, TOP - .1))
        m.grid("Island", {(i, 0, 0): "Ice" for i in (0, 1)}, (.75, 1.9, .5), flip @ T(edge_ - 1.05, y - .95, TOP - .32))      # the lip, where each drop starts
        for n, (dy, shift) in enumerate(((-.55, 0), (.5, .5))):
            name = f"{'Right' if q > 0 else 'Left'}Drop{1 if y > 0 else 2}{'AB'[n]}"; x = edge_ + .1
            m.part(name, (q * x, y + dy, TOP - .8)); m.grid(name, {(0, 0, k): "IceLight" for k in range(2)}, (.4, .5, .62), flip @ T(x - .1, y + dy - .25, TOP - 1.35)); FALLS.append((name, q, shift + .13 * (q > 0) + .27 * (y > 0), 5.2))

# ---- the cherry tree
t_ = .66; GROUND = TOP + i_
bark = {}
for path_ in ([(0, 0, GROUND - .6, 4), (.1, 0, GROUND + .6, 3), (-.3, 0, GROUND + 2, 3), (0, 0, GROUND + 4, 3)],
              [(0, 0, GROUND + .5, 3), (2.2, .7, GROUND, 2)], [(0, 0, GROUND + .5, 3), (-2.1, 1, GROUND, 2)], [(0, 0, GROUND + .5, 3), (-.9, -2.1, GROUND, 2)], [(0, 0, GROUND + .5, 3), (.7, 2.2, GROUND, 2)]):
    bark.update(sweep(path_, t_, lambda t: "Bark"))
m.grid("Island", bark, (t_, t_, t_))
FORK = Vector((0, 0, GROUND + 2.7)); k_ = 1.0
def cloud(name, at, size, late, seed):
    """A bough with a heap of blossoms: light on top, deep pink below, with a ragged, hanging edge."""
    at = Vector(at); cells = {}; lumps = [(at, size)]
    for i in range(5):
        a = math.tau * i / 5 + seed; r_ = size[0] * .52; lumps.append((at + Vector((math.cos(a) * r_, math.sin(a) * r_, -.25 + .5 * (i % 2))), (size[0] * .56, size[1] * .56, size[2] * .8)))
    lo = [math.floor((at[i] - 1.5 * size[i]) / k_) for i in range(3)]; hi = [math.ceil((at[i] + 1.5 * size[i]) / k_) for i in range(3)]
    for i in range(lo[0], hi[0]):
        for j in range(lo[1], hi[1]):
            for k in range(lo[2], hi[2]):
                p = Vector(((i + .5) * k_, (j + .5) * k_, (k + .5) * k_)); d = min(sum(((p[n] - o[n]) / (z[n] * (.62 if n == 2 and p.z < o.z else 1))) ** 2 for n in range(3)) for o, z in lumps)
                if d < 1:
                    h = (p.z - at.z) / size[2] + .75 * (rnd(i // 2, j // 2, k // 2, seed) - .5); cells[i, j, k] = "PinkLight" if h > .42 else "Pink" if h > -.12 else "PinkDeep"
    for i, j in {(b[0], b[1]) for b in cells}:                                   # blossoms that hang over the edge
        k = min(b[2] for b in cells if b[:2] == (i, j)) if rnd(i, j, seed) > .84 else None
        if k is not None: cells[i, j, k - 1] = "Pink"
    m.part(name, FORK); m.grid(name, cells, (k_, k_, k_)); m.grid(name, sweep([(*FORK, 2), (*FORK.lerp(at, .5), 2), (at.x * .85, at.y * .85, at.z - .3, 1)], t_, lambda t: "Bark"), (t_, t_, t_), T(.01, .01, .01))
    out = Vector((at.x, at.y, 0)); up = out.length < 1.5; axis = Vector((1, 0, 0)) if up else out.normalized().cross(Z_UP)
    CLOUDS.append((name, axis if not up else axis * .3, Vector((0, 0, 1.6)) if up else out.normalized(), late))
cloud("Bough1", (.2, -.2, 11.5), (4.3, 4.3, 2.9), .2, 1)
for n in range(5):                                                               # five around, so there are no holes from any side
    a = math.radians((100, 172, 244, 316, 28)[n]); cloud(f"Bough{n + 2}", (4.15 * math.cos(a), 4.25 * math.sin(a), (8.7, 9.7, 8.9, 9.9, 9.0)[n]), (3.3, 3.3, 2.3), (.8, 1.4, 2, 2.6, 3.2)[n], n + 2)
for n, (start, end) in enumerate((((-4, 1, 9), (-8.2, -.4)), ((4, .5, 9), (8.2, .8)), ((.5, 4.2, 9), (4.6, 7)), ((-.5, 4, 9), (-4.6, 7)), ((-.4, -4.2, 9), (-5.6, -6)), ((3, -3, 9), (5.6, -6)))):
    name = f"Petal{n + 1}"; m.part(name, start); m.grid(name, {(0, 0, 0): "PinkLight", (1, 0, 0): "Pink"}, (.36, .55, .2), T(start[0] - .36, start[1] - .27, start[2] - .1)); PETALS.append((name, n * .37 % 1, start, end))

for name, (pivot, grids) in m.parts.items():
    m.parts[name] = (pivot * SMALL, [(cells, scale * SMALL, T(*(f.translation * SMALL)) @ f.to_3x3().to_4x4()) for cells, scale, f in grids])
