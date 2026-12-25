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


m = StudModel("Harpsong", [("Gold", "FFC22B", True), ("GoldLight", "FFD944", True), ("GoldDeep", "EFA01E", True), ("Orange", "F28A2A", True),
    ("Purple", "7A2C9C", True), ("HoleDeep", "6E2F0C", True), ("Glow", "46F0F5", True), ("Dark", "102C3E", False), ("Cyan", "46F0F5", False), ("White", "DCFFFF", False), ("String", "5CF6FF", False)], OUT)
T = Matrix.Translation; PIVOT = (0, 0, 2); m.part("Head", PIVOT)

# the sponge: three round layers, purple at the foot. The middle one sticks out, with pores on top. The foot glows
B, H = 1.7, 1.47; MIDDLE, SMALL = (3, 5, 7, 7, 7, 7, 5, 3), (0, 3, 5, 5, 5, 5, 3, 0)
base = {(i, j - 4, k): name for k, rows, name in ((0, SMALL, "Purple"), (1, MIDDLE, "Orange"), (2, SMALL, "Gold")) for j, wide in enumerate(rows) for i in range(-(wide // 2), wide // 2 + 1)}
rim = lambda k, j: max(b[0] for b in base if b[1] == j and b[2] == k)
for s in (1, -1):
    base.update({(s * i, j, 1): "HoleDeep" for i, j in ((1, 3), (3, 1), (3, -1), (2, -3), (0, -4))}); base.update({(s * i, j, 0): "Glow" for i, j in ((2, 1), (2, -1), (0, 2), (0, -3))})
m.grid("Head", base, (B, B, H), T((-B / 2, 0, 0)))


def bar(part, a, b, w, colors):
    """A straight square bar from a to b, one block per color. It's cut into blocks so it can bend."""
    a, b = Vector(a), Vector(b); d = b - a; f = frame(a, d, (0, 1, 0) if abs(d.y) < abs(d.z) else (0, 0, 1))
    m.grid(part, {(i, 0, 0): name for i, name in enumerate(colors)}, (d.length / len(colors), w, w), f @ T((0, -w / 2, -w / 2)))


# ribs: the middle line with how many blocks each piece has, how thick it is, then the size of the head and which way its eye looks
SHAPE = {1: ([(-2.6, 4.1, 3.9), 2, (-4, 4.6, 7.2)], .95, 2.0, -.35), 2: ([(2.7, 3.2, 3.9), 2, (3.7, 1.8, 6.0), 2, (4, 2.2, 8.6)], .95, 2.2, .35),
         3: ([(-1.9, .8, 3.9), 2, (-2.1, -.8, 6.6), 3, (-2.2, .0, 10.1)], 1., 2.4, -.25), 4: ([(1.9, -1.5, 3.9), 3, (2.1, -3.6, 7.1), 3, (2.2, -3.0, 11.2)], 1., 2.6, .25),
         5: ([(0, -2.4, 3.8), 3, (0, -6.9, 5.8), 3, (0, -8.4, 10), 2, (0, -6.9, 12.2)], 1.5, 3.0, 0)}
for n, (path, thick, size, look) in SHAPE.items():
    name = f"Rib{n}"; points = [Vector(p) for p in path[::2]]; mid = points[-1]; RIBS[n] = (4.0, mid.z - size * .4); m.part(name, (path[0][0], path[0][1], 4.0))
    for a, b, count in zip(points, points[1:], path[1::2]): bar(name, a, b + (b - a).normalized() * (thick * .3 if b != mid else 0), thick, ["Gold" if q % 2 else "GoldDeep" for q in range(count)])
    turn = T(mid) @ Matrix.Rotation(-look, 4, "Z")               # the head is a golden cube with a big eye that looks forward
    for part, wide, deep, y, z in (("GoldLight", 1, 1, 0, 0), ("Dark", .8, .3, .42, 0), ("Cyan", .5, .3, .46, .04), ("White", .22, .3, .5, .1)):
        s = Vector((wide, deep, wide)) * size; m.grid(name, {(0, 0, 0): part}, s, turn @ T(Vector((0, y * size, z * size)) - s / 2))

# bars and glowing strings between two ribs on the same side
#    lower rib, its bar end        higher rib, its bar end      strings
for a, p, b, q, count in ((1, (-3.75, 4.3, 6.0), 3, (-2.15, -.5, 8.0), 2), (3, (-2.2, -.6, 8.4), 5, (0, -7.4, 11.3), 2), (2, (3.8, 2.0, 7.2), 4, (2.2, -3.4, 9.0), 2), (4, (2.2, -3.4, 9.4), 5, (0, -7.4, 11.3), 1)):
    name = f"Strings{a}{b}"; p, q = Vector(p), Vector(q); GAPS[name] = (a, b, p.y, q.y); m.part(name, p); bar(name, p, q, .5, ["GoldDeep"] * 3)
    low, high = Vector(SHAPE[a][0][0]), Vector(SHAPE[b][0][0])
    for i in range(count): t = (i + 1) / (count + 1); foot = low.lerp(high, t); bar(name, (foot.x, foot.y, 4.2), p.lerp(q, t), .36, ["String"] * 3)
