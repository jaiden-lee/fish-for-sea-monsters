"""Harpsong, a golden harp sponge: five ribs with an eye on each tip and glowing strings between them. Sheet 05-The-Abyss-800m/40-42.png, row 2.

The ribs get taller from front to back, like the sheet's side view, and step left and right, like its front view.
So the harp is lopsided on purpose. The sponge under it is symmetric."""
RIBS = {}                                  # rib number: (z where it starts to bend, z where its stiff head starts), filled in below
GAPS = {}                                  # part name: (rib, rib, their y at the string line)


def KIND(r):
    """The sponge stays put. The ribs sway one after another, 1 to 5, as if a tune runs along them.
    Strings and bars hang between two ribs, so each block follows both, by how close it is to each. That way nothing tears."""
    X, Y, Z, smooth, rig = r["X"], r["Y"], r["Z"], r["smooth"], r["SeaRig"]
    old = rig._weights
    def rib(self, n, z):
        low, top = RIBS[n]; d = min(1, max(0, (z - low) / (top - low))); names = [f"Rib{n}{j}" for j in (1, 2, 3)]
        w = self._along(d, [0, .3, .65, .95], names); hold = smooth(d / .4)
        return {"Body": 1 - hold, **{k: v * hold for k, v in w.items()}}
    def weights(self, part, p):
        q = p - self.parts["Head"].location + Vector(PIVOT)                   # back to this file's own coordinates
        if part.startswith("Rib"): w = rib(self, int(part[3:]), q.z)
        elif part in GAPS:
            a, b, ya, yb = GAPS[part]; t = min(1, max(0, (q.y - ya) / (yb - ya))); w = {}
            for n, share in ((a, 1 - t), (b, t)):
                for k, v in rib(self, n, q.z).items(): w[k] = w.get(k, 0) + v * share
            w = dict(sorted(w.items(), key=lambda kv: -kv[1])[:4])
        else: return old(self, part, p)
        w = {k: v for k, v in w.items() if v > .001}; total = sum(w.values()); return {k: v / total for k, v in w.items()}
    rig._weights = weights
    ribs = [r["limb"](f"Rib{n}", "Body", Z, [(Y, 3.2, 2.3, 0), (X, 2, 1.4, 1.2)], bones=3, lag=.45, delay=(n - 1) * .75) for n in range(1, 6)]
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=2.4, bob=.16, roll=1, fins=ribs)


m = StudModel("Harpsong", [("Gold", "FFC22B", True), ("GoldLight", "FFD944", True), ("GoldDeep", "EFA01E", True), ("Orange", "F28A2A", True), ("Rose", "DB4F78", True), ("Magenta", "AB3AA5", True),
    ("Purple", "7A2C9C", True), ("PurpleDeep", "5A1F7E", True), ("Hole", "9C4A0A", True), ("HoleDeep", "6E2F0C", True), ("Glow", "46F0F5", True), ("GlowLight", "B4FFFF", True),
    ("Dark", "102C3E", False), ("Cyan", "46F0F5", False), ("White", "DCFFFF", False), ("String", "5CF6FF", False)], OUT)
c = .42; s = (c, c, c); S = 21.5
Y = lambda px: (301 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (697 - py) / S
line = lambda pts, v: next((a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:]) if a[0] <= v <= b[0]), pts[0][1] if v < pts[0][0] else pts[-1][1])

# ---- the sponge: ten lobes around an oval, narrow at the foot
LONG, WIDE, B = 6.7, 6.0, .5            # B: its block size, a little bigger to save triangles
SIDE = [(0, .76), (.8, .84), (1.9, .97), (2.6, 1.0), (3.2, .96), (3.7, .86), (4.1, .74), (4.5, .55)]                 # height, how far out
def out(x, y, z): return math.hypot(x / WIDE, y / LONG) / (1 + (.085 if z > 1.65 else .13) * math.cos(10 * math.atan2(x / WIDE, y / LONG)))
ring = lambda turn, far: Vector((math.sin(turn) * WIDE * far, math.cos(turn) * LONG * far, 0))
turns = [math.tau * n / 10 for n in range(10)]
def sponge_color(x, y, z):
    if z > 3.6 and 1.3 < abs(x) < 2.9 and abs(abs(y) - 2.1) < .42: return "GlowLight" if abs(x) > 2.1 else "Glow"      # glowing drops on top
    if z > 2.9: return "GoldLight" if out(x, y, z) < .62 else "Gold" if z > 3.3 else "GoldDeep"
    return "Orange" if z > 2.5 else "Rose" if z > 2.1 else "Magenta" if z > 1.65 else "Purple" if z > .8 else "PurpleDeep"
base = solid(lambda x, y, z: out(x, y, z) <= line(SIDE, z), (-8, -8, 0), (8, 8, 4.5), B, sponge_color)
PIVOT = (0, 0, 2); m.part("Head", PIVOT)
def disc(at, look, pattern, colors, e, deep=1):
    """A round plate of small blocks set into the sponge. Sponge blocks that would poke through get trimmed."""
    n = Vector(look).normalized(); side = n.cross(Vector((0, 0, 1))).normalized(); up = side.cross(n); rows = [q.replace(" ", "") for q in pattern]; w = len(rows); at = Vector(at)
    for b in list(base):
        d = [(Vector((b[0] + (q & 1), b[1] + (q >> 1 & 1), b[2] + (q >> 2))) * B - at) for q in range(8)]
        if any(v.dot(n) > -.02 for v in d) and min(max(abs(v.dot(side)), abs(v.dot(up))) for v in d) < w * e * .42: del base[b]
    f = Matrix((side, up, n)).transposed().to_4x4(); f.translation = at - side * w * e / 2 - up * w * e / 2
    m.grid("Head", {(i, w - 1 - j, k): colors[ch] for j, row in enumerate(rows) for i, ch in enumerate(row) if ch != "." for k in range(-deep, 0)}, (e, e, .6), f)
PORE = [". R R R .", "R H H H R", "R H D H R", "R H H H R", ". R R R ."]; LIGHT = [". C C .", "C W W C", "C W W C", ". C C ."]; BIG = [". C C C C .", "C C W W C C", "C W W W W C", "C W W W W C", "C C W W C C", ". C C C C ."]
for a in turns:
    front = a < .1; d = ring(a, 1).normalized()
    if not front: disc(ring(a, .95) + Vector((0, 0, 3.4)), d + Vector((0, 0, 1.1)), PORE, {"R": "GoldLight", "H": "Hole", "D": "HoleDeep"}, .37)
    disc(ring(a, 1.05) + Vector((0, 0, 1.6)), d + Vector((0, 0, -.12)), BIG if front else LIGHT, {"C": "Glow", "W": "GlowLight"}, .3)

m.grid("Head", base, (B, B, B))

# ---- ribs: middle line (pixel, pixel, studs to the right), then the head's radius in studs and which way its eye looks
SHAPE = {1: ([(212, 625, -2.5), (208, 600, -3.1), (207, 578, -3.6), (203, 556, -3.9)], (200, 541, -4.0), 1.05, (-.35, 1, .1)),
         2: ([(228, 630, 2.6), (246, 603, 3.3), (262, 575, 3.6), (266, 545, 3.8), (258, 524, 3.9)], (249, 513, 4.0), 1.15, (.35, 1, .1)),
         3: ([(280, 630, -1.9), (302, 595, -2.0), (316, 556, -2.1), (320, 515, -2.2), (308, 493, -2.2)], (296, 480, -2.2), 1.25, (-.3, 1, .1)),
         4: ([(330, 630, 1.9), (358, 590, 2.0), (376, 545, 2.1), (383, 498, 2.2), (374, 470, 2.2)], (362, 455, 2.2), 1.35, (.3, 1, .1)),
         5: ([(345, 622, 0), (400, 598, 0), (440, 570, 0), (468, 532, 0), (480, 490, 0), (472, 455, 0), (452, 436, 0)], (438, 437, 0), 1.6, (0, 1, .1))}
def bend(path, thick):
    """A square bar that steps along the path."""
    cells = {}; pts = [Vector((x, Y(a), Z(b))) for a, b, x in path]; r = range(-(thick // 2), thick - thick // 2)
    for p, q in zip(pts, pts[1:]):
        for t in range(25):
            at = [round(v / c - (.5 if thick % 2 else 0)) for v in p.lerp(q, t / 24)]
            for i in r:
                for j in r:
                    for k in r: cells[at[0] + i, at[1] + j, at[2] + k] = "Gold"
    return {b: "GoldLight" if (b[0], b[1] - 1, b[2]) in cells and (b[0], b[1] + 1, b[2]) not in cells else "GoldDeep" if (b[0], b[1] - 1, b[2]) not in cells else "Gold" for b in cells}
for n, (path, head, R, look) in SHAPE.items():
    name = f"Rib{n}"; foot = path[0]; mid = Vector((head[2], Y(head[0]), Z(head[1]))); e = .35; look = Vector(look).normalized()
    RIBS[n] = (4.0, mid.z - R * .8)
    m.part(name, (foot[2], Y(foot[0]), 4.0)); m.grid(name, bend(path, 3 if n == 5 else 2), s)
    def eye(x, y, z):                       # an eyeball that looks forward, with a glowing pupil a little above the middle
        d = (Vector((x, y, z)) - mid).normalized(); up = (d - (look + Vector((0, 0, .22))).normalized()).length
        return "White" if up < .33 else "Cyan" if up < .52 else "Dark" if (d - look).length < 1.02 else "GoldLight" if d.z > .55 else "GoldDeep" if d.z < -.6 else "Gold"
    m.grid(name, ball(mid, R, e, eye, power=2.3), (e, e, e))

# ---- bars and strings between two ribs on the same side
def straight(part, a, b, wide, color, step=.45):
    """A thin straight bar from a to b, cut into short pieces so it can bend."""
    a, b = Vector(a), Vector(b); d = b - a; n = max(1, round(d.length / step)); w = d.normalized(); u = w.cross(X_AXIS).normalized()
    f = Matrix((w.cross(u) * -1, u * -1, w)).transposed().to_4x4(); f.translation = a - (f.to_3x3() @ Vector((wide / 2, wide / 2, 0)))
    m.grid(part, {(0, 0, k): color for k in range(n)}, (wide, wide, d.length / n), f)
X_AXIS = Vector((1, 0, 0))
place = lambda q: Vector((q[2], Y(q[0]), Z(q[1])))
#        lower rib, its bar end          higher rib, its bar end      strings
for a, start, b, end, count in ((1, (207, 566, -3.75), 3, (318, 528, -2.15), 3), (3, (318, 512, -2.2), 5, (462, 452, 0), 4), (2, (266, 542, 3.8), 4, (380, 508, 2.2), 3), (4, (380, 488, 2.2), 5, (462, 452, 0), 3)):
    name = f"Strings{a}{b}"; p, q = place(start), place(end); GAPS[name] = (a, b, p.y, q.y); m.part(name, tuple(p))
    sag = lambda t: p.lerp(q, t) - Vector((0, 0, 1.1 * 4 * t * (1 - t) * .5))
    for i in range(8): straight(name, sag(i / 8), sag((i + 1.12) / 8), .36, "Gold", .5)
    for i in range(count):
        t = (i + 1) / (count + 1); top = sag(t); foot = place(SHAPE[a][0][0]).lerp(place(SHAPE[b][0][1 if b == 5 else 0]), t); low = Vector((foot.x, foot.y + .2, 3.7))
        straight(name, low, top, .22, "String", 1.1)
