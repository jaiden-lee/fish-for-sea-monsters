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


m = StudModel("Worldcoil", [("Jade", "2E9C80", True), ("JadeLight", "45B796", True), ("JadeDeep", "1C7259", True), ("Cream", "EBDDB9", True),
    ("Gold", "FBC422", True), ("GoldLight", "FFDE5C", True), ("Bronze", "9A6410", True), ("Rune", "FFD83C", False), ("Eye", "FFE22A", False), ("Lid", "0E3329", False), ("Tooth", "FFF4DA", False)], OUT)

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

m.part("Head", (0, 6, 15)); m.part("Coil", CENTER)
def spot(n):
    """A frame on the body at point n of the middle line: x to its side, y along it, z up."""
    f = Matrix((SIDE[n], WAY[n], UP[n])).transposed().to_4x4(); f.translation = Vector(MID[n, :3]); return f
def piece(at, long, wide, names, across=1):
    """One piece of the coil at `at` studs along it. names: one row of colors along the body for each layer, top first. across: blocks side by side,
    in turn light and dark."""
    f = spot(min(len(MID) - 1, int(at * 5))); a, b = len(names[0]), len(names); size = (wide / across, long / a, wide / b); swap = {"Jade": "JadeLight", "JadeLight": "Jade"}
    m.grid("Coil", {(q, i, b - 1 - k): swap.get(v, v) if q else v for q in range(across) for k, row in enumerate(names) for i, v in enumerate(row)}, size, f @ Matrix.Translation((-wide / 2, -long / 2, -wide / 2)))

# ---- gold bands with a rune on the top and on the outside, and plain blocks between them: jade on top, cream below
BANDS = [nearest(p)[1] / 5 for p in ((12.4, -6.6, 13.4), (2, -16.8, 6.8), (-12.6, -7.8, 4.3), (-12, 8.4, 4), (1, 17.4, 3.8))]; HALF = 2.4; count = 0
radius = lambda at: MID[min(len(MID) - 1, int(at * 5)), 3]
for a, b in zip([-HALF + 1.5] + BANDS, BANDS + [LONG + HALF]):
    a, b = a + HALF, b - HALF; r = radius((a + b) / 2); n = max(1, round((b - a) / max(4.6, 1.4 * r)))
    for i in range(n):
        at = a + (b - a) * (i + .5) / n; count += 1; tip = at / LONG > .935; r = radius(at)
        piece(at, (b - a) / n + .32 * r, r * (1.98 if count % 2 else 1.86), (("GoldLight",),) if tip else (("JadeLight" if count % 2 else "Jade",), ("Cream",)), 2 if r > 3 else 1)
for at in BANDS:
    wide = radius(at) * 2 + 1.4; piece(at, HALF * 2, wide, (("Gold", "Bronze", "Gold"),)); q = 2.3
    for turn in (0, 90):
        m.grid("Coil", {(0, 0, 0): "Rune"}, (q, q, .4), spot(int(at * 5)) @ Matrix.Rotation(math.radians(turn), 4, "Y") @ Matrix.Translation((0, 0, wide / 2 - .2)) @ Matrix.Rotation(math.radians(45), 4, "Z") @ Matrix.Translation((-q / 2, -q / 2, 0)))

# ---- the head, biting the golden tip of the tail
def lone(part, place, size, color, turn=None, both=True):
    """One block with its middle at `place`, on both sides."""
    f = Matrix.Translation(place) @ (turn or Matrix.Identity(4)) @ Matrix.Translation([-v / 2 for v in size])
    for g in (f, MIRROR @ f) if both else (f,): m.grid(part, {(0, 0, 0): color}, size, g)
turn = lambda degrees, axis: Matrix.Rotation(math.radians(degrees), 4, axis)
c = 2.2; NOSE, LOW = 15.8, 14.4; NAMES = {"j": "Jade", "l": "JadeLight", "d": "JadeDeep"}
skull = slices([("030", "lld"), ("033", "lld"), ("355", "ljd"), ("355", "ljd"), ("355", "jjd")], NAMES)
for i in (-2, 2): skull[i, -3, 1] = "Eye"
m.grid("Head", skull, (c, c, c), at_middle(c, NOSE, LOW))
lone("Head", (2 * c, NOSE - 2 * c, LOW + 1.4 * c), (.5, .4, 1.8), "Lid")
lone("Head", (2.0 * c, NOSE - 2.7 * c, LOW + 2.25 * c), (3.4, 4.2, 1.2), "JadeLight", turn(-20, "Y"))
lone("Head", (1.1 * c, NOSE - .8, LOW - 1), (1.2, 1.2, 3), "Tooth")
m.grid("Head", {(0, j, 0): "Cream" for j in range(3)}, (4.6, 3, 1.9), Matrix.Translation((0, 6.2, 13.6)) @ turn(-32, "X") @ Matrix.Translation((-2.3, 0, -1.9)))
# gold horns, and a gold crest down the neck
def horn(part, at, along, wide, long, n=2, both=True, up=(0, 0, 1)):
    f = frame(at, along, up) @ Matrix.Translation((0, -wide / 2, -wide / 2))
    for g in (f, MIRROR @ f) if both else (f,): m.grid(part, {(i, 0, 0): "GoldLight" if i == n - 1 else "Gold" for i in range(n)}, (long / n, wide, wide), g)
horn("Head", (3.2, 8.4, 19.6), (.5, -.62, .75), 1.8, 6.4); horn("Head", (4.6, 7.6, 16.6), (.85, -.7, .25), 1.7, 4, 1); horn("Head", (0, 10.4, 20), (0, -.7, .75), 2.2, 5, 1, False)
for far, long in ((3.2, 6), (8.4, 6.4), (13.2, 5.6), (27, 4.6)):
    n = int(far * 5); horn("Coil", Vector(MID[n, :3] + UP[n] * (MID[n, 3] - .9)), Vector(WAY[n]) * .62 + Vector(UP[n]) * .55, 2, long, 1, False, Vector(UP[n]))
