"""Lanternjaw, a gulper eel with a huge gaping mouth, a glowing pink pouch and a whip tail. Sheet 04-Midnight-Zone-400m/34-36.png, row 1."""
KIND = "Serpent"
m = StudModel("Lanternjaw", [("Purple", "641580", True), ("PurpleDeep", "4C1066", True), ("Plum", "8E1C9E", True), ("Magenta", "F232B4", True), ("MagentaDeep", "C91F98", True), ("Pink", "FE4DCC", True),
    ("Glow", "FF86EE", True), ("Pale", "FEBEF4", True), ("Throat", "7A0A4A", True), ("Dark", "2E0A42", False), ("Tooth", "F6D2C2", False), ("Gill", "C06BE8", False), ("White", "FFFFFF", False), ("Ring", "F232B4", False), ("Halo", "FFC4F6", False)], OUT)
c = .34; s = (c, c, c); S = 42
Y = lambda px: (390 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (285 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
line = lambda pts, v: next((a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:]) if a[0] <= v <= b[0]), pts[0][1] if v < pts[0][0] else pts[-1][1])

# body with a closed mouth: (pixel along the side view, top, bottom, half width in pixels)
rows = [(110, 212, 366, 54), (122, 206, 374, 63), (140, 202, 381, 69), (165, 200, 384, 73), (205, 197, 379, 74), (245, 198, 358, 73), (270, 200, 336, 66), (300, 202, 318, 60), (340, 207, 309, 55), (380, 217, 303, 49), (420, 236, 303, 41), (450, 256, 310, 33),
        (480, 268, 310, 27), (515, 266, 301, 22), (545, 253, 285, 18), (575, 239, 269, 15), (605, 230, 257, 15), (635, 229, 254, 15), (640, 241, 258, 15), (668, 241, 258, 15)]
FLOOR = [(110, 350), (150, 357), (180, 354), (205, 344), (232, 318), (252, 282)]; ROOF = [(110, 226), (160, 231), (205, 248), (252, 282)]      # the open mouth is between these
BACK, HEAD, TAIL = 252, 285, 556
def wide(px, py):                         # half width of the body at this height
    t, b, w = (line([(r[0], r[n]) for r in rows], px) for n in (1, 2, 3)); q = abs(py - (t + b) / 2) / ((b - t) / 2); return w * max(0, 1 - q ** 2.6) ** (1 / 2.6)
cell = lambda px, py: (math.floor(Y(px) / c), math.floor(Z(py) / c))
RING = cell(462, 0)[0]
def skin(x, y, z):
    px, py, a = 390 - y * S, 285 - z * S, abs(x) * S; j = math.floor(y / c)
    if BACK - 2 <= px < BACK + 14 and 240 < py < 335 and a < min(50, wide(px, py) - 16): return "Magenta" if a > 36 else "Throat"
    if RING - 12 < j <= RING and (RING - j) % 4 < 2: return ("Pale", "Magenta")[(RING - j) % 4]
    if j <= RING - 12: return "Magenta"
    if px < 200 and abs(px - 150) < 8 and 14 < a < 32 and py < 222: return "Dark"
    t, b = (line([(r[0], r[n]) for r in rows], px) for n in (1, 2))
    return "Plum" if py > b - 15 and px > 262 else "PurpleDeep" if py < t + .38 * (b - t) and px < 440 else "Purple"
body = hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in rows], c, skin, power=2.6)
at = lambda b: (390 - (b[1] + .5) * c * S, 285 - (b[2] + .5) * c * S)
opening = lambda px, py: px < BACK and line(ROOF, px) < py < line(FLOOR, px)
lining = {}                               # a pink gum inside the purple lips, one block thick
for b in [b for b in body if opening(*at(b))]:
    px, py = at(b); a = abs(b[0] + .5) * c * S; v = body.pop(b)
    if px > 121 and a < wide(px, py) - 15 and (py < line(ROOF, px) + 14.4 or py > line(FLOOR, px) - 14.4): lining[b] = ("Magenta" if a > wide(px, py) - 32 or px < 136 else "Throat") if py < line(ROOF, px) + 14.4 else "Pink"
body.update(lining)
jaw = {b: v for b, v in body.items() if at(b)[0] < BACK + 12 and at(b)[1] > max(line(FLOOR, at(b)[0]) - 15, 283)}
head = {b: v for b, v in body.items() if b not in jaw and at(b)[0] < HEAD}; torso = {b: v for b, v in body.items() if HEAD <= at(b)[0] < TAIL}; tail = {b: v for b, v in body.items() if at(b)[0] >= TAIL}
def pouch(x, y, z):                       # bright in the middle, pinker toward the throat
    q = (y - Y(180)) * .5 + (z - Z(300)) * .7; return "Pale" if q > .5 else "Glow" if q > -.5 else "Pink"
ballon = ball((0, Y(196), Z(311)), (51 / S, 47 / S, 47 / S), c, pouch, power=2.2)
jaw.update({b: v for b, v in ballon.items() if b not in body})
m.part("Head", (0, Y(HEAD), Z(262))); m.part("Jaw", (0, Y(BACK), Z(280))); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, Y(TAIL), Z(232)))
EYE_GLOW = [". . . D D D D . . .", ". D D D D D D D D .", ". D R R R R R R D .", "D D R H H H H R D D", "D R H W W W W H R D", "D R H W W W W H R D", "D R H W W W W H R D", "D D R H H H H R D D", ". D R R R R R R D .", ". D D D D D D D D .", ". . . D D D D . . ."]
eyes(m, "Head", head, c, at=(1.45, Y(205), Z(219)), out=(.8, .52, .28), size=1.35, pattern=EYE_GLOW, colors={"D": "Dark", "R": "Ring", "H": "Halo"}, skin="Dark")
m.grid("Head", head, s); m.grid("Jaw", jaw, s); m.grid("Tail", tail, s)

# flank: glowing spots in a row above three gill marks
for n in range(5):
    j = cell(303, 0)[0] - 3 * n; k = min(max(b[2] for b in torso if b[1] == q) for q in (j, j - 1)) - 1
    for q in (j, j - 1):
        i = max(b[0] for b in torso if b[1] == q and b[2] == k); torso[i, q, k] = torso[-1 - i, q, k] = "Pale"
for px, h in ((302, 14), (337, 13), (372, 12)):
    sticker(m, "Torso", torso, c, at=(wide(px, 268) / S, Y(px), Z(268)), out=(1, -.05, 0), pattern=[".LLL" if r < 2 or r > h - 3 else "LLL." for r in range(h)], colors={"L": "Gill"}, size=.115)

m.grid("Torso", torso, s)

# long teeth: square steps down to a point
def tooth(part, x, px, py, up):
    for k, (w, h) in enumerate(((.4, .3), (.3, .25), (.2, .25), (.1, .2))): m.grid(part, {(0, 0, 0): "Tooth"}, (w, w, h + .02), Matrix.Translation((x - w / 2, Y(px) - w / 2, Z(py) + up * (k * .25 - .06))) @ Matrix.Diagonal((1, 1, up, 1)))
for k in (1, -1):
    for px, a in ((127, 16), (136, 99), (162, 99), (188, 99)): q = line(ROOF, px); tooth("Head", k * min(a, wide(px, q - 4) - 17) / S, px, q + 10, -1)
    for px, a in ((127, 16), (133, 99), (160, 99)): q = line(FLOOR, px); tooth("Jaw", k * min(a, wide(px, q + 4) - 13) / S, px, q - 10, 1)

# crest: five leaves that lean back
e = .24; TIPS = [(334, 148, 190), (377, 158, 202), (415, 178, 220), (446, 204, 242), (472, 236, 268)]       # tip, and how low the notch behind it goes
edge = [(248, 204)] + [q for px, tip, low in TIPS for q in ((px, tip), (px - 9, low))]
top = lambda px: line([(r[0], r[1]) for r in rows], px)
def leaf(y, z):
    px, py = 390 - y * S, 285 - z * S; n = next((i for i, q in enumerate(TIPS) if px < q[0]), 4); start = edge[2 * n]; tip = TIPS[n]
    under = py - (start[1] + (tip[1] - start[1]) * (px - start[0]) / (tip[0] - start[0]))
    return "Plum" if py > top(px) - 9 else "Magenta" if under < 21 else "MagentaDeep"
m.grid("Torso", upright(P(*edge, (455, 285), (420, 262), (380, 240), (340, 228), (290, 222), (255, 215)), e, leaf), (e, e, e))

side = flat([(0, -.3), (0, .3), (.7, .62), (1.5, 1.02), (2.15, .95), (2.6, .3), (2.55, -.25), (2.05, -.95), (1.4, -1.0), (.7, -.6)], c * .85, lambda a, b: "Plum" if a < .7 else rays((-.5, 0), 13, "Magenta", "MagentaDeep")(a, b))
both_sides(m, "Fin", (1.2, Y(285), Z(312)), side, (c * .85, c * .85, .17), frame((1.05, Y(280), Z(308)), (.68, -.72, -.3), (-.1, -.3, 1)))
