"""Glass Wyrm, an ice blue crystal dragon with antlers, rune plates and long white whiskers. Sheet 07-The-Void-3000m/61-63.png, row 3."""


def KIND(r):
    """The shared Serpent swim, plus one stiff bone for the antlers. They reach far back over the body, so without it they would bend with the spine."""
    k = r["KINDS"]["Serpent"]; return {**k, "seconds": 2.4, "bob": .2, "fins": [*k["fins"], r["hinge"]("Antlers", "Head", r["Z"], [(r["X"], 1, 1.2)])]}


m = StudModel("GlassWyrm", [("Ice", "D8F2FF", True), ("Sky", "9AD8FA", True), ("Blue", "3C93E4", True), ("BlueDeep", "1F62BE", True), ("Lilac", "B79AF6", True), ("Whisker", "F6F5FF", True), ("WhiskerDeep", "CFCFEC", True),
    ("Rune", "F4FCFF", False), ("Ink", "101A3C", False), ("Yellow", "FFD01C", False), ("Amber", "F5A000", False)], OUT)
S = 17.5
Y = lambda px: (330 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (900 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
def on(table, v): return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])

# ---- body: armor plates, each with a pale rim, and a dark joint between them. (pixel, top, bottom, half width in pixels)
c = .65; s = (c, c, c)
ROWS = [(150, 856, 926, 32), (190, 860, 946, 36), (235, 872, 960, 38), (285, 874, 956, 38), (330, 865, 946, 37), (380, 861, 936, 33), (430, 867, 930, 29), (470, 877, 928, 25), (510, 884, 922, 20), (552, 889, 919, 15)]
RINGS = [(182, 230), (230, 280), (280, 345), (345, 422), (422, 486), (486, 530), (530, 560)]         # where each plate starts and ends
def ring(px):
    a, b = next(((a, b) for a, b in RINGS if a <= px < b), (0, 0)); return (px - a, b - px) if b else (99, 99)
def body_skin(x, y, z):                  # clean blue bands: a pale edge in front, a dark joint behind
    a, b = ring(330 - y * S); return "BlueDeep" if b < 11 else "Ice" if a < 11 else "Blue"
def in_body(x, y, z):
    px, py = 330 - y * S, 900 - z * S
    if not 150 < px < 556: return False
    t, b, w = (on([(r[0], r[n]) for r in ROWS], px) for n in (1, 2, 3)); near = ring(px)[1] < 11; grow = -4 if near else 3; h = (b - t) / 2 + grow
    u, v = abs(x) * S / (w + grow), abs(py - (t + b) / 2) / h; return max(u, v, (u + v) / 1.42) <= 1
body = solid(in_body, (-3, Y(556), Z(975)), (3, Y(150), Z(845)), c, body_skin)
m.part("Head", (0, Y(168), Z(885))); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, Y(538), Z(904)))
tail = {b: v for b, v in body.items() if 330 - (b[1] + .5) * c * S > 538}
m.grid("Torso", {b: v for b, v in body.items() if b not in tail}, s); m.grid("Tail", tail, s)

# ---- runes: a diamond on both sides of every big plate
def rune(px, size):
    n = Vector((1, 0, 0)); t, b, w = (on([(r[0], r[k]) for r in ROWS], px) for k in (1, 2, 3)); up = Vector((0, 1, 0)); side = up.cross(n)
    at = Vector(((w + 3) / S + .22, Y(px), Z((t + b) / 2 - 7)))
    f = Matrix((up, n.cross(up), n)).transposed().to_4x4(); q = size / 5
    for j in range(-5, 5):
        row = [i for i in range(-6, 6) if 2.7 < abs(i + .5) * .85 + abs(j + .5) <= 5.1]
        for a in [i for i in row if i - 1 not in row]:
            e = a
            while e in row: e += 1
            f.translation = at
            for g in (Matrix.Identity(4), MIRROR): m.grid("Torso", {(0, 0, 0): "Rune"}, ((e - a) * q, q, .6), g @ f @ Matrix.Translation((a * q, j * q, -.32)))
for px, size in ((317, 1.2), (388, 1.15), (458, .9)): rune(px, size)

# ---- crystal fins: pale, with lilac tips
e = .66
def crystal(foot, tip):
    """Color function for a blade that runs from foot to tip: clean bands, so it stays readable from far away."""
    a, d = Vector(foot), Vector(tip) - Vector(foot)
    def color(u, v):
        t = (Vector((u, v)) - a).dot(d) / d.length_squared; return "Sky" if t < .66 else "Lilac"
    return color
def leaf(long, wide): return flat([(-.9, -wide * .3), (-.9, wide * .3), (long * .3, wide * .5), (long * .5, wide * .5), (long * .8, wide * .24), (long + .1, .1), (long + .1, -.1), (long * .8, -wide * .24), (long * .5, -wide * .5), (long * .3, -wide * .5)], e, crystal((-.9, 0), (long, 0)), thick=1)
def shard(part, f, long, wide):
    """A leaf with one more thin block, so it ends in a point."""
    m.grid(part, leaf(long, wide), (e, e, .75), f); m.grid(part, {(0, 0, 0): "Lilac"}, (1.7, .6, .45), f @ Matrix.Translation((long - 1.1, -.3, .15)))
def blade(part, foot, tip, wide):
    """A crystal on the middle line, from foot to tip (sheet pixels). Its blocks line up with the blade, so both edges step down evenly to a point."""
    a, b = (Vector((0, *q)) for q in P(foot, tip)); f = frame(a, b - a, (0, 1, .01)); shard(part, f @ Matrix.Translation((0, 0, -.375)), (b - a).length, wide)
# one row on the back and one under the belly, a crystal for each plate, with gaps between them
for foot, tip, wide in (((250, 880), (286, 832), 2.4), ((310, 874), (354, 808), 2.6), ((381, 870), (424, 806), 2.6), ((452, 877), (488, 826), 2.4), ((508, 891), (532, 856), 1.4),
                        ((310, 944), (350, 998), 2.4), ((381, 930), (420, 984), 2.4), ((452, 924), (486, 970), 2.2), ((509, 918), (530, 944), 1.3)): blade("Torso", foot, tip, wide)
both_sides(m, "Fin", (1.7, Y(212), Z(938)), leaf(5.4, 2.6), (e, e, .75), frame((1.6, Y(208), Z(936)), (.62, -.58, -.52), (.0, .65, .75)))

# ---- tail: three big blades up and down, and two more to the sides
for foot, tip, wide in (((548, 896), (652, 800), 3.2), ((552, 903), (660, 903), 2.5), ((548, 910), (646, 994), 3.2)): blade("Tail", foot, tip, wide)
f = frame((.3, Y(546), Z(904)), (.6, -.8, 0), (.8, .6, 0))
for g in (f, MIRROR @ f): shard("Tail", g, 6.4, 2.5)

# ---- head: a long snout over a jaw with fangs
h = .5; hs = (h, h, h)
SKULL = [(14, 886, 903, 10), (30, 879, 908, 14), (62, 872, 910, 18), (92, 857, 911, 26), (118, 843, 914, 34), (150, 840, 922, 38), (180, 848, 926, 34)]
JAW = [(38, 914, 924, 9), (64, 912, 931, 14), (100, 908, 936, 21), (150, 904, 938, 28)]
def face(x, y, z): return "Sky" if 900 - z * S > 897 else "Ice"
skull = hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in SKULL], h, face, power=2.3)
jaw = {b: v for b, v in hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in JAW], h, lambda x, y, z: "Sky", power=2.5).items() if b not in skull}
head = {**skull, **jaw}
gap = math.floor(Z(911) / h)
for b in list(head):                      # the open mouth: one row of blocks, dark and set back
    px = 330 - (b[1] + .5) * h * S
    if b[2] == gap and px < 104:
        if (b[0] + 1, b[1], b[2]) not in head or (b[0] - 1, b[1], b[2]) not in head or px < 32: head[b] = None
        else: head[b] = "Ink"
head = {b: v for b, v in head.items() if v}
EYEBALL = [". D D D . . . . . . .", "D A A A D D . . . . .", "D Y Y Y K Y D D D . .", "D Y Y Y K K Y Y Y D D", ". D Y Y K K Y Y Y D .", ". . D D Y Y Y D D . .", ". . . . D D D . . . ."]
eyes(m, "Head", head, h, at=(1.6, Y(102), Z(882)), out=(.8, .56, .16), size=1.75, pattern=EYEBALL, colors={"D": "Ink", "K": "Ink", "Y": "Yellow", "A": "Amber"}, skin="Ink")
m.grid("Head", head, hs)
for k in (1, -1):
    spike(m, "Head", (k * .8, Y(36), Z(905)), (0, .05, -1), .65, 1.8, "Rune"); spike(m, "Head", (k * .85, Y(70), Z(928)), (k * .1, -.4, -1), 1.0, 2.0, "Sky")       # a fang and a beard
    m.grid("Head", {(0, 0, 0): "Ink"}, (.3, .16, .3), Matrix.Translation((k * .5 - .15, Y(15) - .1, Z(890))))
    brow = frame((k * .7, Y(70), Z(863)), (k * .4, -.86, .32), (0, .3, 1))          # one clean brow over each eye, out to a point
    for i, w in enumerate((.6, .9, .9, .7, .4)): m.grid("Head", {(0, 0, 0): "Blue"}, (1.05, w, w), brow @ Matrix.Translation((i, -w / 2, -w / 2)))
def frill(at, along, up, long, wide):
    b = .6; cells = flat([(-.4, -wide * .4), (-.4, wide * .4), (long * .4, wide * .5), (long, 0), (long * .4, -wide * .5)], b, lambda u, v: "Lilac" if u > long * .72 else "Sky", thick=1)
    for g in (frame(at, along, up), MIRROR @ frame(at, along, up)): m.grid("Head", cells, (b, b, .6), g)
frill((1.8, Y(140), Z(866)), (.66, -.6, .5), (-.4, 0, 1), 4.6, 2.2); frill((1.8, Y(142), Z(904)), (.7, -.7, -.12), (.1, 0, 1), 4.6, 2.2)

# ---- antlers and whiskers: square lines that get thin at the end. Points are (pixel along the side view, pixel down, pixels out from the middle)
def line(paths, b, color):
    cells = {}
    for path, last in paths:
        V = [Vector((x / S / b, Y(p) / b, Z(q) / b)) for p, q, x in path]; long = sum((q - p).length for p, q in zip(V, V[1:])); done = 0
        for p, q in zip(V, V[1:]):
            n = max(2, int((q - p).length * 3))
            for i in range(n + 1):
                o = p.lerp(q, i / n); far = (done + (q - p).length * i / n) / long; w = 1 if last and far > .8 else 2; lo = [round(v - w / 2) for v in o]
                for d in range(w ** 3): cells.setdefault((lo[0] + d % w, lo[1] + d // w % w, lo[2] + d // w ** 2), color(far, last, d // w ** 2))
            done += (q - p).length
    return cells
def horn(far, last, layer):
    return "Sky" if not last or far < .5 else "Lilac"
a = .5; antler = line([([(146, 852, 24), (176, 812, 48), (208, 774, 68)], 0), ([(208, 774, 68), (234, 740, 80), (246, 702, 86)], 1), ([(172, 818, 45), (176, 820, 84), (170, 782, 122)], 1), ([(208, 774, 68), (240, 772, 92), (274, 732, 114)], 1)], a, horn)
m.part("Antlers", (0, Y(146), Z(850))); m.grid("Antlers", antler, (a, a, a)); m.grid("Antlers", mirrored(antler), (a, a, a))
w = .44; hair = line([([(26, 897, 12), (34, 895, 36), (56, 906, 62), (92, 928, 84), (140, 946, 98), (190, 948, 106), (240, 932, 114), (290, 930, 118), (330, 948, 112)], 1)], w, lambda far, last, layer: "Whisker" if layer or far > .86 else "WhiskerDeep")
m.part("RightWhisker", (12 / S, Y(24), Z(897))); m.grid("RightWhisker", hair, (w, w, w)); m.part("LeftWhisker", (-12 / S, Y(24), Z(897))); m.grid("LeftWhisker", mirrored(hair), (w, w, w))

# the whole model a little smaller, to 34 studs from nose to tail
K = .9; ONE = Matrix.Identity(4)
m.parts = {n: (at * K, [(cells, size * K, f) if f == ONE else (cells, size, Matrix.Scale(K, 4) @ f) for cells, size, f in grids]) for n, (at, grids) in m.parts.items()}
