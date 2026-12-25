"""Hollow, a white frilled shark with a black gaping mouth and rings of thorns around its neck. Sheet 07-The-Void-3000m/58-60.png, row 2."""
KIND = "Fish"
m = StudModel("Hollow", [("White", "EFE6EF", True), ("WhiteDeep", "D3C8DE", True), ("Lip", "FBF3F2", True), ("Violet", "8568B6", True), ("VioletDeep", "6C5199", True), ("Stripe", "6A2A96", True), ("Plum", "8C2566", True), ("PlumDeep", "6C1850", True),
    ("Bone", "FBE6D8", True), ("BoneDeep", "E6C8B8", True), ("Gum", "5E1448", False), ("Maw", "1C0620", False), ("Tooth", "FFF1E0", False), ("Red", "F0182C", False), ("Hot", "FF8A7A", False), ("Ink", "1E1030", False)], OUT)
c = .6; s = (c, c, c); S = 20.4; g = .45
Y = lambda px: (330 - px) / S             # sheet pixels to studs, side view
Z = lambda py: (560 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
def on(table, v):                         # read a value between two entries of a table
    return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])

# ---- body: (pixel along the side view, top, bottom, half width in pixels). The mouth is carved out of it
rows = [(52, 531, 634, 26), (64, 525, 641, 38), (84, 517, 646, 50), (110, 509, 648, 59), (145, 503, 646, 64), (180, 503, 642, 66), (230, 504, 632, 64), (290, 505, 618, 59), (340, 506, 611, 53), (400, 518, 602, 43), (460, 534, 590, 30), (520, 548, 576, 17), (556, 554, 572, 12)]
row = lambda n, px: on([(r[0], r[n]) for r in rows], px)
ARCH = [(52, 549), (90, 547), (130, 551), (160, 562), (188, 590)]         # upper lip, front to corner
LIP = [(80, 624), (120, 628), (160, 616), (188, 592)]                     # lower lip
BACK, CORNER = 142, 188
curve = lambda x: min(1, abs(x) / 60) ** 3
arch = lambda px, x: min(590, on(ARCH, px) + 14 * curve(x))
lip = lambda px, x: max(592, on(LIP, px) - 12 * curve(x))
def zone(px, py, x):                      # x in pixels from the middle
    if px < CORNER and py > lip(px, x): return "jaw" if px > 78 + 8 * (py > 640) else None
    return "mouth" if px < CORNER and py > arch(px, x) else "head"
def skin(x, y, z):
    px, py = 330 - y * S, 560 - z * S; X = abs(x) * S; what = zone(px, py, X); wide = row(3, px)
    if what is None: return None
    if what == "mouth":
        if X > wide * .84: return None
        return "Maw" if px > BACK else None
    if what == "jaw": return "Lip" if py < lip(px, X) + 13 else "White" if py < 640 else "WhiteDeep"
    if px < CORNER and py > arch(px, X) - 13: return "Lip"
    if px < 205: return "White" if py < 545 or px < 120 else "WhiteDeep"
    for n in range(5):                    # chevrons on the flanks, two blocks wide with two between, pointing back
        j = math.floor(y / c); a = FIRST - 4 * n; bend = max(0, 2 - int(abs(py - 556) / (S * c)))
        tall = (40, 36, 30, 24, 16)[n]
        if a - 1 <= j + bend <= a and -tall < py - 556 < tall and X > 11: return "Stripe"
    return "WhiteDeep" if py > row(2, px) - 26 else "White"
FIRST = math.floor(Y(316) / c)
body = hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in rows], c, skin, power=2.3)
where = lambda b: (330 - (b[1] + .5) * c * S, 560 - (b[2] + .5) * c * S, abs(b[0] + .5) * c * S)
jaw = {b: v for b, v in body.items() if zone(*where(b)) == "jaw"}
for b in list(jaw):                       # hollow the mouth floor, so the lower lip stands up as a rim
    px, py, x = where(b)
    if 98 < px < BACK and py < lip(px, x) + 9 and x < row(3, px) - 20: del jaw[b]
for b in list(jaw):
    if (b[0], b[1], b[2] + 1) not in jaw and (b[0], b[1], b[2] - 1) in jaw and jaw[b] != "Lip" and where(b)[0] < BACK: jaw[b] = "Gum"
for b, v in body.items():                 # the roof of the mouth is dark too
    px, py, x = where(b)
    if b not in jaw and px < CORNER and v == "Lip" and (b[0], b[1], b[2] - 1) not in body and 70 < px and x < row(3, px) - 24: body[b] = "Gum"
HEAD = 322                                # behind the collar, so the collar stays stiff with the head
head = {b: v for b, v in body.items() if b not in jaw and where(b)[0] < HEAD}; torso = {b: v for b, v in body.items() if b not in head and b not in jaw}
m.part("Head", (0, Y(HEAD), Z(560))); m.part("Jaw", (0, Y(182), Z(606))); m.part("Torso", (0, 0, Z(560)))
ANGRY = ["K K K . . . . . . .", "K R K K K . . . . .", "K R R R K K K . . .", ". K R H H R K K K .", ". K R H H R R R K K", ". . K R R R R K K .", ". . . K K K K . . ."]
eyes(m, "Head", head, c, at=(2.45, Y(122), Z(528)), out=(.78, .57, .25), size=1.7, pattern=ANGRY, colors={"K": "Ink", "R": "Red", "H": "Hot"}, skin="White")
sticker(m, "Head", head, c, at=(1.6, Y(76), Z(529)), out=(.85, .45, .28), pattern=["XX..", ".XXX", "..XX"], colors={"X": "Ink"}, size=.22)

# ---- teeth: (pixel along, pixels out from the middle, length in studs)
def tooth(part, px, wide, py, up, long):
    for sx in (-1, 1): spike(m, part, (sx * wide / S, Y(px), Z(py)), (0, .1, up), .75, long, "Tooth", steps=3)
for px, wide, long in [(66, 14, 1.0), (76, 38, 1.7), (104, 50, 1.3), (134, 55, 1.2)]: tooth("Head", px, wide, arch(px, wide) - 3, -1, long)
for px, wide, long in [(90, 25, 1.4), (108, 45, 1.7), (138, 51, 1.3)]: tooth("Jaw", px, wide, lip(px, wide) + 5, 1, long)
m.grid("Head", head, s); m.grid("Jaw", jaw, s); m.grid("Torso", torso, s)

# ---- collar: four rings of thorns, dark and pale in turn. Each ring is wider and leans back
def thorn(at, out, width, long, color, deep, steps=4):
    """A flat-sided thorn made of single blocks, so 50 of them stay light."""
    n = Vector(out).normalized(); a = n.cross(Vector((0, 1, 0))).normalized(); f = Matrix((a, n.cross(a), n)).transposed().to_4x4(); f.translation = Vector(at); h = long / steps
    for i in range(steps):
        w = width * (1 - i / steps); m.grid("Head", {(0, 0, 0): deep if i == 0 else color}, (w, w * .8, h + (.5 if i == 0 else .02)), f @ Matrix.Translation((-w / 2, -w * .4, i * h - (.5 if i == 0 else .02))))
COUNT = 14
for ring, (px, name, long, lean) in enumerate([(200, "Plum", 1.7, .5), (222, "Bone", 2.5, .55), (248, "Plum", 2.6, .6), (272, "Bone", 3.8, .6)]):
    mid = (row(1, px) + row(2, px)) / 2; tall, wide = (row(2, px) - row(1, px)) / 2, row(3, px)
    for i in range(COUNT):
        a = math.tau * (i + (.5 if ring % 2 else 0)) / COUNT; x, z = math.sin(a), math.cos(a)
        thorn((x * (wide - 5) / S, Y(px), Z(mid) + z * (tall - 5) / S), (x, -lean, z), 1.9, long, name, name + "Deep")

# ---- fins
def fin(name, pivot, poly, color): m.part(name, pivot); m.grid(name, upright(poly, g, color), (g, g, g))
fade = lambda o, step=12: rays(o, step, "Violet", "VioletDeep")
fin("DorsalFin", (0, Y(318), Z(515)), P((262, 522), (272, 490), (288, 466), (310, 446), (336, 434), (368, 424), (352, 452), (344, 478), (350, 524)), fade((Y(250), Z(530))))
fin("BackFin", (0, Y(440), Z(530)), P((404, 536), (424, 514), (444, 502), (482, 492), (464, 516), (464, 548)), fade((Y(395), Z(545))))
fin("AnalFin", (0, Y(446), Z(588)), P((420, 582), (440, 606), (460, 618), (488, 628), (470, 602), (468, 572)), fade((Y(400), Z(575))))
fin("Tail", (0, Y(536), Z(563)), P((526, 554), (548, 528), (570, 500), (596, 484), (630, 470), (610, 498), (598, 524), (582, 560), (594, 590), (600, 622), (602, 664), (574, 634), (550, 606), (526, 574)), fade((Y(500), Z(563)), 11))
side = flat([(0, -1.8), (0, 1.8), (1.6, 2.0), (3.2, 1.6), (4.8, .6), (6.3, -.8), (7.8, -2.8), (5.8, -2.4), (4.0, -2.1), (2.4, -2.1)], g, rays((-1.8, 1.6), 8, "Violet", "VioletDeep"))
both_sides(m, "Fin", (2.0, Y(330), Z(596)), side, (g, g, .3), frame((1.7, Y(326), Z(592)), (.7, -.55, -.5), (0, .5, 1)))
