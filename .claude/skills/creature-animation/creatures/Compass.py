"""Compass, a nautilus with a compass star on its striped shell. Sheet 03-Sunken-City-150m/19-21.png, row 2."""
def KIND(r):
    """A stiff shell that rocks at the neck, a head that nods against it, and five pairs of tentacles that wave from base to tip."""
    X, Y, Z = r["X"], r["Y"], r["Z"]; arms = []
    for i in range(5):
        for side, k, late in (("Right", 1, 0), ("Left", -1, .5)):
            arms.append(r["limb"](f"{side}Tentacle{i + 1}", "Head", Y, [(X, 6, 6, 0), (Z, 4 * k, (3 if i == 0 else 5) * k, 1.4)], bones=3, lag=.95, delay=.6 + i * .75 + late))
    return dict(spine=["Head", "Body"], axis=X, wave=.35, turn=(3, 3, 2), lobes=None, seconds=2.4, bob=.18, roll=2.5, fins=[r["hinge"]("Shell", "Body", -Y, [(X, 3.5, .9)]), *arms])


m = StudModel("Compass", [("Orange", "FF7A14", True), ("OrangeDeep", "E85A05", True), ("Cream", "FFE6BC", True), ("CreamDeep", "F0CC96", True), ("Shade", "D9AE78", True), ("Red", "A92A0C", True), ("RedDeep", "861C05", True),
    ("Sun", "FFC830", True), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .3; s = (c, c, c); S = 40
Y = lambda px: (327 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (546 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]

# ---- shell. Its stripes are traced from the side view and wrap over the top.
STRIPES = [P(*q) for q in (
    [(322, 440), (366, 420), (396, 450), (406, 468), (378, 482), (350, 458)], [(382, 395), (420, 395), (428, 440), (410, 456)], [(456, 395), (494, 395), (482, 462), (462, 454)],
    [(512, 440), (570, 480), (570, 498), (520, 504), (486, 480)], [(482, 518), (530, 530), (570, 560), (545, 625), (522, 604), (496, 560)],
    [(452, 580), (482, 604), (494, 665), (480, 700), (438, 700), (449, 640), (436, 600)], [(384, 600), (409, 608), (406, 640), (392, 700), (340, 670), (366, 634)], [(325, 585), (355, 574), (374, 576), (376, 588), (340, 622), (320, 615)])]
def star(a, b, long, fat):
    """A four-pointed star around 0, 0."""
    a, b = abs(a), abs(b); return max(a, b) <= long and min(a, b) <= fat * (1 - max(a, b) / long)
COIL = (Y(398), Z(574))
def coil(y, z):
    """The small spiral in the middle of the shell: a dark line that winds in."""
    a, b = COIL[0] - y, z - COIL[1]; r = math.hypot(a, b) / c; turn = (math.atan2(b, a) - math.radians(80)) / math.tau % 1
    return r, any(abs(r - (.3 + 2.7 * (n + turn))) < .62 for n in range(3))
def shell_color(x, y, z):
    a, b = Y(440) - y, z - Z(495)
    if z > Z(445):                                                   # the star on top, seen from above
        if star(x, a, 1.35, .8): return "Sun" if math.hypot(x, a) < .45 else "Red"
        if star(x, a, 1.7, 1.25): return "Cream"
    r, line = coil(y, z)
    if r < 5 and not (abs(x) > 1 and star(a, b, 2.0, .62)): return "OrangeDeep" if line else "Cream" if b > -2 else "CreamDeep"
    if abs(x) > 1 and z < Z(440):
        if math.hypot(a, b) < .47: return "Sun"
        if star(a, b, 2.0, .62): return "Red" if b > 0 else "RedDeep"
        if star(a, b, 2.3, .95): return "Cream"
    if any(in_polygon((y, z), q) for q in STRIPES): return "Orange" if z > Z(520) else "OrangeDeep"
    return "Cream" if z > Z(560) else "CreamDeep"
MID = (0, Y(441), Z(545)); R = (2.5, 2.68, 3.2)
def in_shell(x, y, z):
    q = lambda grow: sum((abs((p - o) / (r + grow))) ** 2.4 for p, o, r in zip((x, y, z), MID, R)) <= 1
    return q(0) or coil(y, z)[0] < 5 and q(.3)                     # the spiral stands one step proud
shell = solid(in_shell, (-3, Y(560), Z(690)), (3, Y(325), Z(405)), c, shell_color)
mantle = hull([(Y(a), Z(b), Z(t), w) for a, t, b, w in [(306, 560, 625, 1.2), (320, 520, 640, 1.5), (345, 500, 655, 1.75), (375, 500, 655, 1.7)]], c, "RedDeep", power=2.4)
m.part("Head", (0, Y(352), Z(545))); m.part("Shell", (0, Y(350), Z(545))); m.grid("Shell", {**{b: v for b, v in mantle.items() if b not in shell}, **shell}, s)

# ---- head: a cream face under a spotted hood
BROW = [(200, 534), (240, 532), (270, 526), (300, 519), (322, 522), (338, 545), (380, 556)]
def brow(px):
    for a, b in zip(BROW, BROW[1:]):
        if a[0] <= px <= b[0]: return a[1] + (b[1] - a[1]) * (px - a[0]) / (b[0] - a[0])
    return 540
rows = [(228, 520, 540, .5), (242, 510, 566, .95), (262, 498, 590, 1.3), (290, 482, 604, 1.6), (320, 474, 610, 1.72), (350, 480, 604, 1.72), (366, 496, 590, 1.55)]
SPOTS = [(0, 300, 478, .5), (1.0, 268, 494, .36), (1.75, 312, 500, .36), (1.95, 344, 516, .36)]       # studs from the middle, side pixels, radius
def hood_color(x, y, z):
    if any((abs(x) - u) ** 2 + (y - Y(a)) ** 2 + (z - Z(b)) ** 2 < r ** 2 for u, a, b, r in SPOTS): return "Cream"
    return "OrangeDeep" if z < Z(brow(327 - y * S)) + .3 or y < Y(358) else "Orange"
grown = [(a - 4 if a < 300 else a, t - 5, b, w + .25) for a, t, b, w in rows]
hood = {b: v for b, v in hull([(Y(a), Z(b), Z(t), w) for a, t, b, w in grown], c, hood_color, power=2.3).items() if (b[2] + .5) * c > Z(brow(327 - (b[1] + .5) * c * S))}
face = hull([(Y(a), Z(b), Z(t), w) for a, t, b, w in rows], c, lambda x, y, z: "CreamDeep" if z > Z(575) else "Shade", power=2.3)
head = {**face, **hood}
eyes(m, "Head", head, c, at=(1.5, Y(286), Z(545)), out=(.66, .75, .04), size=1.45)
m.grid("Head", head, s)

# ---- tentacles: (side pixel, side pixel, pixels from the middle)
ARMS = [[(275, 564, 15), (230, 560, 22), (190, 546, 31), (160, 540, 37), (135, 546, 40), (120, 562, 40)],
        [(280, 584, 34), (225, 588, 58), (185, 596, 84), (155, 612, 104), (128, 614, 116), (113, 596, 118)],
        [(280, 580, 14), (240, 600, 22), (208, 626, 28), (185, 652, 32), (158, 660, 34), (138, 648, 32)],
        [(292, 580, 34), (264, 604, 50), (250, 638, 66), (240, 664, 74), (212, 674, 76)],
        [(308, 580, 32), (300, 618, 44), (303, 645, 50), (290, 668, 54), (262, 676, 52)]]
def arm(path):
    """Two blocks thick all along, so it steps cleanly. The lower layer is darker."""
    cells = {}; points = [Vector((x / S, Y(a), Z(b))) for a, b, x in path]
    for p, q in zip(points, points[1:]):
        for t in range(25):
            at = [round(v / c) for v in p.lerp(q, t / 24)]
            for i in (-1, 0):
                for j in (-1, 0):
                    for k in (-1, 0): cells[at[0] + i, at[1] + j, at[2] + k] = "Cream"
    return {b: "Cream" if (b[0], b[1], b[2] - 1) in cells else "CreamDeep" for b in cells}
for i, path in enumerate(ARMS):
    cells = arm(path)
    a, b, x = path[0]; at = (x / S, Y(a), Z(b))
    m.part(f"RightTentacle{i + 1}", at); m.grid(f"RightTentacle{i + 1}", cells, s)
    m.part(f"LeftTentacle{i + 1}", (-at[0], at[1], at[2])); m.grid(f"LeftTentacle{i + 1}", mirrored(cells), s)
