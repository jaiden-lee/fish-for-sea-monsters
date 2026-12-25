"""Sickle, a midnight blue thresher shark with a huge purple sickle for a tail. Sheet 05-The-Abyss-800m/40-42.png, row 3."""
def KIND(r):
    """The stock Fish, but the long upper tail blade is its own whip: five bones that each follow the one before a little later."""
    k = dict(r["KINDS"]["Fish"]); Z = r["Z"]
    k.update(turn=(5, 10, 24), lobes=None, seconds=1.5)
    k["fins"] = [*k["fins"], r["limb"]("Blade", "Tail", (0, -1, 0), [(Z, 7, 1.5, math.tau * .8 + .5)], bones=5, lag=.5)]
    return k


m = StudModel("Sickle", [("Navy", "262C7E", True), ("NavyLight", "343B9A", True), ("NavyDeep", "1B2061", True), ("Grey", "C6C8DE", True), ("GreyDeep", "A3A6C6", True), ("Lip", "5B5F8C", True),
    ("Violet", "4B2AA8", True), ("Purple", "A524FF", True), ("Orchid", "C45CFF", True), ("Glow", "46F5F5", True), ("Dark", "0E1138", False), ("Cyan", "46F5F5", False), ("White", "D8FFFF", False)], OUT)
c = .38; s = (c, c, c); S = 34
Y = lambda px: (330 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (890 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
line = lambda pts, v: next((a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:]) if a[0] <= v <= b[0]), pts[0][1] if v < pts[0][0] else pts[-1][1])
at = lambda b: (330 - (b[1] + .5) * c * S, 890 - (b[2] + .5) * c * S)
def near(p, path):                        # distance from a point to a line of points
    best = 99
    for a, b in zip(path, path[1:]):
        d = (b[0] - a[0], b[1] - a[1]); t = min(1, max(0, ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]) / (d[0] ** 2 + d[1] ** 2))); best = min(best, math.hypot(p[0] - a[0] - d[0] * t, p[1] - a[1] - d[1] * t))
    return best

# ---- body: (pixel along the side view, top, bottom, half width in pixels)
HEAD, TAIL = 175, 388
rows = [(32, 870, 902, 14), (50, 863, 919, 25), (75, 856, 931, 36), (100, 850, 938, 45), (140, 843, 944, 51), (190, 837, 947, 56), (240, 835, 946, 56), (290, 838, 938, 52), (340, 846, 924, 42), (380, 856, 909, 30), (410, 862, 902, 21), (432, 866, 896, 15)]
BELLY = [(32, 893), (60, 894), (95, 893), (125, 903), (150, 897), (180, 912), (212, 916), (240, 903), (262, 903), (346, 903), (348, 890), (440, 890)]
J = lambda px: math.floor(Y(px) / c)
GILL = {(J(188) - 3 * n - d, k) for n in range(3) for k, d in ((2, 0), (1, 1), (0, 1), (-1, 1), (-2, 0))}
def skin(x, y, z):
    px, py, a = 330 - y * S, 890 - z * S, abs(x) * S; j, k = math.floor(y / c), math.floor(z / c); low = line([(r[0], r[2]) for r in rows], px)
    if a > 30 and (j, k) in GILL and px < 250: return "Glow"
    if py > line(BELLY, px):
        if k == math.floor(Z(912) / c) and px < 128: return "Lip"
        return "GreyDeep" if py > low - 13 and px > 60 else "Grey"
    return "NavyLight" if py < line([(r[0], r[1]) for r in rows], px) + 15 and px < 390 else "NavyDeep" if py > line(BELLY, px) - 13 else "Navy"
body = hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in rows], c, skin, power=2.7)
for n, steps in enumerate(((0, 0, 0), (0, 0, 0), (0, 0), (0, 0))):           # pale bars on the flank
    j = J(262) - 3 * n; top = max(b[2] for b in body if b[1] == j - 1) - 1
    for k, back in enumerate(steps): i = max(b[0] for b in body if b[1:] == (j - back, top - k)); body[i, j - back, top - k] = body[-1 - i, j - back, top - k] = "Grey"
head = {b: v for b, v in body.items() if at(b)[0] < HEAD}; torso = {b: v for b, v in body.items() if HEAD <= at(b)[0]}
m.part("Head", (0, Y(HEAD), Z(885))); m.part("Torso", (0, 0, 0))
EYE_SLY = ["D D D . . . . . . . . .", "D D C D D D . . . . . .", "D D C C C D D D . . . .", "D D C W W C C D D D . .", "D D C C W W C C C D D .", ". D D C C C C C C C D D", ". . D D C C C C C D D .", ". . . . D D D D D D . ."]      # back edge first
eyes(m, "Head", head, c, at=(1.35, Y(118), Z(879)), out=(.93, .36, .06), size=1.2, pattern=EYE_SLY, colors={"D": "Dark", "C": "Cyan", "W": "White"}, skin="NavyDeep")
m.grid("Head", head, s); m.grid("Torso", torso, s)

# ---- fins: a lighter front edge, a dark back edge and one long glowing slash
def fin(name, pivot, poly, lead, trail=()):
    a, b = P(*lead), P(*trail) if trail else None
    m.part(name, pivot); m.grid(name, upright(P(*poly), c, lambda y, z: "NavyLight" if near((y, z), a) < c * 1.2 else "NavyDeep" if b and near((y, z), b) < c * 1.1 else "Navy"), s)
def slash(part, a, b, at_x, q=None, width=.14):
    """A glowing slash from a to b on a fin's flat side: straight bars, so it's thickest in the middle."""
    a, b = Vector(a), Vector(b); d = b - a; n = round(d.length / width); d.normalize(); w = d.orthogonal() if d.orthogonal().y > 0 else -d.orthogonal()
    f = Matrix(((*[0, 0], 1), (d.x, w.x, 0), (d.y, w.y, 0))).to_4x4(); f.translation = (at_x, a.x, a.y)
    cells = {(i, 0, 0): "Cyan" for i in range(n)}; cells.update({(i, j, 0): "Cyan" for j in (-1, 1) for i in range(round(n * .2), round(n * .8))})
    for g in q or (Matrix.Identity(4), MIRROR): m.grid(part, cells, (width, width, .1), g @ f)
fin("DorsalFin", (0, Y(285), Z(850)), [(236, 840), (272, 795), (310, 772), (352, 760), (348, 790), (330, 815), (322, 850), (320, 872), (245, 872)], [(236, 840), (275, 795), (310, 777), (354, 762)], [(350, 768), (332, 805), (320, 860)])
slash("DorsalFin", *P((284, 832), (326, 786)), c - .03)
fin("BackFin", (0, Y(362), Z(868)), [(338, 858), (360, 836), (392, 828), (388, 850), (380, 872), (345, 878)], [(338, 858), (360, 836), (388, 828)])
fin("AnalFin", (0, Y(352), Z(905)), [(326, 916), (346, 940), (386, 950), (380, 925), (370, 900), (330, 895)], [(326, 922), (346, 942)])
fin("BellyFin", (0, Y(215), Z(935)), [(182, 935), (192, 966), (228, 990), (236, 935)], [(182, 940), (194, 968)])
fin("Tail", (0, Y(TAIL), Z(882)), [(372, 862), (440, 856), (446, 868), (438, 888), (452, 915), (470, 948), (428, 938), (400, 916), (380, 898)], [(385, 904), (400, 916), (428, 938), (470, 948)], [(436, 888), (452, 915), (468, 942)])

# ---- the blade: navy at the root, then violet, with a bright purple cutting edge
OUTER = [(384, 868), (398, 838), (415, 813), (440, 788), (470, 764), (500, 747), (532, 737), (565, 733), (600, 729), (635, 731), (670, 742)]
INNER = [(670, 750), (635, 753), (600, 757), (565, 766), (532, 783), (500, 806), (472, 836), (450, 868), (440, 880)]
edge = P(*INNER); back = P(*OUTER)
def steel(y, z):
    px = 330 - y * S
    if px > 440 and near((y, z), edge) < c * 1.25: return "Purple"
    if px < 440: return "NavyLight" if near((y, z), back) < c * 1.2 else "Navy"
    return "Violet" if px < 492 else "Orchid"
m.part("Blade", (0, Y(405), Z(860))); m.grid("Blade", upright(P(*OUTER, *INNER), c, steel), s)

lead = [(0, 1.0), (1.4, 1.0), (2.9, .3), (4.2, -1.1)]
side = flat([(0, -.8), *lead, (3.9, -1.45), (2.4, -.85)], c, lambda a, b: "NavyLight" if near((a, b), lead) < c * 1.2 else "NavyDeep" if b < -.4 else "Navy")
f = frame((1.2, Y(245), Z(915)), (.76, -.47, -.46), (0, .4, 1))
both_sides(m, "Fin", (1.3, Y(245), Z(915)), side, (c, c, .19), f)
turn = Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1)))       # slash() draws on a (y, z) plane, the fin lies on (x, y)
for name, g in (("RightFin", f), ("LeftFin", MIRROR @ f)):
    for w in (.17, -.27): slash(name, (1.1, .2), (3.3, -.65), w, q=[g @ turn])
