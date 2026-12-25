"""Whisker, a spotted bamboo shark with striped fins and barbels. Sheet 02-Kelp-Forest-50m/16-18.png, row 1."""
KIND = "Fish"
m = StudModel("Whisker", [("Brown", "AB6440", True), ("Spot", "5C2B1A", True), ("Fin", "7F4328", True), ("FinDeep", "713A22", True), ("Tan", "D08A45", True), ("TanDeep", "C27C3A", True),
    ("Cream", "FBE3A6", True), ("CreamDeep", "EBCB86", True), ("Band", "F4C878", True), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .22; s = (c, c, c); S = 122
Y = lambda px: (600 - px) / S            # pixels of the side view at 2x, with the row's top left corner at (0, 110) on the sheet
Z = lambda py: (320 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
def above(a, b):                          # is (y, z) above the line through two pixels? a is the one nearer the nose
    (y0, z0), (y1, z1) = P(a, b); return lambda y, z: z > z0 + (z1 - z0) * (y - y0) / (y1 - y0)

# body: (pixel along the side view, top, bottom, half width in studs)
rows = [(140, 318, 368, .55), (166, 296, 396, .8), (200, 268, 412, 1.0), (240, 244, 424, 1.16), (300, 215, 438, 1.28), (400, 192, 454, 1.36), (500, 185, 458, 1.34), (600, 195, 448, 1.2),
        (700, 222, 432, 1.0), (800, 252, 405, .75), (900, 276, 384, .52), (980, 285, 378, .38), (1050, 285, 378, .26)]
def at(px, n): return next(a[n] + (b[n] - a[n]) * (px - a[0]) / (b[0] - a[0]) for a, b in zip(rows, rows[1:]) if px <= b[0] + 40)
def spot(px, py, r):                      # a round spot on the skin, from its place in the side view
    mid, tall = (at(px, 1) + at(px, 2)) / 2, (at(px, 2) - at(px, 1)) / 2
    return Vector((at(px, 3) * max(0, 1 - abs((py - mid) / tall) ** 2.6) ** (1 / 2.6), Y(px), Z(py))), r
SPOTS = [spot(*p) for p in [(535, 222, .33), (650, 262, .33), (735, 312, .36), (440, 238, .3), (350, 238, .25), (262, 262, .22), (592, 322, .27), (655, 376, .24), (812, 288, .24), (822, 362, .22), (900, 322, .24)]]
SPOTS += [(Vector((x, Y(px), Z(at(px, 1)))), r) for x, px, r in [(0, 212, .26), (0, 300, .26), (0, 395, .32), (.42, 470, .26), (0, 765, .24)]]
GILL = {(math.floor(Y(px) / c), k) for px in (425, 478, 531) for k in range(-3, 1)}
def skin(x, y, z):
    px = 600 - y * S; i, j, k = (math.floor(v / c) for v in (abs(x), y, z)); side = abs(x) > .55 * at(px, 3)
    if side and (j, k) in GILL: return "Spot"
    if any((Vector((abs(x), y, z)) - q).length < r for q, r in SPOTS): return "Spot"
    line = .02 + .16 * min(1, max(0, (px - 140) / 260))
    return "CreamDeep" if z < -.72 - .1 * (px < 260) + max(0, (px - 600) / 900) else "Cream" if z < line else "Tan" if z < line + c * 1.2 else "Brown"
body = hull([(Y(a), Z(b), Z(t), w) for a, t, b, w in rows], c, skin)
HEAD = Y(395)
head = {b: v for b, v in body.items() if (b[1] + .5) * c > HEAD}; torso = {b: v for b, v in body.items() if b not in head}
m.part("Head", (0, HEAD, .1)); m.part("Torso", (0, 0, .1))
eyes(m, "Head", head, c, at=(1.1, Y(300), Z(296)), out=(.95, .3, .1), size=1.12)
mouth(m, "Head", head, c, z=Z(352), pattern=SMILE, size=.12)
m.grid("Head", head, s); m.grid("Torso", torso, s)

# fins: dark brown with one pale band
def banded(low, high, origin):
    over, under, ray = above(*low), above(*high), rays(origin, 12, "Fin", "FinDeep")
    return lambda y, z: "Band" if over(y, z) and not under(y, z) else ray(y, z)
def fin(name, pivot, poly, color): m.part(name, pivot); m.grid(name, upright(poly, c, color), s)
fin("DorsalFin", (0, Y(650), Z(215)), P((548, 200), (590, 150), (650, 92), (700, 68), (745, 66), (764, 105), (752, 190), (735, 255), (650, 235)), banded(((604, 128), (742, 192)), ((628, 86), (755, 146)), (Y(650), Z(300))))
fin("BackFin", (0, Y(870), Z(278)), P((795, 280), (830, 222), (870, 185), (905, 166), (940, 170), (950, 205), (938, 300)), banded(((830, 225), (940, 268)), ((848, 186), (945, 224)), (Y(870), Z(340))))
def tail(y, z):
    px, py = 600 - y * S, 320 - z * S
    if px < 1050 - abs(py - 325) * .12: return "Tan"
    if py < 318 and 0 < px - (1062 + (py - 215) * .34) < 46: return "Band"
    return rays((Y(960), Z(325)), 12, "Fin", "FinDeep")(y, z)
fin("Tail", (0, Y(985), Z(330)), P((975, 290), (1015, 268), (1080, 190), (1160, 146), (1184, 160), (1178, 235), (1142, 318), (1144, 375), (1122, 456), (1092, 450), (1040, 412), (1000, 385), (975, 376)), tail)

# side fins: orange outside with a brown base, and banded like the back fins inside
def paddle(poly, base, band, scale=c):
    cells = flat(poly, scale, "Tan")
    for i, j, k in cells:
        a, b = (i + .5) * scale, (j + .5) * scale; ray = int(math.degrees(math.atan2(b, a + .6)) // 13) % 2 * "Deep"
        cells[i, j, k] = "Fin" + ray if a < base else "Tan" + ray if k < 0 or (i, j, -1) not in cells else "Band" if a < base + band else "Fin" + ray
    return cells
side = paddle([(0, -.3), (0, .3), (.7, .62), (1.5, .72), (2.1, .5), (2.3, .1), (2.15, -.35), (1.6, -.7), (.8, -.6)], .95, .5)
both_sides(m, "Fin", (1.05, Y(500), -.55), side, (c, c, .16), frame((.95, Y(500) + .1, -.5), (.74, -.55, -.42), (0, .35, 1)))
rear = paddle([(0, -.3), (0, .3), (.5, .45), (1.0, .42), (1.2, .1), (1.1, -.3), (.6, -.45)], .5, 0); rear = {b: "Tan" if v.startswith("Fin") and b[0] * c > .45 else v for b, v in rear.items()}
m.part("AnalFin", (0, Y(850), -.42)); f = frame((.3, Y(845), -.4), (.55, -.35, -.75), (0, 1, -.4))
for g in (f, MIRROR @ f): m.grid("AnalFin", rear, (c, c, .16), g)

# barbels hang from the lip
b = .2; barbel = {(i, round(Y(172) / b) - j, round(Z(385) / b) - k): "Cream" for i, j, k in [(2, 0, 0), (2, 0, 1), (2, 0, 2), (3, 0, 2), (3, 0, 3), (3, 0, 4)]}
m.part("RightWhisker", (.5, Y(178), Z(395))); m.grid("RightWhisker", barbel, (b, b, b))
m.part("LeftWhisker", (-.5, Y(178), Z(395))); m.grid("LeftWhisker", mirrored(barbel), (b, b, b))
