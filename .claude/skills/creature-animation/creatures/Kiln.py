"""Kiln, a horned and striped lionfish with big spiny fins. Sheet 06-Volcanic-Trench-1500m/46-48.png, row 3."""
KIND = "Fish"
m = StudModel("Kiln", [("Red", "E01A1E", True), ("RedDeep", "B31226", True), ("Maroon", "841830", True), ("MaroonDeep", "6A1028", True), ("Orange", "FC6A10", True), ("OrangeDeep", "EE4A12", True),
    ("Cream", "F6D9B4", True), ("CreamDeep", "DFB990", True), ("Bone", "FDDEAC", True), ("Jaw", "CF9E70", True), ("Ink", "1C1018", False), ("Amber", "FFA800", False), ("Light", "FFE14A", False),
    ("Maw", "4A0C16", False), ("Tooth", "FFF0D2", False), ("Lid", "E01A1E", False)], OUT)
c = .52; s = (c, c, c); e = .5; S = 21.5        # e: finer blocks for fins, horns and teeth
Y = lambda px: (350 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (890 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
PX = lambda y: 350 - y * S
PY = lambda z: 890 - z * S


def sweep(path, e, color):
    """Square steps along a path of (x, y, z, blocks thick). color: a name, or a function of how far along it is, 0 to 1."""
    cells = {}; pts = [(Vector(p[:3]), p[3]) for p in path]; total = sum((b[0] - a[0]).length for a, b in zip(pts, pts[1:])); done = 0
    for (a, na), (b, nb) in zip(pts, pts[1:]):
        long = (b - a).length; steps = max(2, int(long / e * 4))
        for t in range(steps + 1):
            t /= steps; n = max(1, round(na + (nb - na) * t)); lo = [round(v / e - n / 2) for v in a.lerp(b, t)]; name = color((done + long * t) / total) if callable(color) else color
            for i in range(n):
                for j in range(n):
                    for k in range(n): cells[lo[0] + i, lo[1] + j, lo[2] + k] = name
        done += long
    return cells


# ---- body: (pixel along the side view, top, bottom, half width in pixels)
rows = [(190, 850, 946, 42), (225, 843, 950, 47), (262, 837, 948, 48), (300, 836, 942, 46), (350, 842, 935, 41), (400, 856, 923, 32), (440, 868, 914, 24), (475, 873, 908, 18), (492, 874, 907, 16)]
def stripe(x, y, z):
    """Cream and red bands, two blocks each."""
    j = math.floor((y - Y(222)) / c); low = PY(z) > 922
    if j % 4 < 2: return "CreamDeep" if low else "Cream"
    return "Maroon" if low or PY(z) < 852 else "RedDeep"
torso = hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in rows], c, stripe, power=2.5)

# ---- head: a wedge-shaped skull over a heavy cream jaw
def skull_color(x, y, z):
    px, py = PX(y), PY(z); a = abs(x) * S
    if px < 172 and a < 17 and py < 880: return "OrangeDeep" if a > 11 else "Orange"          # the ridge of the nose
    if py > 886 and px < 178: return "OrangeDeep"
    if px > 211: return "Maroon"
    if px > 190: return "RedDeep" if py > 870 else "Red"
    return "Red" if py < 884 else "OrangeDeep"
skull = hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in [(100, 872, 893, 15), (110, 863, 897, 25), (132, 853, 900, 40), (165, 845, 903, 53), (195, 843, 935, 58), (222, 846, 942, 52)]], c, skull_color, power=2.7)
def jaw_color(x, y, z):
    px, py = PX(y), PY(z)
    if py < 943 and abs(x) * S < 12 + (px - 104) * .55 and 112 < px < 170: return "Maw"      # the floor of the mouth
    if px > 176: return "RedDeep" if py < 940 else "Maroon"
    return "CreamDeep" if py < 942 else "Jaw"
jaw = hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in [(104, 934, 953, 24), (118, 932, 961, 36), (146, 928, 962, 47), (170, 908, 958, 54), (184, 900, 954, 56), (206, 900, 950, 54)]], c, jaw_color, power=2.9)
maw = hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in [(138, 890, 940, 38), (170, 890, 940, 46), (190, 890, 940, 46)]], c, "Maw", power=4)
head = {**maw, **skull, **jaw}
HEAD = 200; head = {b: v for b, v in head.items() if PX((b[1] + .5) * c) < 222}; torso = {b: v for b, v in torso.items() if b not in head and PX((b[1] + .5) * c) > 196}
m.part("Head", (0, Y(HEAD), Z(890))); m.part("Torso", (0, 0, Z(890)))
ANGRY = ["K K . . . . . . . . . .", "K K K K . . . . . . . .", "K A A K K K . . . . . .", "K A A A A K K K . . . .", "K A L L A K K A K K . .", "K A L L A K K A A K K .", ". K A A A K K A A A K K", ". . K K A A A A A K K K", ". . . . K K K K K K K ."]
eyes(m, "Head", head, c, at=(1.8, Y(138), Z(878)), out=(.7, .7, .12), size=1.9, pattern=ANGRY, colors={"K": "Ink", "A": "Amber", "L": "Light"}, skin="Ink")
m.grid("Head", head, s); m.grid("Torso", torso, s)

def both(part, cells, scale=(e, e, e)): m.grid(part, cells, scale); m.grid(part, mirrored(cells), scale)
# horns: slim, out to the side, then a kink up and back to a sharp point
h = .37; H3 = (h, h, h)
both("Head", sweep([(38 / S, Y(176), Z(856), 3), (78 / S, Y(180), Z(848), 3), (82 / S, Y(184), Z(836), 2.4), (84 / S, Y(190), Z(802), 2), (100 / S, Y(224), Z(774), 2), (114 / S, Y(250), Z(752), 2), (122 / S, Y(264), Z(738), 1)], h, "Bone"), H3)
# red ears behind the eyes
both("Head", sweep([(50 / S, Y(192), Z(876), 4), (64 / S, Y(208), Z(858), 3), (74 / S, Y(224), Z(838), 2), (80 / S, Y(232), Z(824), 1)], e, "Red"))
# nose horns
both("Head", sweep([(15 / S, Y(116), Z(866), 2), (17 / S, Y(123), Z(852), 1.6), (19 / S, Y(132), Z(838), 1)], h, "Bone"), H3)

# teeth: two long fangs above, tusks and small teeth below
def tooth(x, px, py, up, wide, long):
    for k in (1, -1): spike(m, "Head", (k * x / S, Y(px), Z(py)), (0, .1, up), wide, long, "Tooth", steps=4)
tooth(21, 111, 895, -1, .8, 1.5)
tooth(35, 119, 935, 1, .8, 1.5); tooth(10, 110, 936, 1, .6, .75)

# ---- fins: skin in bands of dark red, orange and red between long bone spines
def fan(spines, skin, bands, start=0.):
    """spines: (foot, tip, how far along the skin ends) in sheet pixels. start: where they begin, so they don't crowd at the foot. skin: outline of the membrane. Gives (u, v) -> color, in sheet pixels."""
    def color(px, py):
        p = Vector((px, py))
        for foot, tip, end in spines:
            a, b = Vector(foot), Vector(tip); d = b - a; t = (p - a).dot(d) / d.length_squared; off = abs((p.x - a.x) * d.y - (p.y - a.y) * d.x) / d.length
            if start <= t <= 1 and off < (4.9 if t < end else 1.6 + 6.4 * (1 - (t - end) / (1 - end))): return "Bone"
        if in_polygon((px, py), skin): return bands(px, py)
    return color
def stand(color, box, e, half=1):
    x0, y0, x1, y1 = box; cells = {}
    for j in range(math.floor(Y(x1) / e), math.ceil(Y(x0) / e)):
        for k in range(math.floor(Z(y1) / e), math.ceil(Z(y0) / e)):
            name = color(PX((j + .5) * e), PY((k + .5) * e))
            if name:
                for i in range(-half, half): cells[i, j, k] = name
    return cells
def tidy2(cells):
    """Drops lone blocks at the edge."""
    for _ in range(2):
        for b in [b for b in cells if sum((b[0], b[1] + p, b[2] + q) in cells for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1))) < 1]: del cells[b]
    return cells
E3 = (e, e, e)
def spread(root, angles, reach, web, dip):
    """An even fan. Gives its spines and its skin, which dips in between the spines. angles: degrees down from straight back."""
    at = lambda d, q: (root[0] + q * math.cos(math.radians(d)), root[1] + q * math.sin(math.radians(d)))
    out = [at(angles[0] - 1, web)]
    for a, b in zip(angles, angles[1:]): out += [at(a, web), at((a + b) / 2, web - dip)]
    out += [at(angles[-1], web), at(angles[-1] + 1, web)]
    return [(root, at(a, reach * k), web / reach / k) for a, k in zip(angles, FULL if len(angles) == 5 else FULL[:4])], out
FULL = (1, .96, .94, .96, 1)
def ring(root, near, far): return lambda px, py: (lambda r: "Maroon" if r < near else "Orange" if r < far else "Red")(math.hypot(px - root[0], py - root[1]))

back = lambda px: 843 + max(0, px - 300) * .13
RAYS = [((250, 850), (254, 764), .4), ((272, 850), (322, 714), .64), ((306, 850), (404, 710), .68), ((342, 853), (488, 738), .66), ((374, 861), (526, 794), .64)]
SKIN = [(236, 860), (238, 800), (256, 800), (266, 762), (304, 754), (322, 758), (374, 750), (390, 762), (440, 770), (450, 788), (476, 804), (462, 826), (416, 866), (390, 880)]
def dorsal_bands(px, py): h = back(px) - py + (px - 300) * .12; return "Maroon" if h < 26 else "Orange" if h < 58 else "Red"
m.part("DorsalFin", (0, Y(300), Z(842))); m.grid("DorsalFin", tidy2(stand(fan(RAYS, SKIN, dorsal_bands), (225, 705, 535, 880), e)), E3)

m.part("BackFin", (0, Y(405), Z(872))); m.grid("BackFin", tidy2(stand(fan([((400, 876), (486, 842), .5)], [(396, 884), (404, 858), (430, 852), (462, 862), (448, 876), (425, 884)], lambda a, b: "Maroon" if a < 425 else "Orange"), (390, 830, 490, 885), e)), E3)

ROOT = (456, 891); spines, web = spread(ROOT, (-46, -23, 0, 23, 46), 182, 132, 12)
m.part("Tail", (0, Y(480), Z(891))); m.grid("Tail", tidy2(stand(fan(spines, [(470, 872)] + web + [(470, 910)], ring(ROOT, 52, 96), .26), (474, 745, 645, 1035), e)), E3)

ROOT2 = (392, 908)
m.part("AnalFin", (0, Y(405), Z(908))); m.grid("AnalFin", tidy2(stand(fan([(ROOT2, (480, 944), .66), (ROOT2, (464, 988), .7)], [(388, 912), (430, 900), (450, 915), (452, 932), (456, 950), (450, 966), (430, 970)], ring(ROOT2, 42, 200), .25), (386, 895, 485, 995), e)), E3)

# side fins: the same fan, turned out and back
def paddle(rays_, skin, bands, e, reach, start=0.):
    f = fan(rays_, skin, bands, start); cells = {}
    for i in range(-3, math.ceil(reach / e)):
        for j in range(-math.ceil(reach / e), math.ceil(reach / e)):
            name = f((i + .5) * e * S, -(j + .5) * e * S)
            if name:
                for k in range(-1, 1): cells[i, j, k] = name
    return {b: v for b, v in cells.items() if any((b[0] + p, b[1] + q, b[2]) in cells for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
spines, web = spread((-6, 0), (-30, -5, 20, 45), 200, 148, 12)
side = paddle(spines, [(-8, -20)] + web + [(-8, 24)], ring((-6, 0), 52, 104), e, 11, .22)
both_sides(m, "Fin", (1.9, Y(236), Z(908)), side, (e, e, .3), frame((1.75, Y(232), Z(908)), (.74, -.66, .06), (-.05, -.1, 1)))

# two short spines under the chest, joined by skin
pel = paddle([((0, -7), (64, -16), .5), ((0, 7), (60, 20), .5)], [(-10, -14), (30, -18), (30, 20), (-10, 14)], lambda a, b: "Maroon" if a < 14 else "Orange", e, 4)
both_sides(m, "Pelvic", (.9, Y(212), Z(938)), pel, (e, e, .3), frame((.9, Y(212), Z(936)), (.3, -.25, -.95), (0, 1, -.2)))
