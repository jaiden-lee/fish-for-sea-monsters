"""Undertow, a prehistoric armored fish with bone plates and cutting jaws. Sheet 05-The-Abyss-800m/43-45.png, row 2."""
KIND = "Fish"
m = StudModel("Undertow", [("Blue", "1B52BC", True), ("BlueDeep", "1743A0", True), ("BlueLight", "2468DC", True), ("Navy", "113282", True), ("Belly", "6F78B8", True), ("BellyDeep", "5B64A2", True), ("Bone", "F2D9B0", True), ("BoneDeep", "D8B98E", True), ("BoneLight", "FCEACB", True),
    ("Cyan", "2FEAF6", True), ("Tooth", "FFF1D6", False), ("Maw", "1A1030", False), ("Scar", "D4506C", False), ("Glow", "2FEAF6", False), ("Teal", "1189B0", False), ("White", "EAFFFF", False)], OUT)
c = .45; s = (c, c, c); S = 32
Y = lambda px: (340 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (570 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
def on(table, v):                         # read a value between two entries of a table
    return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])
at = lambda b: (340 - (b[1] + .5) * c * S, 570 - (b[2] + .5) * c * S, abs(b[0] + .5) * c * S)      # block to pixels: along, down, out from the middle

# ---- body: (pixel along the side view, top, bottom, half width in pixels)
rows = [(88, 526, 674, 30), (105, 522, 676, 42), (130, 520, 673, 56), (165, 512, 666, 70), (205, 502, 660, 80), (250, 492, 662, 83), (300, 488, 664, 82), (345, 490, 656, 76), (390, 499, 641, 65), (440, 516, 622, 49), (490, 535, 602, 32), (530, 548, 588, 19), (552, 553, 583, 15)]
ROOF = [(88, 552), (130, 552), (165, 564), (200, 590), (216, 606)]; FLOOR = [(88, 636), (130, 637), (175, 625), (216, 606)]; BACK = 176     # the open mouth, and its throat wall
CREST = P((130, 480), (232, 478), (270, 468), (262, 500), (238, 532), (214, 536), (186, 536), (168, 556), (150, 575), (80, 575), (80, 500))
CHEEK = P((214, 552), (258, 548), (256, 592), (238, 600), (212, 578)); HINGE = P((188, 596), (216, 584), (246, 596), (244, 624), (226, 642), (188, 645))
UPPER = P((222, 524), (268, 512), (330, 484), (306, 524), (282, 540), (234, 548)); LOWER = P((246, 566), (288, 556), (366, 510), (340, 560), (306, 588), (262, 604), (246, 592))
PLATES = [(278, 338, 44), (338, 394, 42), (394, 442, 33), (442, 482, 22)]                       # bone along the back: from, to, half width
def bone(px, py, x):
    q = (Y(px), Z(py))
    if px < 220 and py > on(FLOOR, px): return "BoneDeep" if py > 650 else "Bone"
    if any(in_polygon(q, p) for p in (CHEEK, HINGE)) or in_polygon(q, CREST) and (px < 202 or x > 38): return "Bone"
    if x > 40 and any(in_polygon(q, p) for p in (UPPER, LOWER)): return "Bone"
    return None
def inside(x, y, z):
    px, py = 340 - y * S, 570 - z * S; top, low, w = (on([(r[0], r[n]) for r in rows], px) for n in (1, 2, 3)); h = (low - top) / 2
    if bone(px, py, abs(x) * S) and px > 120: w += 15
    return (abs(x) * S / w) ** 2.4 + (abs(py - top - h) / h) ** 2.4 <= 1
SLASH = [((352, 588), (406, 524)), ((408, 582), (450, 540))]
def skin(x, y, z):
    px, py, a = 340 - y * S, 570 - z * S, abs(x) * S
    if px < 216 and on(ROOF, px) < py < on(FLOOR, px): return "Maw" if px > BACK and a < on([(r[0], r[3]) for r in rows], px) - 10 else None
    if 160 < px < 214 and 550 < py < 606 and a < 58: return "Maw"          # the throat, seen through the open mouth
    v = bone(px, py, a)
    if v:                                 # the lower and back edges of each plate are darker, so the plates stay apart
        step = c * S; edge = px > 120 and (not bone(px, py + step, a) or not bone(px + step, py, a)) or px < 220 and py < 575 and py > on(ROOF, px) - 13
        return "BoneDeep" if edge else v
    for lo, hi, w in PLATES:
        if lo <= px < hi - 6 and a < (w + 8) * min(1, (px - lo + 18) / 26, .3 + (hi - px) / 40) and py < 545: return "Bone"
    if any(b < py < d and abs(px - e - (g - e) * (d - py) / (d - b)) < 13 * min(1, .55 + min(py - b, d - py) / 24) for (e, d), (g, b) in SLASH): return "Cyan"
    if py > on([(180, 640), (250, 612), (330, 604), (430, 596), (552, 578)], px): return "BellyDeep" if py > on([(200, 650), (300, 642), (430, 618), (552, 590)], px) else "Belly"
    j, k = math.floor(y / c), math.floor(z / c); u, w = (j + k) // 3, (j - k) // 3                # big diamond scales
    return ("Blue", "BlueLight", "BlueDeep")[(u + 2 * w) % 3] if px < 500 else "BlueDeep"
body = solid(inside, (-3.6, Y(552), Z(680)), (3.6, Y(88), Z(470)), c, skin)
jaw = {b: v for b, v in body.items() if at(b)[0] < 246 and at(b)[1] > (on(FLOOR, at(b)[0]) if at(b)[0] < 216 else 600) and v not in ("Maw",)}
for b in list(jaw):                       # hollow the jaw behind its lip
    px, py, a = at(b)
    if px < BACK + 10 and px > 112 and py < on(FLOOR, px) + 14 and a < on([(r[0], r[3]) for r in rows], px) - 24: del jaw[b]
for b, v in list(jaw.items()):
    if (b[0], b[1], b[2] + 1) not in jaw and at(b)[0] < 190 and at(b)[1] > on(FLOOR, at(b)[0]) + 14 and at(b)[2] < 50 and at(b)[0] > 112 and at(b)[1] < 656: jaw[b] = "Maw"
head = {b: v for b, v in body.items() if b not in jaw and at(b)[0] < 262}; torso = {b: v for b, v in body.items() if b not in head and b not in jaw}
m.part("Head", (0, Y(250), Z(570))); m.part("Jaw", (0, Y(222), Z(606))); m.part("Torso", (0, 0, Z(570)))
EYEBALL = [". . D D D D . .", ". D D D D D D .", "D D T C C T D D", "D D C W W C D D", "D D C W W C D D", "D D T C C T D D", ". D D D D D D .", ". . D D D D . ."]
eyes(m, "Head", head, c, at=(2.4, Y(194), Z(560)), out=(.9, .42, .05), size=1.7, pattern=EYEBALL, colors={"D": "Maw", "C": "Glow", "T": "Teal"}, skin="Navy")

# ---- scars: thin lines that follow the steps of the bone
def scars(part, cells, lines, wide=.09):
    n = 3; e = c / n; high = {}; out = {}
    for i, j, k in cells: high[j, k] = max(high.get((j, k), -99), i)
    for (j, k), v in high.items():
        for u in range(n):
            for w in range(n):
                q = Vector((Y(0) * 0 + (n * j + u + .5) * e, (n * k + w + .5) * e))
                for a, b in lines:
                    a2, b2 = Vector(a), Vector(b); d = b2 - a2; t = min(1, max(0, (q - a2).dot(d) / d.length_squared))
                    if (q - a2 - d * t).length < wide and cells.get((v, j, k)) in ("Bone", "BoneDeep"):
                        out[(v + 1) * 10, n * j + u, n * k + w] = "Scar"; out[-(v + 1) * 10 - 1, n * j + u, n * k + w] = "Scar"
    m.grid(part, out, (c / 10, e, e))
scars("Head", head, [P((150, 536), (204, 508)), P((176, 518), (192, 524)), P((214, 612), (222, 596))])
scars("Torso", torso, [P((266, 532), (276, 520)), P((268, 522), (276, 532)), P((284, 580), (296, 564)), P((284, 566), (294, 574))])

def teeth(part, table, line, up):
    for px, x, wide, long in table:
        for sx in ((-1, 1) if x else (1,)): spike(m, part, (sx * x / S, Y(px), Z(on(line, px) - up * 4)), (0, .15 if px < 110 else 0, up), wide, long, "Tooth", steps=4)
teeth("Head", [(100, 14, .8, 1.3), (122, 41, .8, 1.15), (160, 60, .7, .85)], ROOF, -1)
teeth("Jaw", [(98, 0, .75, 1.0), (108, 30, .8, 1.25), (141, 52, .75, 1.05), (176, 66, .6, .7)], FLOOR, 1)
m.grid("Head", head, s); m.grid("Jaw", jaw, s); m.grid("Torso", torso, s)

# ---- the bone blades along the back, drawn from the front (left) to the back
BLADES = [([".....XX", "...XXXX", "..XXXX.", ".XXXXX.", "XXXXX..", "XXXXX.."], 280, 497), ([".....XX", "....XXX", "...XXX.", "..XXXX.", ".XXXX..", "XXXXX..", "XXXX..."], 338, 503), (["....XX", "..XXXX", ".XXXX.", "XXXX..", "XXX..."], 396, 517), (["...XX", ".XXXX", "XXXX.", "XX..."], 444, 531)]
for rows_, px, py in BLADES:
    front, low = math.floor(Y(px) / c), math.floor(Z(py) / c); cells = {(front - i, low + len(rows_) - 1 - r): r for r, row in enumerate(rows_) for i, ch in enumerate(row) if ch == "X"}
    m.grid("Torso", {(i, j, k): "BoneLight" if r < len(rows_) - 3 else "Bone" for (j, k), r in cells.items() for i in ((-2, -1, 0, 1) if k < low + 2 else (-1, 0)) if (i, j, k) not in torso}, s)

# ---- fins with glowing streaks
def streaks(*lines):
    def color(u, v):
        for (a, b), (d, e), w in lines:
            t = ((u - a) * (d - a) + (v - b) * (e - b)) / ((d - a) ** 2 + (e - b) ** 2)
            if 0 <= t <= 1 and abs((u - a) * (e - b) - (v - b) * (d - a)) / math.hypot(d - a, e - b) < w: return "Cyan"
        return "BlueDeep" if (math.degrees(math.atan2(v, u + .8)) // 14) % 2 else "Blue"
    return color
m.part("Tail", (0, Y(530), Z(568)))
tail_glow = [(P((560, 545), (622, 520)), .34), (P((560, 566), (600, 566)), .34), (P((560, 588), (622, 612)), .34)]
def tail_skin(y, z):
    for (a, b), w in tail_glow:
        t = (y - a[0]) / (b[0] - a[0])
        if .05 < t and abs(z - a[1] - (b[1] - a[1]) * t) < w: return "Cyan"
    return "BlueDeep" if (int((Y(500) - y) / c + abs(z - Z(566)) / c) // 2) % 2 else "Blue"
tail = {b: v for b, v in upright(P((518, 552), (545, 536), (568, 506), (590, 482), (630, 466), (622, 505), (604, 538), (600, 566), (604, 596), (614, 625), (620, 648), (590, 634), (566, 616), (545, 594), (518, 582)), c, tail_skin, half=1).items() if b not in torso}
m.grid("Tail", tail, s)
side = flat([(0, -.55), (0, .6), (1.0, 1.0), (2.2, 1.05), (3.3, .55), (4.3, -.35), (3.2, -.7), (2.0, -.95), (.9, -.85)], c * .85, streaks(((.9, .5), (2.7, .5), .2), ((1.3, -.3), (3.2, -.2), .2)))
both_sides(m, "Fin", (2.2, Y(285), Z(618)), side, (c * .85, c * .85, .24), frame((2.0, Y(282), Z(614)), (.66, -.6, -.5), (.25, -.15, 1)))
back = flat([(0, -.45), (0, .5), (.9, .8), (1.8, .6), (2.7, -.2), (1.8, -.65), (.8, -.7)], c * .8, streaks(((.8, .05), (2.1, 0), .28)))
both_sides(m, "RearPelvic", (1.0, Y(418), Z(616)), back, (c * .8, c * .8, .24), frame((.9, Y(416), Z(612)), (.6, -.6, -.55), (.25, -.1, 1)))
