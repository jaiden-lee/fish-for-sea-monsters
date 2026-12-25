"""Lance, a black and silver viperfish with huge curved fangs and rows of cyan lights. Sheet 05-The-Abyss-800m/37-39.png, row 2."""
KIND = "Fish"
m = StudModel("Lance", [("Dark", "2B2A44", True), ("Slate", "45436A", True), ("Black", "1A1926", True), ("Silver", "C5B6DC", True), ("SilverDeep", "A193BF", True), ("SilverLight", "D9CEEB", True), ("Seam", "75679C", True), ("Fin", "3A3966", True), ("Blue", "1551FC", True),
    ("Glow", "14F2FC", True), ("Mouth", "0E0D1A", False), ("Fang", "3FE9F7", False), ("FangLight", "B4FDFF", False), ("Tooth", "8FC4DE", False), ("Ink", "080A1C", False), ("Ice", "D2FFFF", False)], OUT)
c = .34; s = (c, c, c); S = 60           # pixels of the sheet's side view at double size
Y = lambda px: (660 - px) / S
Z = lambda py: (300 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
line = lambda pts, v: next((a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:]) if a[0] <= v <= b[0]), pts[0][1] if v < pts[0][0] else pts[-1][1])
px_of = lambda y: 660 - y * S
py_of = lambda z: 300 - z * S

# body with the upper jaw: (pixel along the side view, top, bottom, half width in studs)
rows = [(158, 240, 268, 1.0), (180, 230, 274, 1.2), (215, 214, 280, 1.38), (255, 200, 292, 1.52), (300, 190, 318, 1.66), (345, 184, 352, 1.75), (385, 182, 372, 1.78), (430, 182, 410, 1.72), (500, 184, 414, 1.62), (610, 180, 404, 1.55), (700, 184, 393, 1.45),
        (800, 200, 378, 1.25), (900, 224, 355, .98), (1000, 250, 328, .68), (1060, 262, 314, .5), (1150, 274, 304, .36)]
CHEEK = [(410, 180), (432, 228), (470, 252), (508, 300), (470, 352), (440, 420), (340, 430), (340, 180)]
def scale(j, k):                         # the silver band: a row of scales that point back
    r = k if k >= 0 else -1 - k; q = (j - r) % 5; return r, q
def skin(x, y, z):
    px, py, ax = px_of(y), py_of(z), abs(x); j, k = math.floor(y / c), math.floor(z / c)
    if px > 372 and px < 402 and py > 285 and ax < 1.25: return "Mouth"
    if px < 445 and in_polygon((px, py), CHEEK) and py > 225 or px < 385 and py > line([(158, 0), (235, 0), (250, 222), (300, 232), (385, 236)], px): return "SilverDeep" if py > 330 or py > line([(r[0], r[2]) for r in rows], px) - 20 else "SilverLight" if px < 250 and py < 235 else "Silver"
    if in_polygon((px, py), CHEEK) and py > 225: return "SilverDeep" if py > 330 else "Silver"
    if 445 < px < 1085 and ax > .3:
        r, q = scale(j, k); tall = 2 if px < 880 else 1
        if r < tall or r == tall and px < 830 and q in (1, 2, 3): return "Seam" if q == 0 and px < 1000 else "SilverLight" if q == 1 else "Silver"
    return "Black" if py > 330 else "Slate" if py < line([(150, 205), (430, 205), (700, 206), (900, 246), (1060, 275), (1150, 300)], px) else "Dark"
body = hull([(Y(a), Z(b), Z(t), w) for a, t, b, w in rows], c, skin, power=2.5)
at = lambda b: (px_of((b[1] + .5) * c), py_of((b[2] + .5) * c))
for b in list(body):                     # the throat, seen through the open mouth
    if (b[0], b[1] + 1, b[2]) not in body and at(b)[0] > 260 and at(b)[0] < 450 and at(b)[1] > 275 and abs(b[0] + .5) * c < 1.3: body[b] = "Mouth"
# the roof of the mouth is dark, with a silver lip around it
for b in list(body):
    if (b[0], b[1], b[2] - 1) not in body and at(b)[0] < 385 and all((b[0] + d, b[1], b[2]) in body for d in (-1, 1)) and at(b)[0] > 185 and abs(b[0] + .5) * c < line([(r[0], r[3]) for r in rows], at(b)[0]) - .45: body[b] = "Mouth"
# glowing lights above and below the band
for n, px in enumerate((528, 610, 692, 774, 856, 931, 994)):
    j = math.floor(Y(px) / c)
    for up in (1, 0):
        k0 = math.floor(Z(line([(520, 228), (700, 230), (860, 247), (1000, 268)], px)) / c) if up else math.floor(Z(line([(520, 372), (700, 364), (860, 350), (1000, 326)], px)) / c)
        for q in (0, 1) if n < 5 else (0,):
            for r in (0, 1) if n < 4 else (0,):
                k = k0 - r if up else k0 + r; i = max((b[0] for b in body if b[1] == j - q and b[2] == k), default=None)
                if i is not None: body[i, j - q, k] = body[-1 - i, j - q, k] = "Glow"
HEAD, TAIL = 450, 1075
head = {b: v for b, v in body.items() if at(b)[0] < HEAD}; tail = {b: v for b, v in body.items() if at(b)[0] >= TAIL}; torso = {b: v for b, v in body.items() if b not in head and b not in tail}
# lower jaw: slopes down and forward from the corner of the mouth
low = [(183, 448, 474, .8), (215, 434, 472, 1.0), (260, 412, 464, 1.2), (310, 386, 446, 1.38), (360, 360, 430, 1.5), (410, 340, 412, 1.55), (440, 340, 400, 1.4)]
jaw = hull([(Y(a), Z(b), Z(t), w) for a, t, b, w in low], c, lambda x, y, z: "SilverDeep" if py_of(z) > line([(r[0], r[2]) for r in low], px_of(y)) - 24 else "Silver", power=3)
for b in list(jaw):
    if (b[0], b[1], b[2] + 1) not in jaw and abs(b[0] + .5) * c < line([(r[0], r[3]) for r in low], at(b)[0]) - .4 and at(b)[0] > 200: jaw[b] = "Mouth"
jaw = {b: v for b, v in jaw.items() if b not in body}
m.part("Head", (0, Y(HEAD), 0)); m.part("Jaw", (0, Y(400), Z(365))); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, Y(TAIL), Z(290)))
head.update({b: v for b, v in {**ball((1.3, Y(347), Z(243)), .95, c, "Slate", power=2.2), **ball((-1.3, Y(347), Z(243)), .95, c, "Slate", power=2.2)}.items() if b not in head})
EYE_GLOW = [". . . S S S S S . . .", ". S S I I I I I S S .", ". S I I I I I I I S .", "S I I H C C H I I I S", "S I H C W W C H I I S", "S I H C W W C H I I S", "S I H C W W C H I I S", "S I I H C C H I I I S", ". S I I I I I I I S .", ". S S I I I I I S S .", ". . . S S S S S . . ."]
class Deep:                               # makes the eye plates thicker, so they sit in the head like a ball
    def grid(self, part, plate, scale, f): m.grid(part, {**{(i, j, k - q): "Slate" for i, j, k in plate for q in range(6)}, **plate}, scale, f)
eyes(Deep(), "Head", head, c, at=(1.9, Y(343), Z(243)), out=(.82, .56, .1), size=1.9, pattern=EYE_GLOW, colors={"S": "Slate", "H": "Fang", "C": "Fang", "W": "Ice"}, skin="Slate")
m.grid("Head", head, s); m.grid("Jaw", jaw, s); m.grid("Torso", torso, s); m.grid("Tail", tail, s)

# two huge fangs in front of the jaw, made of half-size blocks so they curve and taper
e = c / 2
fang = tube([(.95, Y(184), Z(284), .4), (1.02, Y(158), Z(298), .4), (1.1, Y(134), Z(335), .37), (1.08, Y(130), Z(380), .29), (1.0, Y(136), Z(418), .2), (.92, Y(147), Z(450), .1)], e, lambda x, y, z: "FangLight" if y > Y(line([(262, 172), (290, 150), (335, 130), (380, 124), (450, 141)], py_of(z))) else "Fang")
m.grid("Head", fang, (e, e, e)); m.grid("Head", mirrored(fang), (e, e, e))
def tooth(part, x, px, py, up, tall, color):       # square steps down to a point
    for k in range(4):
        w = (.4, .3, .2, .1)[k] * (.7 + .3 * tall); h = tall / 4
        for q in (1, -1): m.grid(part, {(0, 0, 0): color}, (w, w, h + .02), Matrix.Translation((q * x - w / 2, Y(px) - w / 2, Z(py) + up * (k * h - .12))) @ Matrix.Diagonal((1, 1, up, 1)))
wide = lambda table, px: line([(r[0], r[3]) for r in table], px)
for px, tall, color in ((206, .8, "Fang"), (240, .5, "Dark"), (268, .6, "Tooth"), (296, .5, "Dark"), (324, .5, "Tooth")): tooth("Head", wide(rows, px) - .3, px, line([(r[0], r[2]) for r in rows], px) - 6, -1, tall, color)
for px, tall, color in ((196, 1.05, "Fang"), (230, .55, "Dark"), (258, .65, "Tooth"), (286, .5, "Dark"), (314, .6, "Tooth")): tooth("Jaw", wide(low, px) - .28, px, line([(r[0], r[1]) for r in low], px) + 6, 1, tall, color)

# fins: dark edges, blue skin and glowing streaks
def streaks(*lines, flip=lambda a, b: (px_of(a), py_of(b)), near=14, far=28):
    def color(a, b):
        p = Vector(flip(a, b)); d = 99
        for q in lines: u, v = Vector(q[:2]), Vector(q[2:]); t = min(1, max(0, (p - u).dot(v - u) / (v - u).length_squared)); d = min(d, (p - u - (v - u) * t).length)
        return "Glow" if d < near else "Blue" if d < far else "Fin"
    return color
def fin(name, pivot, poly, color): m.part(name, pivot); m.grid(name, upright(poly, c, color), s)
fin("DorsalFin", (0, Y(735), Z(190)), P((602, 188), (680, 78), (762, 45), (842, 22), (826, 95), (866, 108), (850, 150), (876, 180), (858, 222), (700, 222)), streaks((672, 168, 724, 88), (758, 178, 816, 74)))
fin("AnalFin", (0, Y(845), Z(355)), P((780, 370), (830, 430), (880, 486), (886, 436), (916, 405), (895, 345), (800, 345)), streaks((826, 388, 868, 452)))
m.grid("Tail", {b: v for b, v in upright(P((1062, 262), (1108, 190), (1180, 158), (1264, 130), (1235, 200), (1190, 268), (1150, 290), (1200, 322), (1225, 375), (1256, 434), (1170, 408), (1098, 382), (1062, 322)), c, streaks((1122, 240, 1218, 170), (1122, 330, 1214, 398))).items() if b not in tail}, s)
side = flat([(0, -.45), (0, .45), (1.4, 1.05), (3.2, 1.6), (5.3, -.35), (3.8, -.75), (2.4, -1.2), (1.1, -.9)], c, streaks((1.2, .52, 3.4, .52), (1.2, -.5, 4.2, -.5), flip=lambda a, b: (a, b), near=.18, far=.4))
both_sides(m, "Fin", (1.35, Y(462), Z(372)), side, (c, c, .2), frame((1.25, Y(450), Z(368)), (.66, -.62, -.42), (.1, -.25, 1)))
