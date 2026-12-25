"""Matchstick, a silver oarfish with a flame crest and long fiery streamers. Sheet 06-Volcanic-Trench-1500m/46-48.png, row 1."""


def KIND(r):
    """Serpent, plus streamers from the crest and the chin that trail late in long, flowing waves."""
    X, Y, Z, limb = r["X"], r["Y"], r["Z"], r["limb"]; back = (0, -1, 0); fins = []
    # moves: a side sway and a rise and fall. Each bone moves later than the one before, so the wave runs to the tip
    fins.append(limb("TopStreamer", "Spine2", back, [(Z, 5, 1.5, 0), (X, 4, 1.5, .9)], bones=5, lag=.85, delay=3.0))
    fins.append(limb("MidStreamer", "Spine2", back, [(Z, 5, 1.5, 0), (X, 4, 1.5, .9)], bones=5, lag=.85, delay=3.4))
    for side, k, late in (("Right", 1, 0), ("Left", -1, .5)):
        fins.append(limb(side + "Streamer", "Spine2", back, [(Z, 5, 1.5, 0), (X, 4, 1.5, 1.2)], bones=5, lag=.85, delay=3.7 + late))
        for n in range(3): fins.append(limb(f"{side}Whisker{n + 1}", "Head", back, [(Z, 6, 2, 0), (X, 6, 2, 1.1)], bones=4, lag=.85, delay=.8 + .6 * n + late))
    return {**r["KINDS"]["Serpent"], "turn": (6, 17, 36), "seconds": 2.0, "bob": .15, "fins": fins}


m = StudModel("Matchstick", [("Silver", "D3D1E2", True), ("SilverDeep", "B4B1CB", True), ("SilverLight", "ECEAF5", True), ("Cream", "FDE0B4", True), ("CreamDeep", "DDB68C", True),
    ("Red", "EA1719", True), ("RedDeep", "B80E18", True), ("Orange", "FE6A10", True), ("OrangeLight", "FF9216", True), ("Yellow", "FFBE22", True),
    ("Ink", "1C1018", False), ("Amber", "FFA800", False), ("Light", "FFE14A", False), ("Mouth", "5A1018", False)], OUT)
c = .49; s = (c, c, c); e = .42; S, T = 28.5, 23.5     # e: finer blocks for the flames. The body is a little shorter and taller than the art, so it's less thin
Y = lambda px: (350 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (300 - py) / T
PX = lambda y: 350 - y * S
PY = lambda z: 300 - z * T
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
def on(table, v): return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])


def sweep(path, e, color):
    """Square steps along a path of (x, y, z, blocks thick). color: a function of how far along it is, 0 to 1."""
    cells = {}; pts = [(Vector(p[:3]), p[3]) for p in path]; total = sum((b[0] - a[0]).length for a, b in zip(pts, pts[1:])); done = 0
    for (a, na), (b, nb) in zip(pts, pts[1:]):
        long = (b - a).length; steps = max(2, int(long / e * 4))
        for t in range(steps + 1):
            t /= steps; n = max(1, round(na + (nb - na) * t)); lo = [round(v / e - n / 2) for v in a.lerp(b, t)]
            for i in range(n):
                for j in range(n):
                    for k in range(n): cells[lo[0] + i, lo[1] + j, lo[2] + k] = color((done + long * t) / total)
        done += long
    return cells
def heat(t): return "Red" if t < .4 else "Orange" if t < .64 else "OrangeLight" if t < .84 else "Yellow"      # red at the root, yellow at the tip

# ---- body and head: (pixel along the side view, top, bottom, half width in pixels of the side view)
rows = [(40, 307, 319, 9), (54, 296, 330, 22), (74, 281, 340, 34), (100, 266, 345, 43), (128, 258, 343, 45), (150, 256, 337, 41), (180, 257, 333, 39), (240, 262, 332, 41), (330, 266, 334, 41), (400, 281, 341, 38), (445, 290, 346, 34), (500, 297, 338, 26), (560, 301, 329, 18), (612, 303, 326, 13)]
ROW = [(r[0], r[1]) for r in rows]; LOW = [(r[0], r[2]) for r in rows]
def skin(x, y, z):
    px, py, a = PX(y), PY(z), abs(x) * S; top, low = on(ROW, px), on(LOW, px); t = (py - top) / (low - top)
    if px < 150:
        if px < 96 and 313 < py < 326: return "Mouth" if a < on([(40, 0), (54, 6), (100, 28)], px) else None      # the open beak
        if py > 322: return "Cream" if py < 336 else "CreamDeep"
        if t < .36 and px > 60 and a < 8 + (px - 60) * .22: return "Red" if a > 9 else "RedDeep"                   # the red cap
        return "Silver" if t < .62 else "SilverDeep" if px > 128 else "SilverLight"
    if t > .72: return "Cream" if t < .86 else "CreamDeep"
    if a < 8: return "RedDeep"
    return "Silver" if t < .5 else "SilverDeep"
body = hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in rows], c, skin, power=2.4)
HEAD, TAIL = 138, 575
head = {b: v for b, v in body.items() if PX((b[1] + .5) * c) < HEAD}; tail = {b: v for b, v in body.items() if PX((b[1] + .5) * c) > TAIL}; torso = {b: v for b, v in body.items() if b not in head and b not in tail}
m.part("Head", (0, Y(HEAD), Z(300))); m.part("Torso", (0, 0, Z(300))); m.part("Tail", (0, Y(TAIL), Z(314)))
ANGRY = ["K K . . . . . . . . . .", "K K K K . . . . . . . .", "K A A K K K . . . . . .", "K A A A A K K K . . . .", "K A L L A K K A K K . .", "K A L L A K K A A K K .", ". K A A A K K A A A K K", ". . K K A A A A A K K K", ". . . . K K K K K K K ."]
eyes(m, "Head", head, c, at=(1.45, Y(88), Z(296)), out=(.84, .52, .12), size=1.45, pattern=ANGRY, colors={"K": "Ink", "A": "Amber", "L": "Light"}, skin="Ink")
m.grid("Head", head, s); m.grid("Torso", torso, s); m.grid("Tail", tail, s)

# red arrows along each side, pointing back
def marks(part, cells, lines, width, color):
    top = {}; h = c / 2; out = {}
    for i, j, k in cells: top[j, k] = max(top.get((j, k), -99), i)
    for (j, k), i in top.items():
        for a in (2 * j, 2 * j + 1):
            for b in (2 * k, 2 * k + 1):
                p = Vector(((a + .5) * h, (b + .5) * h))
                for l in lines:
                    for p0, p1 in zip(l, l[1:]):
                        p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
                        if (p - p0 - d * min(1, max(0, (p - p0).dot(d) / d.length_squared))).length < width / 2: out[(i + 1) * 3, a, b] = color
    m.grid(part, {**out, **mirrored(out)}, (c / 3, h, h))
def arrow(px): mid = on(ROW, px) * .6 + on(LOW, px) * .4; h = (on(LOW, px) - on(ROW, px)) * .23; return P((px - 24, mid - h), (px, mid), (px - 24, mid + h))
marks("Torso", torso, [arrow(px) for px in (212, 268, 324, 380, 436, 492)], .5, "Red")

# ---- the crest: flames that lean back, dark at the root
def flames(leaves, web=()):
    """Each leaf is (front foot, back foot, tip, bulge) in sheet pixels, drawn back to front. web: a darker skin that joins them."""
    cells = upright(P(*web), e, "RedDeep") if web else {}
    for foot, heel, tip, bulge in leaves:
        a, b, q = Vector(foot), Vector(heel), Vector(tip); n = 8
        curve = lambda p, k: [(p.lerp(q, t / n) + Vector((-1, -1)) * k * math.sin(math.pi * t / n)) for t in range(n + 1)]
        blade = lambda heel, k: P(*[tuple(p) for p in curve(a, bulge) + curve(heel, bulge * k)[::-1]]); long = (q - (a + b) / 2).length; lit = blade(b.lerp(a, .38), .8)
        for cell in upright(blade(b, .55), e, "Red"):
            y, z = (cell[1] + .5) * e, (cell[2] + .5) * e; t = 1 - (Vector((PX(y), PY(z))) - q).length / long
            cells[cell] = "RedDeep" if t < .12 or t < .85 and not in_polygon((y, z), lit) else "Orange" if t > .8 and tip[0] > 330 else "Red"
    return cells
E3 = (e, e, e)
m.grid("Head", flames([((112, 268), (138, 268), (148, 218), 5), ((80, 286), (110, 274), (116, 240), 4)]), E3)
brow = sweep([(1.1, Y(78), Z(270), 1.4), (1.4, Y(100), Z(262), 2), (1.7, Y(128), Z(256), 2), (1.95, Y(152), Z(248), 2), (2.15, Y(176), Z(238), 1)], e, lambda t: "Red")
for q in (brow, mirrored(brow)): m.grid("Head", q, E3)
low = [((478, 303), (516, 307), (556, 277), 3), ((424, 295), (466, 302), (504, 262), 5), ((364, 284), (412, 294), (450, 246), 6), ((302, 273), (354, 282), (396, 230), 7)]
m.grid("Torso", flames(low, [(290, 258), (340, 266), (400, 278), (460, 289), (520, 298), (560, 302), (560, 308), (290, 284)]), E3)
high = [((236, 268), (264, 272), (312, 188), 11), ((194, 264), (218, 270), (288, 158), 14), ((160, 262), (188, 268), (226, 160), 10), ((130, 262), (156, 266), (182, 186), 7)]
m.grid("Torso", flames(high, [(130, 268), (160, 238), (200, 214), (226, 206), (236, 226), (262, 222), (272, 240), (300, 250), (300, 276)]), E3)

# ---- streamers. Each starts inside the crest
WHISKER = .36
def streamer(name, points, e=e):
    path = [(x / S, Y(px), Z(py), n) for px, py, x, n in points]; cells = sweep(path, e, heat); E3 = (e, e, e); at = path[0][:3]
    if points[-1][2] == 0: m.part(name, at); m.grid(name, cells, E3); return
    m.part("Right" + name, at); m.grid("Right" + name, cells, E3); m.part("Left" + name, (-at[0], *at[1:])); m.grid("Left" + name, mirrored(cells), E3)
streamer("TopStreamer", [(262, 174, 0, 2), (300, 160, 0, 2), (345, 151, 0, 2), (400, 160, 0, 2), (445, 156, 0, 2), (478, 162, 0, 2), (500, 176, 0, 1.4)])
streamer("MidStreamer", [(288, 204, 0, 2), (320, 192, 0, 2), (365, 190, 0, 2), (420, 200, 0, 2), (468, 211, 0, 2), (518, 205, 0, 2), (548, 190, 0, 2), (568, 176, 0, 1.4)])
streamer("Streamer", [(262, 262, 10, 3), (300, 238, 17, 2), (350, 226, 28, 2), (405, 232, 42, 2), (455, 252, 52, 2), (510, 260, 46, 2), (580, 253, 48, 2), (625, 260, 44, 2), (645, 270, 38, 1.4)])
streamer("Whisker1", [(130, 330, 30, 2), (146, 340, 58, 2), (175, 352, 88, 2), (215, 354, 104, 2), (255, 358, 104, 2), (290, 362, 110, 2), (312, 354, 116, 1.4)], WHISKER)
streamer("Whisker2", [(122, 334, 24, 2), (134, 356, 38, 2), (164, 376, 58, 2), (205, 384, 72, 2), (245, 391, 74, 2), (276, 388, 82, 1.4)], WHISKER)
streamer("Whisker3", [(112, 338, 12, 2), (116, 364, 20, 2), (126, 388, 28, 2), (156, 402, 34, 2), (190, 404, 42, 1.4)], WHISKER)

# ---- tail: three flame tips
def tail_color(y, z): px = PX(y); return "Red" if px < 612 else "Orange" if px < 636 else "OrangeLight" if px < 662 else "Yellow"
m.grid("Tail", upright(P((545, 303), (575, 296), (620, 296), (655, 284), (690, 264), (692, 280), (656, 302), (680, 298), (650, 316), (662, 318), (628, 334), (598, 332), (570, 326)), e, tail_color), E3)
