"""Strobe, a silver hatchetfish with a deep axe-shaped body and turquoise belly lights. Sheet 04-Midnight-Zone-400m/31-33.png, row 1."""
KIND = "Fish"
m = StudModel("Strobe", [("Silver", "AEB1CC", True), ("SilverLight", "D3D3E6", True), ("SilverDeep", "8A8EB0", True), ("Gill", "333E66", True), ("Slate", "4E5E96", True), ("Navy", "2F4378", True),
    ("Belly", "138A9E", True), ("Glow", "12F0EE", True), ("Pale", "8CFDFC", True), ("Fin0", "1C6A88", True), ("Fin1", "2590A6", True), ("Fin2", "2DB9C2", True), ("Fin3", "2FE3DC", True),
    ("Ink", "14183A", False), ("White", "FFFFFF", False), ("Cyan", "3DF3F5", False)], OUT)
c = .3; s = (c, c, c); S = 35
Y = lambda px: (340 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (265 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
def on(table, px):                        # read a value between two pixels of a table
    return next((b + (d - b) * (px - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= px <= e), table[0][1] if px < table[0][0] else table[-1][1])

# body: (pixel along the side view, top, bottom, half width in pixels)
rows = [(156, 230, 292, 24), (166, 222, 306, 33), (182, 210, 321, 42), (205, 194, 340, 50), (245, 178, 360, 58), (287, 169, 368, 61), (325, 174, 363, 60), (360, 183, 348, 55), (400, 200, 324, 44), (440, 221, 294, 30), (478, 238, 275, 17), (496, 243, 270, 12)]
GILL = [(180, 246), (205, 262), (236, 276), (262, 268), (285, 254), (305, 240)]     # (height, pixel of the dark line behind the cheek)
LIGHTS = {}                               # diamond lights along the side: (column, row) -> color
for px, py, wide, tall in [(345, 232, 2, 3), (387, 238, 2, 3), (429, 244, 2, 2), (460, 246, 1, 2)]:
    j, k = round(Y(px) / c), round(Z(py) / c)
    LIGHTS.update({(j - 1 - a, k - 1 + b): "Pale" for a in range(wide) for b in range(tall)})
TOP = math.floor(Z(248) / c)              # the frown: its top row in the middle, one block lower for each block to the side
def skin(x, y, z):
    px, py = 340 - y * S, 265 - z * S; i, j, k = (math.floor(v / c) for v in (abs(x), y, z))
    keel = max(0, (py - 285) / 85)                                       # the belly narrows to a keel, like an axe
    if abs(x) * S > on([(r[0], r[3]) for r in rows], px) * (1 - .55 * keel): return None
    if px < 212:
        drop = TOP - i - k; tall = 3 if i < 2 else 2
        if 0 <= drop < tall: return None if px < 160 + 6 * i else "Ink"
        if drop == tall or drop == tall + 1 and i > 1: return "SilverLight"
    line = on([(a, b) for a, b in GILL], py)
    if px < line - 5 and py < on([(150, 288), (175, 300), (205, 312), (235, 308), (262, 285), (300, 270)], px):
        return "SilverLight" if i == 0 and py < 232 else "SilverDeep" if py > 280 and px > 205 else "Silver"
    if px < line + 7 and py < 285: return "Gill"
    if px < on([(168, 298), (186, 316), (210, 310), (236, 322), (262, 300), (282, 280)], py) and py < 275: return "SilverLight" if py < 212 else "Silver"
    edge = on([(200, 290), (300, 288), (400, 274), (480, 262)], px)
    if py > edge:
        if px < 214: return "Glow" if i in (0, 2, 4) else "Belly"
        reach = on([(200, 305), (270, 300), (330, 310), (380, 296), (480, 268)], px)
        return "Belly" if py < reach or (j - math.floor(Y(205) / c)) % 3 == 0 else "Glow"
    if (j, k) in LIGHTS: return LIGHTS[j, k]
    return "Slate" if py < on([(300, 205), (400, 222), (490, 246)], px) else "Navy"
body = hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in rows], c, skin, power=2.3)
HEAD = Y(252)
head = {b: v for b, v in body.items() if (b[1] + .5) * c > HEAD}; torso = {b: v for b, v in body.items() if b not in head}
m.part("Head", (0, HEAD, Z(250))); m.part("Torso", (0, 0, Z(250)))
EYEBALL = [". . W W W W . .", ". W I I I I W .", "W I C C I I I W", "W C G G C I I W", "W C G G C I I W", "W I C C I I I W", "W I I I I I I W", ". W I I I I W .", ". . W W W W . ."]
eyes(m, "Head", head, c, at=(1.4, Y(214), Z(236)), out=(.9, .42, .1), size=2.05, pattern=EYEBALL, colors={"W": "SilverDeep", "C": "Cyan"}, skin="Silver")
m.grid("Head", head, s); m.grid("Torso", torso, s)

def glow(origin, near, far, step):        # fins brighten toward the edge, with darker rays
    ray = rays(origin, step, 0, 1)
    def color(a, b): t = (math.hypot(a - origin[0], b - origin[1]) - near) / (far - near); return ("Fin0" if t < .15 else "Fin2" if t > .8 else "Fin1") if ray(a, b) else "Fin1" if t < .15 else "Fin3" if t > .62 else "Fin2"
    return color
def fin(name, pivot, poly, color): m.part(name, pivot); m.grid(name, upright(poly, c, color), s)
fin("DorsalFin", (0, Y(365), Z(195)), P((288, 182), (312, 152), (352, 123), (395, 114), (430, 110), (422, 138), (446, 146), (442, 168), (459, 181), (454, 200), (456, 226), (400, 212), (340, 190)), glow((Y(330), Z(235)), 1.2, 4.3, 14))
fin("AnalFin", (0, Y(415), Z(305)), P((355, 340), (385, 361), (428, 368), (430, 346), (445, 330), (458, 312), (455, 285), (410, 300)), glow((Y(365), Z(285)), 1.0, 2.9, 17))
fin("BellyFin", (0, Y(295), Z(360)), P((272, 360), (290, 382), (314, 398), (314, 350), (290, 350)), glow((Y(270), Z(350)), 0, 2, 16))
fin("Tail", (0, Y(480), Z(256)), P((474, 242), (500, 218), (528, 194), (577, 180), (562, 225), (546, 257), (558, 285), (570, 338), (518, 318), (496, 294), (474, 272)), glow((Y(455), Z(256)), .8, 3.5, 14))
side = flat([(0, -.45), (0, .45), (1.0, .95), (2.1, 1.05), (3.0, .75), (2.75, .3), (2.8, -.15), (2.3, -.6), (2.15, -1.3), (1.2, -1.15), (.5, -.75)], c, glow((-.7, .1), .9, 3.6, 15))
both_sides(m, "Fin", (1.5, Y(292), Z(285)), side, (c, c, .2), frame((1.4, Y(288), Z(284)), (.74, -.64, -.18), (0, -.1, 1)))
