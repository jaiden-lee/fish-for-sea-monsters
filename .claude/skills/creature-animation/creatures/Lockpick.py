"""Lockpick, a swordfish with a golden key for a bill and a stained-glass sail. Sheet 03-Sunken-City-150m/22-24.png, row 1."""
KIND = "Fish"
m = StudModel("Lockpick", [("Steel", "9DA7CE", True), ("SteelLight", "B9C1E2", True), ("SteelDeep", "7A85B2", True), ("Cream", "FCE0B2", True), ("CreamDeep", "EBC893", True),
    ("Blue", "0F50EA", True), ("BlueDeep", "0A38B4", True), ("Gold", "FFD21A", True), ("GoldDeep", "F0AC0C", True), ("Mark", "FFCB1F", False), ("Smile", "14183A", False), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .27; s = (c, c, c); S = 45; e = .2
Y = lambda px: (345 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (272 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
def near(p, *pts):                       # distance in pixels to a line through points
    q = Vector(p); best = 99
    for a, b in zip(pts, pts[1:]): a, b = Vector(a), Vector(b); d = b - a; best = min(best, (q - a - d * min(1, max(0, (q - a).dot(d) / d.length_squared))).length)
    return best

# body: (pixel along the side view, top, bottom, half width in pixels)
rows = [(214, 252, 276, 14), (224, 248, 282, 22), (240, 239, 293, 34), (260, 229, 304, 44), (284, 222, 315, 50), (310, 223, 322, 53), (350, 228, 326, 53), (400, 236, 323, 49), (440, 243, 315, 41), (480, 250, 303, 29), (520, 255, 291, 19), (566, 260, 279, 11)]
def skin(x, y, z):
    px, py = 345 - y * S, 272 - z * S
    if abs(near((px, py), (290, 236), (301, 250), (305, 270), (300, 292), (286, 306))) < 5 and abs(x) > .5: return "SteelDeep"
    line = 271 + 10 * min(1, max(0, (px - 215) / 60)) - 9 * max(0, (px - 430) / 100)
    if py > line: return "CreamDeep" if py > line + 26 and abs(x) < .55 else "Cream"
    return "SteelLight" if 235 < px and abs(py - (250 + (px - 310) * .05)) < 5 and px > 308 else "Steel"
body = hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in rows], c, skin, power=2.2)
cut = Y(306); head = {b: v for b, v in body.items() if (b[1] + .5) * c > cut}; torso = {b: v for b, v in body.items() if b not in head}
m.part("Head", (0, cut, 0)); m.part("Torso", (0, 0, 0))
eyes(m, "Head", head, c, at=(.9, Y(268), Z(255)), out=(.95, .3, .1), size=1.1, skin="Steel")
sticker(m, "Head", head, c, at=(.6, Y(236), Z(278)), out=(.86, .5, -.1), pattern=["X.......", "XX.....X", ".XXXXXXX", "...XXXX."], colors={"X": "Smile"}, size=.1)
SWIRL = ["..........XXX", "..XXXX...XXX.", ".XXXXXX.XXX..", "XXX..XX.XXX..", "XX.XXXX.XX...", "XX.XX..XXX...", "XXX...XXX....", ".XXXXXXX.....", "..XXXXX......"]
GEM = ["...X...", "..XXX..", ".XXXXX.", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."]
flip = lambda rows: [r[::-1] for r in rows]                      # drawn facing left on the sheet
sticker(m, "Torso", torso, c, at=(1.0, Y(347), Z(271)), out=(1, 0, .02), pattern=flip(SWIRL), colors={"X": "Mark"}, size=.095)
sticker(m, "Torso", torso, c, at=(.9, Y(417), Z(278)), out=(1, -.18, -.1), pattern=GEM, colors={"X": "Mark"}, size=.1)
sticker(m, "Torso", torso, c, at=(.7, Y(459), Z(277)), out=(1, -.28, -.1), pattern=GEM, colors={"X": "Mark"}, size=.085)
m.grid("Head", head, s); m.grid("Torso", torso, s)

# the key: a ring with four round lobes, a collar, a shaft and two teeth
k = .17; LOBES = [(100, 240), (100, 284), (77, 262), (122, 262)]
def key(x, y, z):
    px, py = 345 - y * S, 272 - z * S; a = abs(x) / k
    ring = min(math.hypot(px - q, py - r) for q, r in LOBES); hole = ring < 11.5 or math.hypot(px - 100, py - 262) < 16
    if ring < 23 and px < 142 and not hole: return a < 1
    if 134 < px < 146: return a < 2 and abs(py - 262) < 16
    if 145 < px < 225: return a < 1 and abs(py - 262) < 9 or a < 1 and (268 < py < 284 and px < 181 or 270 < py < 306 and (px < 156 or 165 < px < 181))
    return False
def gold(x, y, z):
    px, py = 345 - y * S, 272 - z * S
    return "GoldDeep" if 134 < px < 146 or px > 146 and py > 271 or px < 134 and py > 283 else "Gold"
m.grid("Head", solid(key, (-.5, Y(230), Z(316)), (.5, Y(45), Z(210)), k, gold), (k, k, k))

m.grid("Head", solid(lambda x, y, z: 192 < 345 - y * S < 238 and (abs(x) / 1.25) ** 2.2 + abs(z - .19) ** 2.2 < ((8 + max(0, 345 - y * S - 196) * .3) / S) ** 2.2, (-.6, Y(238), -.4), (.6, Y(192), .8), k * .8,
    lambda x, y, z: "Cream" if z < .02 - (y - Y(230)) * .15 and y < Y(214) else "Steel"), (k * .8,) * 3)

# the sail: scalloped edge, gold window tracery
ARCH = [[(365, 186), (371, 173), (386, 158), (397, 139), (404, 156), (416, 170), (415, 184)],
        [(388, 240), (384, 208), (371, 187), (353, 178), (337, 181), (326, 195), (318, 214), (317, 232)], [(326, 202), (343, 206), (356, 220), (366, 238)],
        [(390, 238), (398, 210), (412, 189), (430, 179), (444, 184), (449, 205)], [(409, 243), (425, 221), (446, 207), (462, 211), (470, 224), (468, 244)], [(445, 248), (462, 238), (478, 234), (489, 243), (493, 256)]]
RAYS = [((330, 232), (308, 160)), ((350, 190), (354, 130)), ((397, 150), (408, 120)), ((425, 190), (464, 146)), ((450, 210), (492, 180)), ((470, 235), (508, 212))]
def glass(y, z):
    p = (345 - y * S, 272 - z * S)
    if min(near(p, *a) for a in ARCH) < 4.2 or abs(p[0] - 391) / 11 + abs(p[1] - 184) / 17 < 1: return "Gold"
    return "BlueDeep" if min(near(p, *r) for r in RAYS) < 4.6 else "Blue"
def fin(name, pivot, poly, color, e=.2, half=1): m.part(name, pivot); m.grid(name, upright(poly, e, color, half), (e, e, e))
fin("DorsalFin", (0, Y(400), Z(248)), P((286, 240), (290, 210), (307, 157), (325, 160), (340, 150), (354, 129), (372, 134), (392, 130), (408, 119), (420, 138), (438, 146), (465, 144), (466, 160), (476, 172), (493, 179), (491, 195), (497, 206), (510, 211), (505, 228), (512, 244), (524, 262), (440, 262), (330, 245)), glass, .16, 2)
def inlay(*shapes): return lambda y, z: "Gold" if any(in_polygon((345 - y * S, 272 - z * S), list(q)) for q in shapes) else "Blue"
fin("Tail", (0, Y(556), Z(270)), P((540, 262), (570, 228), (590, 203), (637, 186), (616, 228), (592, 270), (616, 312), (635, 352), (585, 333), (562, 304), (540, 278)), inlay(((556, 262), (582, 221), (619, 200), (600, 236)), ((556, 278), (600, 302), (617, 336), (582, 318))))
fin("AnalFin", (0, Y(482), Z(296)), P((446, 304), (500, 286), (504, 318), (514, 343), (486, 336), (463, 320)), inlay(((466, 300), (484, 300), (500, 318), (506, 338), (486, 324))))
wing = [(0, -.3), (0, .32), (.7, .62), (1.7, .6), (2.45, .15), (3.1, -.5), (2.0, -.55), (.9, -.6)]; gem = [(.25, .05), (1.5, .36), (2.0, .12), (2.7, -.34), (1.3, -.28)]
both_sides(m, "Fin", (.85, Y(322), Z(300)), flat(wing, e, lambda a, b: "Gold" if in_polygon((a, b), gem) else "Blue"), (e, e, .17), frame((.8, Y(318), Z(299)), (.74, -.55, -.5), (0, .1, 1)))
