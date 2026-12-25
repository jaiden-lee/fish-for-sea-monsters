"""Shroud, a blue ghostly cuttlefish with a flowing skirt and curled arms. Sheet 04-Midnight-Zone-400m/31-33.png, row 3."""
# The body glides. A wave runs through the skirt from front to back, and the arms sway one after the other.
KIND = lambda r: dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=2.4, bob=.1, roll=1.5,
    fins=[r["ripple"]("RightSkirt", "Body", Vector((.7, 0, -.7)), (14, 18, 21, 22, 22), lag=1.25, delay=0), r["ripple"]("LeftSkirt", "Body", Vector((-.7, 0, -.7)), (14, 18, 21, 22, 22), lag=1.25, delay=0),
          *(f for i in range(3) for f in r["pair"](r["limb"], f"Arm{i + 1}", "Head", (0, 1, 0), [(X_AXIS, 4, 3.5, 0), (Z_UP, 4, 2.5, 1.3)], bones=4, lag=.8, delay=i * 1.1))])
X_AXIS = Vector((1, 0, 0))
m = StudModel("Shroud", [("Blue", "3B55CC", True), ("BlueDeep", "2B41A6", True), ("BlueLight", "5480E8", True), ("Navy", "1C2C7C", True), ("Teal0", "1C7FB4", True), ("Teal1", "1FA3CC", True), ("Teal2", "25C9DE", True), ("Edge", "2DF5EC", True),
    ("Pale", "7DFBFB", True), ("Lilac", "9A74EE", True), ("LilacDeep", "6C50CC", True), ("LilacLight", "BC92F6", True), ("Spot", "EFDCFF", True), ("Ink", "0C1B38", False), ("White", "F4FFFF", False), ("Cyan", "3BE8F5", False)], OUT)
c = .4; s = (c, c, c); S = 34.4
Y = lambda px: (380 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (850 - py) / S
def on(table, px):                        # read a value between two pixels of a table
    return next((b + (d - b) * (px - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= px <= e), table[0][1] if px < table[0][0] else table[-1][1])

# body: (pixel along the side view, top, bottom, half width in pixels)
mantle = [(300, 777, 866, 74), (340, 765, 868, 84), (385, 757, 868, 88), (430, 762, 866, 82), (475, 779, 862, 68), (520, 805, 858, 46), (555, 828, 856, 26), (590, 842, 855, 9)]
face = [(206, 812, 862, 44), (222, 798, 874, 58), (250, 783, 882, 68), (300, 777, 880, 72)]
WAVE = [(316, .46), (344, .48), (372, .62), (398, .76), (430, .76), (456, .64), (482, .48), (524, .4)]    # the wavy line: how far out it runs, as a share of the half width
def skin(x, y, z):
    px, py = 380 - y * S, 850 - z * S
    if px < 296: return "BlueLight" if py < 812 else "Blue" if py < 846 else "BlueDeep"
    if px < 310: return "Navy"
    return "Blue" if py < 838 and abs(x) > c else "BlueDeep"
torso = hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in mantle], c, skin, power=2.1)
DOTS = {(math.floor(Y(px) / c) - q, r) for px in (345, 392, 439, 486) for q in (0, 1) for r in (1, 2)}
for (i, j, k) in list(torso):
    px = 380 - (j + .5) * c * S; x = abs(i + .5) * c * S
    if (j, k) in DOTS and (i + (1 if i >= 0 else -1), j, k) not in torso: torso[i, j, k] = "Spot"
    elif 314 < px < 524 and k > 2 and abs(x - on(WAVE, px) * on([(r[0], r[3]) for r in mantle], px)) < 12: torso[i, j, k] = "Pale" if 366 < px < 484 else "LilacLight"
head = {b: v for b, v in hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in face], c, skin, power=2.7).items() if b not in torso}
m.part("Head", (0, Y(300), Z(840))); m.part("Torso", (0, 0, Z(830)))
EYEBALL = [". . T T T T . .", ". T I I I I T .", "T I I C C I I T", "T I I G G I I T", "T I C G G C I T", "T I C G G C I T", "T I I G G I I T", "T I I C C I I T", ". T I I I I T .", ". . T T T T . ."]
eyes(m, "Head", head, c, at=(2.0, Y(262), Z(836)), out=(.86, .5, 0), size=2.2, pattern=EYEBALL, colors={"T": "Teal1", "C": "Cyan"}, skin="Teal0")
m.grid("Head", head, s); m.grid("Torso", torso, s)

# the skirt: a wavy sheet that hangs out and down from both sides of the mantle
skirt = {}
for j in range(math.floor(Y(594) / c), math.floor(Y(296) / c)):
    y = (j + .5) * c; px = 380 - y * S; swing = math.sin((px - 330) / 92 * math.tau); swing = math.copysign(abs(swing) ** .5, swing)
    long = on([(296, 1.6), (330, 2.6), (440, 3.6), (520, 2.9), (570, 1.9), (597, 1.0)], px) + .3 * swing; tilt = math.radians(48 + 10 * swing)
    x0, z0 = max(.1, on([(r[0], r[3]) for r in mantle], px) / S - .45), Z(on([(300, 846), (520, 842), (590, 848)], px)); n = int(long / .1)
    for q in range(n + 1):
        d = q * .1; i, k = math.floor((x0 + d * math.cos(tilt)) / c), math.floor((z0 - d * math.sin(tilt)) / c); left = long - d
        for b in ((i, j, k), (i, j, k - 1)):
            if b not in torso: skirt[b] = "Pale" if left < .35 else "Edge" if left < .9 else "Teal2" if left < 1.5 else "Teal1" if d > .9 and (px // 26) % 2 else "Teal0" if d < 1.4 else "Teal1"
m.part("RightSkirt", (1.9, Y(430), Z(846))); m.grid("RightSkirt", skirt, s)
m.part("LeftSkirt", (-1.9, Y(430), Z(846))); m.grid("LeftSkirt", mirrored(skirt), s)

# arms: drawn flat in the side view, then turned outward. (path in pixels with a radius in blocks, spots, where it starts, turn)
ARMS = [([(232, 862, 1.9), (200, 884, 1.75), (162, 892, 1.6), (124, 880, 1.4), (100, 850, 1.2), (112, 816, 1.05), (148, 806, .9), (174, 828, .9), (164, 854, .9), (144, 848, .9)], [(166, 886), (124, 876)], 1.55, 42),
        ([(240, 870, 2.0), (212, 902, 1.8), (172, 918, 1.6), (128, 914, 1.4), (92, 908, 1.2), (68, 930, 1.05), (74, 966, .9), (106, 976, .9), (124, 954, .9), (106, 940, .9)], [(166, 914), (122, 908)], .75, 10),
        ([(262, 872, 2.0), (270, 908, 1.8), (262, 946, 1.65), (236, 978, 1.4), (200, 984, 1.2), (174, 960, 1.05), (184, 926, .9), (214, 924, .9), (224, 946, .9)], [(272, 922), (250, 962)], 1.2, 34)]
b = .33
for n, (path, dots, out, yaw) in enumerate(ARMS):
    px0, py0, _ = path[0]; base = (out, Y(px0), Z(py0)); U = lambda px: (px0 - px) / S / math.cos(math.radians(yaw)); V = lambda py: (py0 - py) / S
    pts = [(0, U(px), V(py), r * b) for px, py, r in path]
    def paint(x, y, z):
        if x > 0 and any((y - U(p)) ** 2 + (z - V(q)) ** 2 < .36 ** 2 for p, q in dots): return "Spot"
        near = min(range(len(pts)), key=lambda q: (pts[q][1] - y) ** 2 + (pts[q][2] - z) ** 2)
        return "LilacDeep" if near < 2 else "Lilac" if near < 6 else "LilacLight"
    cells = tube(pts, b, paint)
    both_sides(m, f"Arm{n + 1}", base, cells, (b, b, b), Matrix.Translation(base) @ Matrix.Rotation(math.radians(-yaw), 4, "Z"))
