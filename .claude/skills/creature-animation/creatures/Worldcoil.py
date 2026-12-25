"""Worldcoil, a jade serpent that bites its own tail, with gold rune bands and a gold crest. Sheet 08-Unknown-5000m/67-69.png, row 2."""
# The middle line from the neck, around the ring, to the tail in the mouth: (x, y, z, radius) in studs. The neck comes over the back, so the head faces forward.
LINE = [(0, 6.5, 15.4, 3.1), (1.6, 3.4, 16.2, 3.5), (5.6, .6, 16.4, 3.8), (10.4, -3.2, 15, 4), (12.6, -8.6, 12.4, 4.1), (9.6, -14, 9.4, 4.2), (2.4, -16.8, 6.8, 4.2), (-6, -15.4, 5, 4.2), (-12, -9.4, 4.3, 4.2), (-14, -1, 4.2, 4.1), (-12.6, 7, 4, 3.9),
        (-8, 13.4, 3.8, 3.6), (-2, 17, 3.7, 3.3), (4.4, 17.4, 4, 3), (9.4, 14.8, 5.6, 2.7), (10.4, 12.6, 8.8, 2.4), (7.4, 12.6, 11.6, 2.1), (3.4, 13.2, 13, 1.9), (.4, 12.2, 13.4, 1.7), (0, 9.2, 13.8, 1.4)]
CENTER, BONES, WAVES, BITE = (-.6, .4, 8), 16, 2, .935      # BITE: from here to its tip, the tail moves with the head


def KIND(r):
    """A closed ring. Every bone turns around the middle of the ring, so it lifts and leans its own piece. Two waves run from the head to the tail tip.
    The wave is the same at both ends, and the head and the tail tip share one bone, so the bite never opens."""
    X, Y, Z = r["X"], r["Y"], r["Z"]; fins = []
    for i in range(BONES):
        d = at_share(i / BONES * BITE) - Vector(CENTER); d.z = 0; d.normalize(); late = math.tau * WAVES * i / BONES
        fins.append(dict(part="Coil", shape="hinge", facing=d, wave=math.sin, bones=[dict(name=f"Coil{i + 1}", parent="Body", moves=[(d.cross(Z), 4.4, late), (d, 5.6, late - math.pi / 2)])]))
    def weights(self, part, p):
        """Each point follows the two bones nearest to it along the middle line. The head is stiff."""
        if part == "Head": return {"Coil1": 1.}
        share = nearest(p - self.parts["Coil"].location + Vector(CENTER))[0] / BITE * BONES; share = min(share, BONES); i = int(share); t = r["smooth"](share - i); w = {f"Coil{i % BONES + 1}": 1 - t}
        if t > .001: w[f"Coil{(i + 1) % BONES + 1}"] = t
        return w
    r["SeaRig"]._weights = weights                                               # only for this creature: the stock bones can't follow a ring
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 1.5, 0), lobes=None, seconds=3.2, bob=.3, roll=1.5, fins=fins)


m = StudModel("Worldcoil", [("Jade", "2E9C80", True), ("JadeLight", "45B796", True), ("JadeDeep", "1C7259", True), ("Dark", "155343", True), ("Cream", "EBDDB9", True), ("CreamDeep", "CDBB93", True),
    ("Gold", "FBC422", True), ("GoldDeep", "DB9612", True), ("GoldLight", "FFDE5C", True), ("Bronze", "9A6410", True), ("Rune", "FFD83C", False), ("Mouth", "4B2015", False), ("Eye", "FFE22A", False), ("EyeDeep", "FFA91A", False), ("Lid", "0E3329", False), ("Tooth", "FFF4DA", False)], OUT)
c = 1.21; s = (c, c, c)

# ---- the middle line, smooth, with a point every fifth of a stud
def curve(q, t):
    n = min(int(t), len(q) - 2); t -= n; a, b, d, e = (np.array(q[min(max(n + k, 0), len(q) - 1)], float) for k in (-1, 0, 1, 2))
    return .5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3)
rough = np.array([curve(LINE, t) for t in np.linspace(0, len(LINE) - 1, 2000)]); walk = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(rough[:, :3], axis=0), axis=1))]); LONG = walk[-1]
MID = np.stack([np.interp(np.linspace(0, LONG, int(LONG * 5)), walk, rough[:, k]) for k in range(4)], 1)
WAY = np.gradient(MID[:, :3], axis=0); WAY /= np.linalg.norm(WAY, axis=1)[:, None]
UP = np.array([0, 0, 1]) - WAY * WAY[:, 2:]; UP /= np.linalg.norm(UP, axis=1)[:, None]; SIDE = np.cross(WAY, UP)
def at_share(t): return Vector(MID[min(len(MID) - 1, int(t * len(MID)))][:3])
def nearest(p):
    d = np.linalg.norm(MID[:, :3] - np.array(p), axis=1); i = int((d - MID[:, 3] * .5).argmin()); return i / len(MID), i, d[i]


# ---- body: big pointed scales on top, cream plates below
def scales(far, turn, r):
    """far: studs along the body. turn: 0 on top, pi below."""
    if abs(turn) > 2.05: return "CreamDeep" if far % 4.2 < 1.05 else "Cream"
    if abs(turn) > 1.8: return "Dark"
    u, v = far / 5.8, turn / 2.05 * 3.5; a, b = u + v / 2, u - v / 2; fa, fb = a % 1, b % 1                      # a net of diamonds that point to the tail
    return "JadeDeep" if max(fa, fb) > .76 else ("Jade", "JadeLight")[(math.floor(a) + math.floor(b)) % 2]
lo, hi = np.floor((MID[:, :3] - MID[:, 3:]).min(0) / c).astype(int) - 1, np.ceil((MID[:, :3] + MID[:, 3:]).max(0) / c).astype(int) + 1
coil = {}
for i in range(lo[0], hi[0]):
    for j in range(lo[1], hi[1]):
        for k in range(lo[2], hi[2]):
            p = (np.array((i, j, k)) + .5) * c; d = p - MID[:, :3]; dist = np.linalg.norm(d, axis=1) - MID[:, 3]; n = int(dist.argmin())
            if dist[n] <= 0: coil[i, j, k] = scales(n / 5, math.atan2(d[n] @ SIDE[n], d[n] @ UP[n]), MID[n, 3])
m.part("Head", (0, 6, 15)); m.part("Coil", CENTER)
tail_gold = lambda b: nearest([(v + .5) * c for v in b])
for b in coil:
    share, n, _ = tail_gold(b) if b[1] > 8 and b[2] > 8 else (0, 0, 0)
    if share > .935: coil[b] = "Gold" if b[2] % 2 else "GoldDeep"
m.grid("Coil", coil, s)


def spot(n, lift=0, out=0):
    """A frame on the body at point n of the middle line: x to its side, y along it, z up."""
    f = Matrix((SIDE[n], WAY[n], UP[n])).transposed().to_4x4(); f.translation = Vector(MID[n, :3] + UP[n] * lift + SIDE[n] * out); return f

# ---- rune bands: a bronze ring between two gold rims, with a rune on the top and on both sides
RUNES = [["X..X", "X.X.", "XX..", "X.X.", "X..X"], ["XXX.", "X..X", "XXX.", "X.X.", "X..X"], [".XX.", "X..X", ".XX.", ".XX.", "X..X"], ["X..X", "XX.X", "X.XX", "X..X", "X..X"], [".XX.", "X..X", "X..X", ".XX.", "...."]]
def band(far, which):
    n = int(far * 5); r = MID[n, 3]; e = 1.1; cells = {}; r /= e
    for j in range(-2, 3):
        rim = abs(j) == 2; w = math.ceil(r + 2); size = r + (1.3 if rim else .8)
        for i in range(-w - 1, w + 1):
            for k in range(-w - 1, w + 1):
                q = math.hypot(i + .5, k + .5)
                if q <= size: cells[i, j, k] = ("Gold" if k >= 0 else "GoldDeep") if rim else "Bronze"
    f = spot(n) @ Matrix.Translation((0, -e / 2, 0)); m.grid("Coil", cells, (e, e, e), f); f = spot(n); q = .62
    
    for b in list(coil):                                                         # the band is solid, so the body stops inside it
        d = (np.array(b) + .5) * c - MID[n, :3]
        if abs(d @ WAY[n]) < 1.7 and np.linalg.norm(d) < r * e + 1.6: del coil[b]
    edge = (max(i for i, j, k in cells if j == 0) + 1) * e; art = RUNES[which % len(RUNES)]
    for turn in (0, 90, -90):
        plate = {(3 - a, len(art) - 1 - y, 0): "Rune" for y, row in enumerate(art) for a, ch in enumerate(row) if ch == "X"}
        g = f @ Matrix.Rotation(math.radians(turn), 4, "Y") @ Matrix.Translation((-2.5 * q, -2 * q, edge - .06)) @ Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
        m.grid("Coil", plate, (q, q, .2), g)
for at, which in (((12.4, -6.6, 13.4), 0), ((2, -16.8, 6.8), 3), ((-12.6, -7.8, 4.3), 1), ((-12, 8.4, 4), 0), ((1, 17.4, 3.8), 2)): band(nearest(at)[1] / 5, which)

# ---- the crest: gold blades that lean back along the neck, then smaller ones on the outside of the ring
b_ = .72
def blade(n, long, wide, lean=.36, out=0., part="Coil"):
    r = MID[n, 3]; up = Vector(UP[n] * math.cos(out) + SIDE[n] * math.sin(out)); way = Vector(WAY[n]); at = Vector(MID[n, :3]) + up * (r - .5)
    shape = [(-.3, -wide * .6), (-.3, wide * .5), (long * .4, wide * .62), (long * .8, wide * .2), (long, 0), (long * .7, -wide * .3), (long * .3, -wide * .7)]
    m.grid(part, flat(shape, b_, lambda u, v: "GoldDeep" if v < -b_ * .5 or u < b_ else "GoldLight" if u > long * .6 else "Gold"), (b_, b_, b_), frame(at, way * (1 - lean) + up * lean, up - way) @ Matrix.Translation((0, 0, b_ / 2)))
for far, long, wide in ((1, 7, 3), (6, 8, 3.4), (11.5, 8, 3.4), (27, 5.5, 2.8), (31.5, 5, 2.4)): blade(int(far * 5), long, wide)

# ---- head, traced from the side view
S = 20.
HY = lambda x: (500 - x) / S - .6; HZ = lambda y: (536 - y) / S - 1.2
P = lambda *pts: [(HY(a), HZ(b)) for a, b in pts]
def on(table, v): return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])
def carve(poly, wide, c, color, power=3.5):
    """A shape cut out along its side view. wide: (y) -> half width. Its top and bottom edges are rounded off."""
    ys, zs = [p[0] for p in poly], [p[1] for p in poly]; w = max(wide(y) for y in ys) + 1
    def span(y):
        hits = [a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0]) for a, b in zip(poly, poly[1:] + poly[:1]) if (a[0] > y) != (b[0] > y)]
        return (min(hits), max(hits)) if hits else (0, 0)
    def inside(x, y, z):
        if not in_polygon((y, z), poly): return False
        a, b = span(y); h = max(.01, (b - a) / 2); return abs(x) <= wide(y) * max(0, 1 - abs((z - a) / h - 1) ** power) ** (1 / power) + .02
    return solid(inside, (-w, min(ys), min(zs)), (w, max(ys), max(zs)), c, color)
h = .75; hs = (h, h, h)
wide = lambda y: on([(180, 1.5), (215, 2.1), (260, 2.9), (310, 3.9), (380, 3.9)], 500 - (y + .6) * S)
def face(x, y, z):
    px, py = 500 - (y + .6) * S, 536 - (z + 1.2) * S
    if py > 196: return "Mouth" if abs(x) < wide(y) - 1.4 else "JadeDeep"
    if abs(x) < .8: return "JadeLight"
    return "JadeDeep" if px > 310 and py > 170 else "Jade"
head = carve(P((178, 188), (186, 164), (204, 152), (245, 150), (275, 132), (330, 122), (385, 118), (385, 205), (330, 214), (186, 214)), wide, h, face, 3)
eyes(m, "Head", head, h, at=(2.6, HY(272), HZ(172)), out=(.76, .65, .1), size=2.3, skin="Lid", colors={"K": "Lid", "Y": "Eye", "O": "EyeDeep"},
     pattern=["K K K . . . . .", "K Y Y K K K . .", "K Y Y K Y Y K K", "K O Y K Y Y Y K", ". K O K O O K K", ". . K K K K . ."])
m.grid("Head", head, hs)
jwide = lambda y: on([(245, 1.3), (300, 2.4), (345, 3.5), (385, 3.4)], 500 - (y + .6) * S)
def jaw_skin(x, y, z):
    px, py = 500 - (y + .6) * S, 536 - (z + 1.2) * S
    if abs(x) < jwide(y) - 1.5 and px > 272 and py < on([(262, 312), (330, 262)], px): return "Mouth"
    return "CreamDeep" if py > on([(246, 312), (330, 270), (385, 235)], px) else "Cream"
jaw = carve(P((240, 300), (246, 326), (285, 322), (330, 285), (385, 250), (385, 200), (330, 205), (315, 250), (285, 285), (262, 298)), jwide, h, jaw_skin, 6)
m.grid("Head", {q: v for q, v in jaw.items() if q not in head}, hs)
def fang(x, a, py, up, n, b=.5):
    cells = {(i, j, k * up - (up < 0)): "Tooth" for k in range(n) for i in range(-1, 1 if k < n - 1 else 0) for j in range(-1, 1 if k < n - 1 else 0)}
    for q in (Matrix.Translation((x, HY(a), HZ(py))), MIRROR @ Matrix.Translation((x, HY(a), HZ(py)))): m.grid("Head", cells, (b, b, b), q)
fang(1.1, 200, 208, -1, 4); fang(1.9, 232, 208, -1, 5); fang(1.2, 266, 304, 1, 4)
# brows, a kite on the forehead and two pairs of horns
def plate(at, along, up, poly, color, thick=2, both=True, e=.68):
    f = frame(at, along, up); cells = flat(poly, e, color, thick)
    for q in ((f, MIRROR @ f) if both else (f,)): m.grid("Head", cells, (e, e, e), q)
plate((.9, HY(222), HZ(152)), (.42, -.85, .3), (0, .1, 1), [(0, -.7), (0, .7), (3, 1.3), (6.4, 1.6), (5, .3), (3, -.5)], lambda u, v: "JadeLight" if v > .3 else "JadeDeep", 3)
horn = lambda long: lambda u, v: "GoldLight" if u > long * .65 else "GoldDeep" if v < -.3 else "Gold"
plate((1.7, HY(318), HZ(130)), (.42, -.45, .85), (0, -1, -.2), [(-.6, -1.3), (-.6, 1.3), (2.6, 1.3), (5, .7), (7.2, 0), (5, -.6), (2.6, -1.3)], horn(7.2), 3)
plate((3.1, HY(338), HZ(150)), (.75, -.6, .5), (0, -1, 0), [(-.6, -1), (-.6, 1), (2, 1), (5, 0), (2, -1)], horn(5))
plate((0, HY(262), HZ(146)), (0, -.75, .7), (1, 0, 0), [(-.4, -.7), (-.4, .7), (1.6, 1.5), (5, 0), (1.6, -1.5)], lambda u, v: "GoldLight" if abs(v) < .6 else "Gold", 3, False)
plate((3.1, HY(352), HZ(196)), (.6, -.75, -.1), (0, 0, 1), [(-.4, -1.2), (-.4, 1.2), (2.4, 1.6), (4.6, .2), (3, -.6), (3.4, -1.8), (1, -1.6)], lambda u, v: "JadeDeep" if v < 0 else "Jade")
