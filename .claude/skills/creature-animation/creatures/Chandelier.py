"""Chandelier, a purple anglerfish with needle teeth and a lure that branches into three bulbs. Sheet 04-Midnight-Zone-400m/31-33.png, row 2."""
KIND = "Puffer"
m = StudModel("Chandelier", [("Purple", "8550C2", True), ("PurpleDeep", "6B3BA6", True), ("Lip", "A96BDD", True), ("Dark", "54267E", True), ("Darker", "431C68", True), ("Maw", "24092F", False),
    ("Fin", "A846B8", True), ("FinDeep", "80309A", True), ("Pink", "FF90F6", True), ("Magenta", "EE1FD0", True), ("Tooth", "FBE9C6", False),
    ("Peach", "FF9C94", True), ("Bulb", "FFE27A", True), ("BulbLight", "FFF9BE", True), ("White", "FFFFFF", False)], OUT)
c = .35; s = (c, c, c); S = 31.5
Y = lambda px: (370 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (610 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
def on(table, px):                        # read a value between two pixels of a table
    return next((b + (d - b) * (px - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= px <= e), table[0][1] if px < table[0][0] else table[-1][1])

# body: (pixel along the side view, top, bottom, half width in pixels). The mouth is carved out of it.
rows = [(192, 575, 676, 40), (206, 568, 684, 56), (226, 552, 693, 68), (255, 536, 701, 78), (290, 523, 704, 84), (335, 517, 704, 86), (380, 527, 698, 80), (420, 546, 683, 64), (455, 568, 655, 40), (480, 580, 622, 20), (492, 584, 618, 16)]
ARCH = [(224, 570), (250, 578), (285, 600), (310, 620), (332, 640)]       # upper lip line, front to corner
LIP = [(192, 656), (240, 660), (285, 654), (332, 638)]                   # lower lip line
BACK = 268                                # the throat wall
def arch(px, x): return min(640, on(ARCH, px) + 12 * min(1, abs(x) / 72) ** 3)   # both lips close in toward the cheeks, so the mouth is round
def lip(px, x): return on(LIP, px) - 7 * min(1, abs(x) / 72) ** 3
def zone(px, py, x):                      # x in pixels from the middle
    if px < 332 and py > lip(px, x): return "jaw"
    return "mouth" if px < 332 and py > arch(px, x) else "head" if px > 222 else None
SLITS = [((474, 606), (452, 658)), ((430, 612), (408, 668)), ((386, 656), (366, 700)), ((342, 662), (322, 704))]   # each is (top, bottom)
SPOTS = [(393, 557, 11, 13), (424, 574, 9, 11), (452, 588, 7, 7)]
def skin(x, y, z):
    px, py = 370 - y * S, 610 - z * S; wide = on([(r[0], r[3]) for r in rows], px); X = x * S; what = zone(px, py, X)
    if what is None: return None
    if what == "mouth": return "Maw" if px > BACK and abs(x) * S < wide * .86 else None
    if what == "jaw": return "Lip" if py < lip(px, X) + 12 else "Purple" if py < 688 else "PurpleDeep"
    if px < 332 and py > arch(px, X) - 13: return "Lip"
    if px < 332 + 16 * math.cos((py - 575) / 14): return "Purple" if py > 532 else "PurpleDeep"
    if any(((px - a) / rx) ** 2 + ((py - b) / ry) ** 2 < 1 for a, b, rx, ry in SPOTS): return "Pink"
    for (a, b), (d, e) in SLITS:
        if b < py < e and abs(px - a - (d - a) * (py - b) / (e - b)) < 9: return "Magenta"
    return "Dark" if py < 610 else "Darker"
body = hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in rows], c, skin, power=2.4)
HEAD = Y(338)
where = lambda b: (370 - (b[1] + .5) * c * S, 610 - (b[2] + .5) * c * S, abs(b[0] + .5) * c * S)
jaw = {b: v for b, v in body.items() if where(b)[0] < 332 and zone(*where(b)) == "jaw"}
# hollow the mouth floor a little, so the lower lip stands up as a rim
for b in list(jaw):
    px, py, x = where(b)
    if 212 < px < BACK and py < lip(px, x) + 12 and x < on([(r[0], r[3]) for r in rows], px) - 22: del jaw[b]
for b, v in list(jaw.items()):
    around = [(b[0] + 1, b[1], b[2]), (b[0] - 1, b[1], b[2]), (b[0], b[1] + 1, b[2]), (b[0], b[1], b[2] - 1)]
    if (b[0], b[1], b[2] + 1) not in jaw and where(b)[0] < BACK and v != "Lip" and all(q in jaw for q in around): jaw[b] = "Maw"
head = {b: v for b, v in body.items() if b not in jaw and (b[1] + .5) * c > HEAD}; torso = {b: v for b, v in body.items() if b not in head and b not in jaw}
m.part("Head", (0, HEAD, Z(600))); m.part("Jaw", (0, Y(328), Z(638))); m.part("Torso", (0, 0, Z(600)))
EYEBALL = [". . W W W W . .", ". W I I I I W .", "W I M M M M I W", "W I M G G M I W", "W I M G G M I W", "W I M M M M I W", "W I I I I I I W", ". W I I I I W .", ". . W W W W . ."]
eyes(m, "Head", head, c, at=(2.1, Y(290), Z(555)), out=(.85, .5, .18), size=1.8, pattern=EYEBALL, colors={"W": "Darker", "I": "Maw", "M": "Magenta"}, skin="Purple")

# needle teeth along both lips: (pixel along the side view, how far out from the middle in pixels, length in studs)
def tooth(part, px, wide, py, up, long):
    for sx in (-1, 1): spike(m, part, (sx * wide / S, Y(px), Z(py)), (0, .12, up), .44, long, "Tooth", steps=4)
for px, wide, long in [(229, 12, 1.35), (234, 33, 1.5), (246, 51, 1.2), (266, 65, 1.0), (288, 72, .8)]: tooth("Head", px + 7, wide - 5, arch(px, wide) - 3, -1, long)
for px, wide, long in [(199, 13, 1.5), (209, 37, 1.35), (232, 58, 1.45), (260, 70, 1.15), (286, 76, .8)]: tooth("Jaw", px + 7, wide - 6, lip(px, wide) + 5, 1, long)
m.grid("Head", head, s); m.grid("Jaw", jaw, s); m.grid("Torso", torso, s)

# the lure: one stalk that splits in three, with a glowing bulb on each
m.part("Lure", (0, Y(272), Z(452)))       # only the three branches swing. The stalk is stiff and belongs to the head
at = lambda px, py, x, r: (x / S, Y(px), Z(py), r)
stalk = tube([at(334, 535, 0, .5), at(330, 498, 0, .46), at(314, 466, 0, .42), at(288, 448, 0, .4), at(255, 444, 0, .38)], c, "Dark")
stalk |= tube([at(255, 444, 0, .38), at(215, 450, 0, .36), at(182, 470, 0, .35), at(164, 496, 0, .35), at(158, 520, 0, .35)], c, "Dark")
arm = tube([at(312, 474, 0, .4), at(292, 474, 14, .38), at(272, 462, 34, .36), at(250, 456, 58, .35), at(228, 460, 80, .35), at(210, 474, 92, .35), at(204, 494, 92, .35)], c, "Dark")
stalk |= arm; stalk |= mirrored(arm)
def bulb(px, py, x):
    j, k, i = round(Y(px) / c), round(Z(py) / c), round(x / S / c)
    half = [-2, -1, 0, 1] if i == 0 else [i - 2, i - 1, i, i + 1]
    out = {}
    for a, ii in enumerate(half):
        for b in range(4):
            for d in range(5):
                edge = (a in (0, 3)) + (b in (0, 3)) + (d in (0, 4))
                if edge < 2: out[ii, j + b - 2, k + 2 - d] = "Peach" if d < 2 else "BulbLight" if d == 3 else "Bulb"
    return out
side = bulb(203, 508, 92); stalk |= bulb(158, 534, 0) | side | mirrored(side)
branches = {b: v for b, v in stalk.items() if (b[1] + .5) * c > Y(272)}
m.grid("Head", {b: v for b, v in stalk.items() if b not in branches and b not in head}, s); m.grid("Lure", branches, s)

def fin(name, pivot, poly, color): m.part(name, pivot); m.grid(name, upright(poly, c, color), s)
fin("DorsalFin", (0, Y(400), Z(540)), P((338, 530), (356, 494), (374, 468), (400, 462), (427, 450), (432, 472), (463, 489), (462, 512), (481, 526), (471, 545), (472, 575), (420, 555)), rays((Y(375), Z(585)), 13, "Fin", "FinDeep"))
fin("Tail", (0, Y(482), Z(600)), P((474, 584), (490, 566), (512, 542), (554, 525), (578, 562), (570, 594), (577, 626), (554, 667), (512, 654), (490, 632), (474, 616)), rays((Y(450), Z(600)), 11, "Fin", "FinDeep"))
side = flat([(0, -.5), (0, .5), (1.2, 1.05), (2.4, 1.35), (2.85, .7), (2.95, 0), (2.7, -.6), (2.3, -1.4), (1.2, -1.0)], c, rays((-.7, 0), 12, "Fin", "FinDeep"))
both_sides(m, "Fin", (2.3, Y(352), Z(628)), side, (c, c, .22), frame((2.2, Y(348), Z(628)), (.76, -.63, -.1), (0, 0, 1)))
