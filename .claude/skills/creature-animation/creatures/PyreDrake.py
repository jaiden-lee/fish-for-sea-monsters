"""Pyre Drake, a red sea dragon with a flame sail, dark horns and two clawed arms. Sheet 06-Volcanic-Trench-1500m/52-54.png, row 3."""


def KIND(r):
    """A Serpent with arms. Every ray of the long sail hangs on the piece of spine below it, so the sail bends with the body while a ripple
    runs from front to back. The arms paddle lightly in turn: the shoulder leads and the claws follow."""
    X, Y, Z, limb, hinge = r["X"], r["Y"], r["Z"], r["limb"], r["hinge"]; fins = []
    sail = r["ripple"]("DorsalFin", "Spine1", Z, (3, 7, 10, 13, 15, 16), lag=.75, delay=1.2)
    for bone, parent in zip(sail["bones"], ("Spine1", "Spine2", "Spine3", "Spine5", "Spine6", "Spine7")): bone["parent"] = parent
    for side, m, late in (("Right", 1, 0), ("Left", -1, math.pi)):
        fins += [limb(side + "Arm", "Spine1", -Z, [(X, 9, 3, late), (Y, -5 * m, -2 * m, late + 1.2)], bones=2, lag=.5),
                 limb(side + "Hand", side + "Arm2", Y, [(X, 7, 5, late + 1.3), (Z, 4 * m, 2 * m, late + .8)], bones=2, lag=.6),
                 hinge(side + "Frill", "Face", -Y, [(Z, 9 * m, 1.2 + .3 * (m < 0)), (X, 4, 2)])]
    return dict(spine=["Head", "Body"] + [f"Spine{i}" for i in range(1, 8)] + ["Tail", "TailTip"], wave=1.3, turn=(5, 22, 40), lobes=(.5, .75), seconds=2.2, bob=.14, roll=3,
        fins=[dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Head", moves=[(X, 3, .6), (Z, 2, 2)])]),
              hinge("Jaw", "Face", Y, [(X, 8, 1, r["feather"])]), sail, *fins])


m = StudModel("PyreDrake", [("Red", "C6262E", True), ("RedDeep", "9C1B27", True), ("RedLight", "E23B3A", True), ("Dark", "463C49", True), ("DarkLight", "62566A", True), ("Wine", "64202F", True), ("Tan", "EDC48C", True), ("TanDeep", "CB9C62", True),
    ("Orange", "FF7418", True), ("Amber", "FFA01C", True), ("Yellow", "FFD01E", True), ("Mouth", "4A0E18", False), ("Lid", "4E1220", False), ("Eye", "FFE01E", False), ("EyeDeep", "FFA01C", False), ("Tooth", "FFF1D6", False)], OUT)
c = .5; s = (c, c, c); S = 23.4
Y = lambda px: (330 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (1000 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
px_ = lambda y: 330 - y * S
py_ = lambda z: 1000 - z * S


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


def near(p, lines):
    p = Vector(p); best = 99
    for l in lines:
        for a, b in zip(l, l[1:]): a, b = Vector(a), Vector(b); d = b - a; best = min(best, (p - a - d * min(1, max(0, (p - a).dot(d) / d.length_squared))).length)
    return best


# ---- body: it rises and dips along its length
ROWS = [(180, 842, 902, 1.35), (210, 854, 920, 1.6), (240, 864, 938, 1.8), (280, 857, 940, 1.85), (320, 848, 924, 1.75), (355, 846, 919, 1.65), (395, 857, 940, 1.55), (430, 874, 955, 1.4), (470, 890, 958, 1.25), (510, 898, 946, 1.0), (550, 897, 928, .8), (595, 893, 913, .6)]
BACK, LOW = [(r[0], r[1]) for r in ROWS], [(r[0], r[2]) for r in ROWS]
CRACKS = [P((284, 897), (304, 886), (318, 878), (342, 884), (364, 874), (384, 878), (402, 892), (414, 898), (428, 916), (446, 904), (462, 905), (482, 920), (500, 911), (545, 908)), P((318, 878), (330, 862)), P((206, 866), (226, 884), (234, 900))]
def skin(x, y, z):
    a, b = px_(y), py_(z); low = on(LOW, a); top = on(BACK, a)
    if b > low - on([(180, 34), (400, 26), (550, 10)], a): return "TanDeep" if math.floor(y / c) % 4 == 0 else "Tan"
    if a > 244 and b < top + 21 and abs(x) < 1.1: return "Wine"
    if near((y, z), CRACKS) < .26 and abs(x) > .6: return "Amber"
    return "RedDeep" if b > (top + low) / 2 + 2 else "Red"
m.part("Torso", (0, 0, Z(890))); m.grid("Torso", hull([(Y(a), Z(b), Z(t), w) for a, t, b, w in ROWS], c, skin, power=2.6), s)

# ---- flame sail: yellow at the back, orange at the edge, with five dark rays
RAYS = [P((286, 856), (308, 802), (332, 760), (358, 734)), P((358, 848), (384, 805), (408, 775), (438, 756)), P((416, 866), (440, 828), (480, 794)), P((466, 890), (488, 852), (518, 832)), P((526, 900), (540, 874), (560, 860))]
def flame(y, z):
    if near((y, z), RAYS) < .3: return "Wine"
    h = z - Z(on(BACK, px_(y))); t = h / on([(230, 1.5), (345, 4.6), (440, 3.6), (560, 1.6)], px_(y)); return "Yellow" if t < .36 else "Amber" if t < .66 else "Orange"
m.part("DorsalFin", (0, Y(400), Z(905)))
m.grid("DorsalFin", upright(P((226, 868), (246, 846), (270, 802), (300, 778), (328, 750), (346, 738), (366, 732), (366, 758), (406, 762), (428, 752), (446, 752), (428, 774), (434, 792), (466, 796), (486, 788), (486, 800), (470, 812), (476, 830), (504, 830), (524, 826), (520, 842), (508, 852), (514, 868), (540, 864), (566, 854), (562, 870), (556, 884), (578, 890), (578, 905), (470, 905), (420, 890), (350, 870), (250, 880)), c, flame), s)

# ---- head
h = .46; hs = (h, h, h)
wide = lambda y: on([(44, .6), (60, .85), (90, 1.15), (118, 1.55), (150, 1.75), (225, 1.5)], px_(y))
def face(x, y, z):
    a, b = px_(y), py_(z)
    if 92 < a < 132 and 874 < b < 905 and (a > 100 or abs(x) < wide(y) - .4): return "Mouth"
    if a > 150 and b > 892 + (a - 150) * .1: return "TanDeep" if math.floor(y / h) % 5 == 0 else "Tan"
    if b < 846 + (a - 90) * .05 and abs(x) < 1.0: return "RedLight"
    return "RedDeep" if b > 868 and a < 92 or b > 885 else "Red"
head = carve(P((44, 874), (48, 855), (62, 847), (86, 846), (104, 835), (126, 827), (160, 832), (220, 850), (220, 922), (165, 908), (130, 906), (96, 906), (96, 879), (60, 881)), wide, h, face)
m.part("Head", (0, Y(192), Z(875)))
eyes(m, "Head", head, h, at=(1.3, Y(108), Z(856)), out=(.8, .56, .2), size=1.35, skin="Lid", colors={"K": "Lid", "Y": "Eye", "O": "EyeDeep", "I": "Lid"},
     pattern=["K K K . . . . . .", "K Y Y K K K . . .", "K Y Y Y Y K K K .", "K O Y Y I Y Y Y K", ". K O O I O Y K .", ". . K K K K K . ."])
m.grid("Head", head, hs)
b = .36
def plate(part, at, along, up, poly, color, thick=2):
    f = frame(at, along, up); cells = flat(poly, b, color, thick)
    for q in (f, MIRROR @ f): m.grid(part, cells, (b, b, b), q)
plate("Head", (.95, Y(80), Z(850)), (.3, -1, .16), (0, .2, 1), [(0, -.35), (0, .3), (1.4, .4), (3.4, .75), (4.6, .9), (3.4, 0), (1.4, -.35)], "RedLight", 3)      # brow, sweeping back to a spike
HORN = [(.8, Y(134), Z(840), .74), (1.8, Y(158), Z(820), .78), (3.0, Y(194), Z(812), .72), (3.7, Y(228), Z(804), .62), (3.6, Y(250), Z(780), .5), (3.0, Y(270), Z(756), .38), (2.6, Y(282), Z(742), .24)]
horn = tube(HORN, .46, lambda x, y, z: "DarkLight" if int((330 - px_(y) + 900) / 13) % 3 == 0 else "Dark")
for cells in (horn, mirrored(horn)): m.grid("Head", cells, (.46, .46, .46))
def fang(part, x, a, py, up, n=3, b=.26):
    """A stepped tooth on both sides. up: 1 stands on the jaw, -1 hangs from the snout."""
    cells = {(i, j, k * up - (up < 0)): "Tooth" for k in range(n) for i in range(-1, 1 if k < n - 1 else 0) for j in range(-1, 1)}
    for q in (Matrix.Translation((x, Y(a), Z(py))), MIRROR @ Matrix.Translation((x, Y(a), Z(py)))): m.grid(part, cells, (b, b, b), q)
fang("Head", .5, 54, 878, -1); fang("Head", 1.0, 86, 878, -1, 2)
jwide = lambda y: on([(56, .6), (75, .95), (118, 1.45), (150, 1.65)], px_(y))
def jaw_skin(x, y, z):
    a, b = px_(y), py_(z); return "Mouth" if abs(x) < jwide(y) - .4 and a > 72 and b < on([(72, 922), (118, 905)], a) else "TanDeep" if b > on([(56, 936), (150, 908)], a) else "Tan"
jaw = carve(P((56, 914), (58, 946), (76, 940), (110, 924), (152, 914), (152, 882), (122, 882), (112, 902), (78, 916)), jwide, h, jaw_skin, 5)
m.part("Jaw", (0, Y(135), Z(895))); m.grid("Jaw", {q: v for q, v in jaw.items() if q not in head}, hs)
fang("Jaw", .75, 73, 918, 1)

# ---- cheek frills: a fan of four flames
FAN = [(-.2, -.8), (-.2, .8), (1.3, 1.0), (3.9, 1.9), (3.9, 1.5), (1.9, .35), (3.9, -.1), (3.9, -.5), (1.7, -.7), (3.1, -1.9), (2.9, -2.3), (1.0, -1.3), (1.5, -2.9), (1.1, -2.9), (.1, -1.3)]
root = (1.55, Y(146), Z(872))
both_sides(m, "Frill", root, flat(FAN, .32, lambda u, v: "Orange" if math.hypot(u, v) > 2.6 else "Amber" if math.hypot(u, v) > 1.5 else "Yellow", 2), (.32, .32, .3), frame(root, (.62, -.8, .05), (0, 0, 1)))

# ---- arms: shoulder to elbow, then forearm and claws
g = .46
upper = tube([(1.6, Y(262), Z(892), 1.0), (2.3, Y(270), Z(918), .9), (3.0, Y(282), Z(950), .72)], g, lambda x, y, z: "RedLight" if z > Z(884) else "Red")
fore = tube([(3.0, Y(282), Z(950), .74), (3.3, Y(240), Z(955), .62), (3.5, Y(205), Z(955), .62), (3.55, Y(190), Z(955), .95)], g, lambda x, y, z: "Amber" if near((y, z), [P((282, 958), (264, 948), (246, 948))]) < .26 and x > 3 else "RedDeep" if z < Z(960) else "Red")
CLAW = P((184, 944), (166, 940), (149, 950), (139, 972), (142, 1004), (148, 1004), (151, 982), (163, 962), (184, 960))
q = .3; claw = {(i, j, k): "TanDeep" if (k + .5) * q < Z(986) else "Tan" for j in range(60) for k in range(-4, 16) for i in (-1, 0) if in_polygon(((j + .5) * q, (k + .5) * q), CLAW)}
for side, flip in (("Right", False), ("Left", True)):
    sign = -1 if flip else 1; put = mirrored if flip else (lambda q: q)
    m.part(side + "Arm", (1.7 * sign, Y(262), Z(892))); m.grid(side + "Arm", put(upper), (g, g, g))
    m.part(side + "Hand", (3.0 * sign, Y(280), Z(952))); m.grid(side + "Hand", put(fore), (g, g, g))
    for x, back in ((2.65, .3), (3.55, 0), (4.45, .4)): m.grid(side + "Hand", claw, (q, q, q), Matrix.Translation((x * sign, -back, 0)))

# ---- tail: a long spike between two flaming hooks
UP = P((560, 896), (584, 884), (594, 866), (572, 864), (580, 850), (602, 842), (632, 846), (662, 868), (660, 874), (630, 868), (616, 878), (608, 900)); DOWN = P((564, 906), (586, 920), (592, 936), (570, 938), (580, 950), (602, 958), (632, 954), (660, 932), (658, 926), (630, 932), (616, 922), (608, 900))
def tail_skin(y, z):
    a, b = px_(y), py_(z)
    if near((y, z), [P((574, 856), (602, 845), (632, 849), (662, 869))]) < .32 or near((y, z), [P((574, 944), (602, 955), (632, 951), (660, 931))]) < .32: return "Yellow" if a < 620 else "Orange"
    return "Amber" if abs(b - 902) < 6 and a < 610 else "Wine" if a > 622 else "Red"
tail = {**upright(UP, c, tail_skin), **upright(DOWN, c, tail_skin), **upright(P((548, 890), (610, 890), (634, 895), (650, 902), (630, 910), (548, 922)), c, tail_skin)}
m.part("Tail", (0, Y(556), Z(903))); m.grid("Tail", tail, s)
