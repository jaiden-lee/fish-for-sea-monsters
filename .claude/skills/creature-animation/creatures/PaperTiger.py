"""Paper Tiger, a shark folded from cream paper with tiger stripes and a red stamp. Sheet 09-Secret-and-Forgotten/82-84-Secret.png, row 3."""
BEATS = 5


def KIND(r):
    """A stiff-nosed shark swim. Once per loop it folds itself: from front to back every fin creases and lies down flat on its facet and the mouth
    shuts, until only a flat paper dart is left. It holds that for a moment. Then the fins snap open one by one, and the jaw bites."""
    X, Y, Z, path, hinge = r["X"], r["Y"], r["Z"], r["path"], r["hinge"]; sin = math.sin
    def fold(late, tip=False):
        """0 is open, 1 is folded flat. The outer half creases first and opens last, like a real fold."""
        a = .75 + late * .7 + (0 if tip else .16); b = 2.75 + late * 1.0 + (.1 if tip else 0)
        return path(BEATS, (0, 0), (a, 0), (a + .1, -.05), (a + .42, 1), (b, 1), (b + .07, 1.02), (b + .25, -.13), (b + .42, .05), (b + .58, 0))
    fins = [hinge("DorsalFin", "Spine1", Z, [(Y, 5, 1.2, sin), (Y, 118, 0, fold(.15))]), hinge("DorsalTip", "DorsalFin", Z, [(Y, 8, 1.9, sin), (Y, -171, 0, fold(.15, True))]),
            hinge("BackFin", "Spine2", Z, [(Y, 8, 2.2, sin), (Y, -116, 0, fold(.55))]), hinge("AnalFin", "Spine2", -Z, [(Y, -8, 2.4, sin), (Y, -124, 0, fold(.6))]), hinge("ChinFin", "Body", -Z, [(Y, -6, .8, sin), (Y, 124, 0, fold(0))]),
            hinge("TailUpper", "Tail", -Y, [(Z, 13, 5.6, sin), (Y, 86, 0, fold(.75))]), hinge("TailLower", "Tail", -Y, [(Z, 15, 6.0, sin), (Y, 86, 0, fold(.75))])]
    for side, k, late in (("Right", 1, 0), ("Left", -1, .08)):
        fins += [hinge(side + "Fin", "Body", X * k, [(Y, 7 * k, .4 + late, sin), (X, 4, 1.4, sin), (Y, 120 * k, 0, fold(.02 + late))]),
                 hinge(side + "FinTip", side + "Fin", X * k, [(Y, 8 * k, 1.2 + late, sin), (Y, -173 * k, 0, fold(.02 + late, True))]),
                 hinge(side + "Pelvic", "Spine1", X * k, [(Y, 8 * k, 1.8 + late, sin), (Y, 112 * k, 0, fold(.35 + late))])]
    nod = path(BEATS, (0, 0), (3.5, 0), (3.72, -.25), (3.95, 1), (4.1, -.55), (4.28, .5), (4.43, -.35), (4.8, 0))
    bite = path(BEATS, (0, 0), (.75, 0), (1.2, -1), (2.75, -1), (3.1, 0), (3.6, 0), (3.95, .8), (4.08, -1), (4.28, .65), (4.42, -1), (4.8, 0))
    return dict(spine=["Head", "Body", "Spine1", "Spine2", "Tail", "TailTip"], wave=.8, turn=(2, 5, 30), lobes=None, seconds=1.5, beats=BEATS, bob=.16, roll=3,
        fins=[dict(part="Head", shape="hinge", facing=Y, wave=sin, bones=[dict(name="Face", parent="Head", moves=[(X, 8, 0, nod), (Z, 1.2, .5)])]),
              hinge("Jaw", "Face", Y, [(X, -19, 0, bite), (X, 1.5, 1, sin)]), *fins])


m = StudModel("PaperTiger", [("PaperLight", "FFF4DE", True), ("Paper", "FBDFB2", True), ("PaperDeep", "DDB483", True), ("PaperDark", "B98A5A", True), ("Crease", "C2935F", False), ("Black", "3A3038", True), ("Orange", "FF7F0A", True), ("OrangeDeep", "E5640A", True),
    ("Mouth", "8C1C20", False), ("Tongue", "C93E3A", False), ("Tooth", "FFFAEE", False), ("Ink", "2A222A", False), ("Yellow", "FFD60A", False), ("Amber", "F5A800", False), ("Red", "E2302B", False)], OUT)
S = 41.4
PX, PY = lambda y: 320 - y * S, lambda z: 885 - z * S
Y, Z = lambda px: (320 - px) / S, lambda py: (885 - py) / S            # sheet pixels to studs, side view
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
V3 = lambda px, py, out: Vector((out / S, Y(px), Z(py)))               # out: pixels from the middle line
for n, at in (("Torso", (0, 0, 0)), ("Head", (0, Y(190), Z(885))), ("Jaw", (0, Y(176), Z(902))), ("Tail", (0, Y(480), Z(876)))): m.part(n, at)

# ---- folded paper: every facet is one flat plate of blocks, tilted to its own angle, with a thin crease line where two facets meet
class Facet:
    """A flat sheet between an upper edge a1-a2 and a lower edge b1-b2. 1 is the front end. Corners are for the right side."""
    def __init__(self, a1, a2, b1, b2):
        self.o = (a1 + a2 + b1 + b2) / 4; n = (a2 - b1).cross(a1 - b2).normalized(); self.n = n if n.dot(Vector((1, 0, 0))) + .001 * n.z > 0 else -n
        u = (a2 - a1) + (b2 - b1); u = (u - self.n * u.dot(self.n)).normalized(); v = self.n.cross(u); s = 1 if v.z > 0 else -1; self.u, self.v = u * s, v * s
        self.f = Matrix((self.u, self.v, self.n)).transposed().to_4x4(); self.f.translation = self.o; self.poly = [self.flat(p) for p in (a1, a2, b2, b1)]
    def flat(self, p): d = p - self.o; return Vector((d.dot(self.u), d.dot(self.v)))
    def spot(self, px, py):                  # the point on the sheet that the side view shows at px, py
        y, z = Y(px), Z(py); return Vector((self.o.x - ((y - self.o.y) * self.n.y + (z - self.o.z) * self.n.z) / self.n.x, y, z))
    def across(self, p):                     # 0 at the upper edge, 1 at the lower one
        a1, a2, b2, b1 = self.poly; far = lambda a, b: abs((b - a).x * (p - a).y - (b - a).y * (p - a).x) / max(.001, (b - a).length); a, b = far(a1, a2), far(b1, b2); return a / max(.001, a + b)
def grown(poly, by):
    mid = sum(poly, Vector((0, 0))) / len(poly); return [tuple(p + (p - mid).normalized() * by) for p in poly]
def sheet(part, facet, color, e=.27, both=True, lift=0., thick=.22):
    """Lays blocks on a facet. color: a name, or a function (px, across) -> name."""
    poly = grown(facet.poly, .07); r = [range(math.floor(min(p[k] for p in poly) / e), math.ceil(max(p[k] for p in poly) / e)) for k in (0, 1)]; cells = {}
    for i in r[0]:
        for j in r[1]:
            q = Vector(((i + .5) * e, (j + .5) * e))
            if in_polygon(tuple(q), poly): name = color(PX((facet.o + facet.u * q.x + facet.v * q.y).y), facet.across(q)) if callable(color) else color; cells[i, j, 0] = name
    f = facet.f @ Matrix.Translation((0, 0, lift - thick))
    for g in (f, MIRROR @ f) if both else (f,): m.grid(part, cells, (e, e, thick), g)
def crease(part, a, b, both=True, w=.13, name="Crease"):
    d = b - a; n = max(1, round(d.length / .7)); f = frame(a, d, (0, 0, 1) if abs(d.normalized().z) < .9 else (1, 0, 0)) @ Matrix.Translation((0, -w / 2, -w / 2))
    for g in (f, MIRROR @ f) if both else (f,): m.grid(part, {(i, 0, 0): name for i in range(n)}, (d.length / n, w, w), g)

# the body: (pixel along the side view, top, bottom, half width in pixels). Three facets on each side: back, flank and belly
def ring(px, top, low, wide): h = low - top; return [V3(px, top, 0), V3(px, top + h * .17, wide * .74), V3(px, top + h * .67, wide), V3(px, low, 0)]
RINGS = [ring(188, 822, 958, 68), ring(288, 813, 952, 77), ring(392, 828, 912, 53), ring(508, 867, 885, 11)]
# stripes: (pixel on the ridge, how many pixels it sweeps back per facet, where it ends: 1 is the edge of the back, 2 the edge of the flank, half its thickness)
STRIPES = [(214, 34, 1.0, 11), (252, 40, 2.0, 12), (298, 38, 1.8, 12), (342, 34, 2.0, 11), (384, 28, 1.8, 10), (424, 21, 1.9, 8.5), (459, 15, 1.7, 7)]
def slash(px, q, table):
    for foot, back, end, half in table:
        if q < end:
            mid = foot + back * min(q, 1.6) - back * 1.0 * max(0, q - 1.6); thick = half * min(1, .35 + 1.5 * (1 - q / end))      # one long bend, thin at the end
            if abs(px - mid) < thick: return True
    return False
TONE = ["PaperLight", "Paper", "PaperDeep"]
FLANK = []
for a, b in zip(RINGS, RINGS[1:]):
    for k in range(3):
        fc = Facet(a[k], b[k], a[k + 1], b[k + 1]); FLANK += [fc] if k == 1 else []
        def paint(px, t, k=k): return "PaperDark" if px < 207 else "Black" if k < 2 and slash(px, k + t, STRIPES) else TONE[k]      # a dark shadow behind the head
        sheet("Torso", fc, paint)
    for k in range(4): crease("Torso", a[k], b[k], k in (1, 2))
for ringed in RINGS[1:3]:
    crease("Torso", ringed[2], ringed[3])
CORE = [(188, 828, 948, 56), (288, 822, 942, 64), (392, 836, 903, 41), (500, 869, 882, 7)]            # a plain body inside, so no gap ever shows
m.grid("Torso", solid(lambda x, y, z: 170 < PX(y) < 500 and (lambda q: abs(z - Z((q[0] + q[1]) / 2)) * S / ((q[1] - q[0]) / 2) + abs(x) * S / q[2] * .55 < .93 and abs(x) * S < q[2] * .85)([next((a[n] + (b[n] - a[n]) * (max(188, PX(y)) - a[0]) / (b[0] - a[0]) for a, b in zip(CORE, CORE[1:]) if a[0] <= max(188, PX(y)) <= b[0]), 0) for n in (1, 2, 3)]),
    (-1.8, Y(500), Z(950)), (1.8, Y(170), Z(820)), .55, "PaperDeep"), (.55,) * 3)

# ---- the red stamp, with the character for tiger. It is printed right on the paper of the flank, on both sides
TIGER = [".....#......", ".....#####..", ".....#......", ".##########.", ".#...#....#.", ".#...####...", ".#####....#.", ".#....#####.", ".#..........", ".#..#####...", ".#..#...#.#.", "#.##.....##."]
def runs(part, cells, e, thick, f):
    """A flat drawing without studs: each row's neighbors of one color become one long block, which saves triangles."""
    for (i, j, _), name in cells.items():
        if cells.get((i - 1, j, 0)) == name: continue
        n = 1
        while cells.get((i + n, j, 0)) == name: n += 1
        m.grid(part, {(0, 0, 0): name}, (n * e, e, thick), f @ Matrix.Translation((i * e, j * e, 0)))
def flatly(facet, at, k):
    """A frame on a facet that reads from left to right, seen from outside. k: 1 right side, -1 left side."""
    n = Vector((facet.n.x * k, facet.n.y, facet.n.z)); u = Vector((0, k, 0)); u = (u - n * u.dot(n)).normalized(); f = Matrix((u, n.cross(u), n)).transposed().to_4x4(); f.translation = Vector((at.x * k, at.y, at.z)); return f
q, n = .098, 16; ink = {(i, j, 0): "Red" for i in range(n) for j in range(n) if i in (0, n - 1) or j in (0, n - 1)}
ink |= {(i + 2, 13 - r, 0): "Red" for r, row in enumerate(TIGER) for i, ch in enumerate(row) if ch == "#"}
for k in (1, -1): runs("Torso", ink, q, .07, flatly(FLANK[0], FLANK[0].spot(242, 877), k) @ Matrix.Translation((-n * q / 2, -n * q / 2, -.035)))

# ---- head: a long pointed snout. Two facets on each side, and a dark roof of the mouth
SK = [[V3(24, 862, 0), V3(25, 864, 2), V3(28, 870, 3)], [V3(82, 846, 0), V3(82, 856, 19), V3(80, 909, 26)], [V3(198, 814, 0), V3(198, 842, 60), V3(198, 903, 88)]]
HEADSTRIPES = [(122, 34, .95, 9), (160, 30, 1.3, 10)]
for a, b in zip(SK, SK[1:]):
    for k in range(2):
        fc = Facet(a[k], b[k], a[k + 1], b[k + 1])
        sheet("Head", fc, lambda px, t, k=k: "Black" if slash(px, k + t, HEADSTRIPES) and not (k and px < 165) else TONE[k], e=.235)
        if k and a is SK[1]: CHEEK = fc
    for k in range(3): crease("Head", a[k], b[k], k > 0)
for k in range(2): crease("Head", SK[2][k], SK[2][k + 1], w=.2, name="PaperLight")            # the back edge of the head stands out like a flap
roof = lambda px: 909 + (893 - 909) * min(1, (px - 80) / 30) if px < 110 else 893 + (px - 110) * .1
def slab(part, line, e, name, thick=.25):
    """A level-ish floor or roof from rows (px, py, half width in pixels)."""
    cells = {}
    for (p1, z1, w1), (p2, z2, w2) in zip(line, line[1:]):
        a, b = V3(p1, z1, 0), V3(p2, z2, 0); f = frame(a, b - a, (1, 0, 0)); long = (b - a).length; n = max(1, round(long / e)); cells = {}
        for i in range(n):
            w = (w1 + (w2 - w1) * (i + .5) / n) / S; k = max(1, round(w / e)); cells |= {(i, j, 0): name(j, k) if callable(name) else name for j in range(-k, k)}
        m.grid(part, cells, (long / n, e, thick), f @ Matrix.Translation((0, 0, -thick / 2)))
slab("Head", [(62, 888, 8), (80, 901, 16), (110, 889, 34), (196, 896, 72)], .3, "Mouth")
m.grid("Head", solid(lambda x, y, z: 172 < PX(y) < 200 and abs(x) * S < 56 and 880 < PY(z) < 938 - max(0, abs(x) * S - 20) * .6, (-2, Y(200), Z(950)), (2, Y(160), Z(840)), .4, "Mouth"), (.4,) * 3)      # the throat
JR = [[V3(92, 966, 23), V3(91, 976, 21), V3(95, 985, 0)], [V3(188, 904, 80), V3(188, 936, 68), V3(188, 966, 0)]]
for k in range(2): sheet("Jaw", Facet(JR[0][k], JR[1][k], JR[0][k + 1], JR[1][k + 1]), ("PaperLight", "PaperDeep")[k], e=.25)
for k in range(3): crease("Jaw", JR[0][k], JR[1][k], k < 2)
m.grid("Jaw", {(i, j, 0): ("PaperLight", "Paper")[j < 1] for i in range(-2, 2) for j in range(3)}, (.25, .19, .25), Matrix(((1, 0, 0, 0), (0, 0, 1, Y(95) - .1), (0, 1, 0, Z(984)), (0, 0, 0, 1))))
slab("Jaw", [(95, 971, 19), (186, 918, 66)], .3, lambda j, k: "Tongue" if -2 <= j < 2 and k > 2 else "Mouth")
m.grid("Head", {(i, j, k): "Mouth" for i in (-1, 0) for j in range(-60, 60) for k in range(-20, 10) if in_polygon(((j + .5) * .25, (k + .5) * .25), P((112, 890), (186, 890), (186, 936), (170, 934)))}, (.25,) * 3)      # red behind the teeth
def tooth(part, at, up, w, h, turn=False):
    """A folded triangle: stepped to a sharp point. up: 1 stands on the jaw, -1 hangs from the snout. turn: across the front instead of along the side."""
    steps = 4
    for i in range(steps):
        q = w * (1 - i / steps); lo, hi = sorted((up * (i * h / steps - (.12 if i == 0 else 0)), up * (i + 1) * h / steps)); a, b = (q, .17) if turn else (.17, q)
        for k in (1, -1): m.grid(part, {(0, 0, 0): "Tooth"}, (a, b, hi - lo), Matrix.Translation((k * at.x - a / 2, at.y - b / 2, at.z + lo)))
def rim(a, b, t): return a.lerp(b, t)
for t, h in ((.07, .7), (.3, .66), (.52, .56), (.72, .42)):
    p = rim(SK[1][2], SK[2][2], t); tooth("Head", Vector((p.x - .1, p.y, p.z + .05)), -1, .58, h)
for t, h in ((.14, .62), (.36, .56), (.57, .46)):
    p = rim(JR[0][0], JR[1][0], t); tooth("Jaw", Vector((p.x - .1, p.y, p.z - .03)), 1, .54, h)
tooth("Head", V3(76, 905, 12), -1, .5, .55, True); tooth("Jaw", V3(94, 967, 11), 1, .46, .5, True)
# a triangle of paper folded over the corner of the mouth
FLAP = [(156, 899), (201, 890), (190, 956)]
def flap(part, pts, out, name="PaperLight", edge="PaperDark", e=.2):
    """An extra sheet over the side of the body, with a darker shadow peeking out under it. out: half width in pixels there."""
    for grow, color, lift in ((1.0, name, .1), (1.13, edge, 0)):
        mid = [sum(p[k] for p in pts) / len(pts) for k in (0, 1)]; poly = [tuple(mid[k] + (p[k] - mid[k]) * grow for k in (0, 1)) for p in pts]; poly = P(*poly)
        cells = {(j, k, 0): color for j in range(-60, 60) for k in range(-30, 30) if in_polygon(((j + .5) * e, (k + .5) * e), poly)}
        f = Matrix(((0, .5, 1, (out + .5 * 890 - .5 * 885) / S + lift), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        for g in (f, MIRROR @ f): m.grid(part, cells, (e, e, .14), g)
flap("Head", FLAP, 86, "Paper")

# ---- angry eyes, each under a heavy black brow
EYE = ["K K K . . . . . . . .", "K K K K K K . . . . .", ". K K K K K K K K . .", ". K Y Y K K K K K K K", ". K Y Y Y K K Y K K K", ". K A Y Y K K Y Y K .", ". . K A Y Y Y Y K . .", ". . . K K K K K . . ."]
e = .15; rows = [r.split() for r in EYE]; ink = {"K": "Ink", "Y": "Yellow", "A": "Amber"}; spot = CHEEK.spot(127, 866)
for k in (1, -1):       # mirrored, so both eyes look forward
    f = flatly(CHEEK, spot, k); cells = {((i if k > 0 else 10 - i), 7 - r, 0): ink[ch] for r, row in enumerate(rows) for i, ch in enumerate(row) if ch != "."}
    runs("Head", cells, e, .12, f @ Matrix.Translation((-5.5 * e, -4 * e, -.03)))

# ---- fins: paper at the foot, and a zigzag edge to the orange tip
g = .24; gs = (g, g, g)
def dip(foot, tip, start, main="PaperLight", tooth_=.96, deep=.6):
    """Color function: orange from `start` studs out, with a sharp zigzag edge. The foot has a darker fold."""
    a, d = Vector(foot), (Vector(tip) - Vector(foot)).normalized(); w = Vector((-d.y, d.x))
    def color(u, v):
        p = Vector((u, v)) - a; x = p.dot(w) / tooth_ % 1; far = p.dot(d) - start - deep * (1 - abs(2 * x - 1)) * 1.3
        return main if far < 0 else "OrangeDeep" if 0 <= far < .0 else "Orange"
    return color
def cut(cells, test): return {b: v for b, v in cells.items() if test(*((q + .5) * g for q in b))}
def fin(name, pivot, cells): m.part(name, pivot); m.grid(name, cells, gs)
def hem(cells, poly, name="Paper"):
    """An extra flap of paper on both faces of an upright fin, with a shadow along its edge."""
    on = {(j, k) for j in range(-60, 60) for k in range(-40, 40) if in_polygon(((j + .5) * g, (k + .5) * g), P(*poly))}
    for (i, j, k) in list(cells):
        if (j, k) in on:
            for x in (-2, 1): cells[x, j, k] = name
        elif any((j + a, k + b) in on for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): cells[i, j, k] = "PaperDark"
    return cells
dorsal = hem(upright(P((258, 824), (306, 756), (356, 732), (424, 702), (404, 740), (392, 774), (380, 828), (380, 836), (258, 834)), g, dip(P((320, 822))[0], P((410, 712))[0], 1.2)), [(262, 832), (312, 762), (330, 800), (322, 832)]); CREASE = Z(772)
fin("DorsalFin", (0, Y(325), Z(822)), cut(dorsal, lambda x, y, z: z < CREASE)); fin("DorsalTip", (0, Y(345), CREASE), cut(dorsal, lambda x, y, z: z >= CREASE))
fin("BackFin", (0, Y(432), Z(840)), upright(P((406, 846), (428, 820), (468, 804), (456, 832), (452, 856)), g, dip(P((425, 846))[0], P((462, 810))[0], .2, deep=.3)))
fin("AnalFin", (0, Y(438), Z(898)), upright(P((420, 890), (430, 906), (464, 932), (468, 898), (460, 882)), g, dip(P((440, 890))[0], P((462, 930))[0], .25, deep=.3)))
fin("ChinFin", (0, Y(222), Z(954)), upright(P((200, 948), (214, 994), (246, 962), (246, 948)), g, dip(P((226, 950))[0], P((214, 992))[0], .25, "Paper", deep=.3)))
m.grid("Tail", upright(P((478, 862), (500, 862), (524, 868), (524, 884), (500, 888), (478, 888)), g, "Paper"), gs)
UP, DOWN = [(488, 880), (508, 832), (532, 798), (568, 770), (630, 742), (604, 790), (584, 836), (558, 862), (540, 880)], [(488, 872), (540, 872), (556, 892), (570, 934), (584, 992), (544, 964), (512, 928)]
fin("TailUpper", (0, Y(500), Z(874)), hem(upright(P(*UP), g, dip(P((505, 872))[0], P((624, 748))[0], 1.5)), [(490, 880), (512, 832), (532, 850), (536, 880)]))
fin("TailLower", (0, Y(500), Z(876)), upright(P(*DOWN), g, dip(P((508, 874))[0], P((580, 988))[0], 1.0)))
WING = [(-.25, 1.2), (.6, 1.05), (1.55, .5), (3.6, -2.3), (2.3, -1.75), (1.1, -1.35), (-.25, -1.2)]; HALF = 1.92
paint = dip((0, 0), (3.2, -1.7), 1.15); wing = flat(WING, g, lambda u, v: "PaperDark" if u < .22 else paint(u, v), 2)
f = frame((1.72, Y(240), Z(906)), (.84, -.06, -.54), (0, 1, 0)); out = f.to_3x3() @ Vector((1, 0, 0))
both_sides(m, "Fin", f.translation, {b: v for b, v in wing.items() if (b[0] + .5) * g < HALF}, (g, g, .18), f)
both_sides(m, "FinTip", f.translation + out * HALF, {b: v for b, v in wing.items() if (b[0] + .5) * g >= HALF}, (g, g, .18), f)
belly = [(-.2, .65), (.6, .45), (1.6, -.95), (.8, -.75), (-.2, -.7)]
both_sides(m, "Pelvic", (1.3, Y(370), Z(890)), flat(belly, g, dip((0, 0), (1.6, -.9), .45, deep=.3), 2), (g, g, .18), frame((1.3, Y(370), Z(890)), (.66, -.1, -.74), (0, 1, 0)))
