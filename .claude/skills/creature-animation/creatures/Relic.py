"""Relic, a grumpy stonefish that carries a mossy sea temple on its back. Sheet 03-Sunken-City-150m/22-24.png, row 2."""
KIND = "Puffer"                          # the body stays stiff, so the temple doesn't bend
m = StudModel("Relic", [("Tan", "D09F78", True), ("TanDeep", "B98863", True), ("Umber", "8F786C", True), ("Bark", "74605A", True), ("Sand", "E6C08E", True), ("SandDeep", "A67F5B", True), ("Lip", "FDE4B8", True),
    ("LipDeep", "ECCA95", True), ("Stone", "DDC296", True), ("StoneDeep", "BFA177", True), ("Rune", "86705B", False), ("Moss", "76B31C", True), ("MossDeep", "558C12", True), ("Dark", "2E2C1A", False), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .355; s = (c, c, c); S = 38.5
Y = lambda px: (380 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (575 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
side = lambda y, z: (380 - y * S, 575 - z * S)
def step(rows, q): return next((b[1] for b in reversed(rows) if q >= b[0]), rows[0][1])

# body: (pixel along the side view, top, bottom, half width in pixels)
rows = [(182, 548, 624, 42), (205, 531, 632, 56), (230, 515, 636, 66), (260, 505, 639, 77), (300, 498, 642, 90), (350, 497, 642, 91), (400, 501, 638, 86), (440, 507, 628, 77), (480, 515, 613, 62), (510, 521, 601, 50), (548, 527, 592, 37)]
PATCH = [(307, 560, 13), (293, 594, 13), (327, 606, 15), (426, 580, 17), (440, 604, 14), (488, 577, 19), (365, 590, 15), (520, 560, 12)]
def skin(x, y, z):
    px, py = side(y, z); a = abs(x)
    if a > 1 and any(math.hypot(px - q, (py - r) * 1.1) < n for q, r, n in PATCH): return "Bark"
    if a < 1.35 and math.hypot(px - 262, (a * S - 28) * 1.2) < 12 and py < 530: return "Bark"
    back = 535 + 32 * smooth(px, 330, 350) - 6 * smooth(px, 480, 540)
    if px > 312 and py < back: return "Umber"
    low = 624 - 34 * min(1, max(0, (px - 400) / 130)); return "TanDeep" if py > low else "Tan"
def smooth(q, a, b): t = min(1, max(0, (q - a) / (b - a))); return t * t * (3 - 2 * t)
prof = [(Y(a), Z(b), Z(t), w / S) for a, t, b, w in rows]
body = hull(prof, c, skin, power=2.7)

# moss: a layer over the back, with drips down the sides
DRIP = [(284, 0), (288, 511), (297, 516), (308, 541), (326, 515), (336, 522), (352, 508), (415, 519), (432, 527), (446, 562), (463, 534), (478, 512), (486, 520), (514, 526), (525, 0)]
bare = lambda px, x: 366 < px < 412 and 50 < abs(x) * S < 80 or 440 < px < 474 and 38 < abs(x) * S < 56 or 318 < px < 350 and abs(x) * S < 22 or px < 300 and 18 < abs(x) * S < 42 or px < 318 and 62 < abs(x) * S < 74
moss = {b: v for b, v in hull([(a, lo, hi + .34, w + .34) for a, lo, hi, w in prof], c, lambda x, y, z: None if side(y, z)[1] > step(DRIP, side(y, z)[0]) or bare(side(y, z)[0], x) else "MossDeep" if side(y, z)[1] > step(DRIP, side(y, z)[0]) - 13 or math.floor(x / c) * 7 % 5 + math.floor(y / c) * 3 % 7 > 8 else "Moss", power=2.7).items() if b not in body}
cut = Y(322); allof = {**body, **moss}
head = {b: v for b, v in allof.items() if (b[1] + .5) * c > cut}; torso = {b: v for b, v in allof.items() if b not in head}
m.part("Head", (0, cut, 0)); m.part("Torso", (0, 0, 0)); b = .22

# big droopy lips that follow the front of the head
def skin_y(a, py): return max([(q[1] + 1) * c for q in body if abs((q[0] + .5) * c - a / S) < c * .6 and abs((q[2] + .5) * c - Z(py)) < c * .6] or [Y(260)])
def lip(top, drop, r0, r1, name, out=0, n=b):
    pts = [(a, top + drop * (a / 62) ** 2) for a in range(0, 63, 6)]; ys = [skin_y(*q) for q in pts]
    ys = [min(sum(ys[max(0, i - 3):i + 4]) / len(ys[max(0, i - 3):i + 4]), ys[i] + .12) for i in range(len(ys))]
    cells = tube([(a / S, y + out, Z(py), (r0 + (r1 - r0) * a / 62) / S) for (a, py), y in zip(pts, ys)], n, name); cells.update(mirrored(cells)); return cells
upper, lower = lip(578, 38, 15, 10, "Lip", .12), lip(612, 14, 12, 8, "LipDeep", .02)
lips = {**lower, **upper}
for q in [q for q in lips if lips[q] == "LipDeep" and (q[0], q[1], q[2] + 1) in upper]: lips[q] = "Rune"        # the line of the mouth
m.grid("Head", lips, (b, b, b))

GRUMPY = ["W W W W W W W W W", "W I I I I I I I W", "W I I I G G I I W", "W I I I G G I I W", "W I I I I I I I W", ". W I I I I I W .", ". . W W W W W . ."]
AT, OUT_ = (1.6, Y(240), Z(556)), Vector((.74, .66, .1)).normalized()
eyes(m, "Head", head, c, at=AT, out=OUT_, size=1.05, pattern=GRUMPY, skin="Tan")
m.grid("Head", head, s); m.grid("Torso", torso, s)
# heavy brows, slanting down toward the front
fwd = Vector((-OUT_.y, OUT_.x, 0)).normalized(); up = OUT_.cross(fwd) * -1; up = up if up.z > 0 else -up
fwd = (fwd - up * .36).normalized(); up = (Z_UP - fwd * fwd.z).normalized(); n = fwd.cross(up); d = [Vector(((q[0] + .5) * c, (q[1] + .5) * c, (q[2] + .5) * c)) - Vector(AT) for q in head if q[0] >= 0]
reach = max(v.dot(n) for v in d if abs(v.dot(fwd)) < .5 and abs(v.dot(up)) < .4); g = Matrix((fwd, up, n)).transposed().to_4x4(); g.translation = Vector(AT) + n * (reach + .62) + up * .36 - fwd * .8
brow = {(i, j, -k): "Sand" if j == 2 else "Tan" if j else "TanDeep" for i in range(8) for j in range(3) for k in range(1, 5) if not (j == 2 and i in (0, 7))}
for f in (g, MIRROR @ g): m.grid("Head", brow, (b, b, b), f)

# blocks: box(part, side pixels front, back, top, bottom, half width or (from, to) in pixels, color)
e = .27; grids = {}
def box(part, a, z, top, low, w, color):
    lo, hi = (w if isinstance(w, tuple) else (-w, w)); r = lambda v: round(v / e); G = grids.setdefault(part, {})
    for i in range(r(lo / S), max(r(hi / S), r(lo / S) + 1)):
        for j in range(r(Y(z)), r(Y(a))):
            for k in range(r(Z(low)), r(Z(top))):
                n = color((i + .5) * e, (j + .5) * e, (k + .5) * e) if callable(color) else color
                if n: G[i, j, k] = n
                else: G.pop((i, j, k), None)
# stone spikes on the forehead
box("Head", 203, 221, 519, 560, 9, "Sand"); box("Head", 203, 230, 528, 560, 14, "Tan")
box("Head", 238, 252, 485, 530, 12, "Sand"); box("Head", 234, 264, 499, 530, 14, "Tan")
box("Head", 275, 294, 465, 520, 13, "Sand"); box("Head", 268, 306, 476, 520, 17, "Tan")
for q in (1, -1): box("Head", 240, 256, 512, 540, tuple(sorted((38 * q, 52 * q))), "Tan")
# temple
brick = lambda x, y, z: "StoneDeep" if (math.floor(z / e) % 4 == 0) else "Stone"
box("Torso", 344, 505, 494, 508, 40, "Stone"); box("Torso", 352, 385, 482, 500, 22, "Stone")
box("Torso", 386, 454, 447, 500, 33, brick); box("Torso", 380, 460, 480, 500, 36, "Stone")
for q in (1, -1): box("Torso", 407, 433, 456, 497, tuple(sorted((22 * q, 33 * q))), "Dark")
for q in (1, -1): box("Torso", 411, 429, 450, 470, tuple(sorted((22 * q, 33 * q))), "Dark")
box("Torso", 374, 465, 440, 452, 46, "StoneDeep"); box("Torso", 374, 465, 419, 443, 46, "Stone"); box("Torso", 384, 455, 410, 424, 37, "Stone"); box("Torso", 398, 441, 401, 414, 25, "Stone")
# towers with moss caps, two in front and one behind
def tower(a, z, top, low, x, w):
    q = lambda k: (x - k, x + k)
    box("Torso", a, z, top, low, q(w), brick); box("Torso", a - 8, z + 8, top - 9, top + 7, q(w + 8), "MossDeep"); box("Torso", a - 8, z + 8, top - 9, top, q(w + 8), "Moss"); box("Torso", a, z, top - 18, top, q(w - 1), "Moss")
for q in (1, -1): tower(320, 355, 460, 508, 47 * q, 15)
tower(478, 512, 466, 512, 0, 19)
box("Torso", 474, 484, 470, 487, (18, 28), "MossDeep"); box("Torso", 494, 504, 470, 487, (-28, -18), "MossDeep")
for part, G in grids.items(): m.grid(part, G, (e, e, e))

# carved plaques on the sides, tridents on the roof
SPIRAL = ["SSSSSSSSS", "SRRRRRRRS", "SRSSSSSRS", "SRSRRRSRS", "SRSSRSSRS", "SRRRRRRRS", "SSSSSSSSS"]
def plaque(cells, at, out, pattern, size, thick=.32):
    r, w, h = pattern, len(pattern[0]) * size, len(pattern) * size; n = Vector(out).normalized(); at = Vector(at); u = (Z_UP - n * n.z).normalized(); a = u.cross(n)
    d = [Vector((q[0] + (t & 1), q[1] + (t >> 1 & 1), q[2] + (t >> 2))) * c - at for q in cells for t in range(8)]; reach = max(v.dot(n) for v in d if abs(v.dot(a)) < w * .4 and abs(v.dot(u)) < h * .4)
    f = Matrix((a, u, n)).transposed().to_4x4(); f.translation = at + n * (reach + .1 - thick) - a * w / 2 - u * h / 2
    plate = {(i, len(r) - 1 - j, 0): "Rune" if ch == "R" else "Stone" for j, row in enumerate(r) for i, ch in enumerate(row)}
    for g in (f, MIRROR @ f): m.grid("Torso", plate, (size, size, thick), g)
plaque(allof, (2.1, Y(383), Z(531)), (1, -.03, .2), SPIRAL, .18)
plaque(allof, (1.4, Y(502), Z(539)), (1, -.4, .12), ["SSSSSSS", "SRRRRRS", "SRSSSRS", "SRSRSRS", "SRSSSRS", "SRRRRRS", "SSSSSSS"], .15)
X_AX = (1, 0, 0)
FORK = ["....X....", "X..XXX..X", "X...X...X", "X...X...X", "XX..X..XX", ".XXXXXXX.", "....X....", "....X...."]
f = .1; G = grids["Torso"]; mid = Y(419.5); W = 4.5 * f
edge = lambda k, sign, ok: (max if sign > 0 else min)((q[k] + (sign > 0)) * e for q in G if ok(q))
def trident(at, along, up):
    g = frame(at, along, up) @ Matrix.Translation((-W, -4 * f, -.03)); cells = {(i, 7 - j, 0): "Rune" for j, r in enumerate(FORK) for i, ch in enumerate(r) if ch == "X"}
    m.grid("Torso", cells, (f, f, .09), g); return cells, g
trident((0, mid, edge(2, 1, lambda q: True)), X_AX, (0, 1, 0))
cells, g = trident((edge(0, 1, lambda q: Z(442) < (q[2] + .5) * e < Z(427)), mid, Z(431)), (0, 1, 0), Z_UP); m.grid("Torso", cells, (f, f, .09), MIRROR @ g)
trident((0, edge(1, 1, lambda q: Z(442) < (q[2] + .5) * e < Z(427)), Z(431)), (-1, 0, 0), Z_UP)

S_FIN = .29
# fins: broad fans with thick rays
def fin(name, pivot, poly, color, half=1): m.part(name, pivot); m.grid(name, upright(poly, S_FIN, color, half), (S_FIN,) * 3)
fin("Tail", (0, Y(540), Z(560)), P((528, 536), (548, 520), (564, 498), (580, 485), (598, 500), (610, 540), (610, 574), (601, 610), (582, 628), (558, 610), (528, 588)), rays((Y(500), Z(558)), 11, "Sand", "SandDeep"))
fin("AnalFin", (0, Y(488), Z(606)), P((458, 612), (500, 595), (532, 606), (536, 620), (524, 641), (493, 652)), rays((Y(462), Z(590)), 15, "Sand", "SandDeep"))
ray = rays((-.5, 0), 13, "Sand", "SandDeep")
fan = [(0, -.45), (0, .45), (.8, .95), (1.7, 1.4), (2.3, 1.3), (2.9, .8), (3.05, -.1), (2.85, -1.0), (2.2, -1.6), (1.5, -1.4), (.7, -.9)]
both_sides(m, "Fin", (2.05, Y(338), Z(606)), flat(fan, S_FIN, ray), (S_FIN, S_FIN, .2), frame((1.95, Y(334), Z(606)), (.66, -.74, -.22), (-.15, -.1, 1)))
low = [(0, -.35), (0, .35), (.7, .75), (1.25, .7), (1.5, .1), (1.3, -.6), (.8, -.7)]
both_sides(m, "Pelvic", (.95, Y(285), Z(632)), flat(low, S_FIN, ray), (S_FIN, S_FIN, .2), frame((.95, Y(283), Z(630)), (.35, -.35, -.9), (0, 1, -.4)))
