"""Pip, a purple and yellow sea slug with a wavy cream skirt and a white plume of gills. Sheet 01-Coral-Reef-0m/01-03.png, row 1."""
KIND = "Slug"
m = StudModel("Pip", [("Yellow", "FFD91C", True), ("YellowDeep", "F2C200", True), ("Purple", "C67BEB", True), ("Blush", "E88BD6", True),
    ("Cream", "FEEBD3", True), ("CreamDeep", "F3D9B8", True), ("Spot", "FFE45C", True), ("Plume", "FFF7F0", True), ("PlumeDeep", "EBDDD6", True),
    ("Cheek", "FF7096", True), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .2; s = (c, c, c); S = 57; fine = .15; f = (fine, fine, fine)      # small parts use finer blocks
Y = lambda px: (367 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (300 - py) / S

def row(*points):                        # a smooth line along the body through (side view pixel, value) points
    pts = sorted((Y(a), v) for a, v in points)
    def at(y):
        if y <= pts[0][0]: return pts[0][1]
        for (a, p), (b, q) in zip(pts, pts[1:]):
            if y <= b: t = (y - a) / (b - a); t = t * t * (3 - 2 * t); return p + (q - p) * t
        return pts[-1][1]
    return at

# the yellow foot, wide and flat
foot = hull([(Y(a), Z(b), Z(t), w) for a, t, b, w in [(180, 298, 330, .45), (190, 285, 340, .8), (206, 270, 350, 1.12), (232, 255, 356, 1.45), (268, 250, 361, 1.68), (330, 250, 368, 1.75), (400, 255, 369, 1.7), (460, 265, 362, 1.4), (505, 280, 350, .95), (535, 295, 332, .45)]],
            c, lambda x, y, z: "YellowDeep" if z < Z(358) else "Yellow", 3)
# the purple back: top line, skirt hem height and half width along the body
top = row((186, Z(285)), (200, Z(256)), (225, Z(233)), (265, Z(220)), (320, Z(216)), (380, Z(220)), (430, Z(238)), (480, Z(262)), (520, Z(280)), (556, Z(288)))
hem = row((186, Z(292)), (240, Z(292)), (272, Z(300)), (308, Z(330)), (366, Z(292)), (426, Z(334)), (490, Z(294)), (530, Z(312)), (556, Z(296)))
wide = row((184, .35), (195, .8), (210, 1.12), (235, 1.45), (268, 1.68), (280, 1.85), (308, 2.35), (366, 1.8), (426, 2.25), (485, 1.45), (520, 1.35), (545, .75), (556, .4))
SKIRT = Y(284)                            # the skirt starts behind the cheeks
def height(x, y): return hem(y) + (top(y) - hem(y)) * (1 - min(1, abs(x) / wide(y)) ** 2.4) ** (.6 if y > SKIRT else .88)
SPOTS = [(0, .4, .5, .6), (1.2, .2, .32, .42), (1.4, 1., .25, .25), (1.4, -.8, .3, .32), (0, 1.6, .3, .25), (0, -2.4, .42, .42)]      # x, y, half width, half length
def back(x, y, z):
    edge = wide(y) - abs(x)
    if y < SKIRT and (edge < .34 or y < Y(543) or z < hem(y) + .1): return "CreamDeep" if z < hem(y) - .1 else "Cream"
    for a, b, rx, ry in SPOTS:
        if ((abs(x) - a) / rx) ** 2 + ((y - b) / ry) ** 2 + ((z - height(a, b)) / .9) ** 2 < 1: return "Spot"
    if y > SKIRT and z < Z(281): return "Blush"
    return "Purple"
mantle = solid(lambda x, y, z: abs(x) < wide(y) and hem(y) - (.3 if y < SKIRT else 0) < z < max(height(x, y), hem(y) + .1), (-2.6, Y(556), -1), (2.6, Y(184), 2), c, back)
body = {**foot, **mantle}
for b in body:                            # round pink cheeks
    x, y, z = [(q + .5) * c for q in b]
    if (y - Y(268)) ** 2 + (z - Z(306)) ** 2 < .33 ** 2 and abs(x) > 1.1: body[b] = "Cheek"

NECK, TAIL, SIDE = 8, round(Y(462) / c), 7   # block numbers where the head, the tail and the loose skirt begin
head = {b: v for b, v in body.items() if b[1] >= NECK}; tail = {b: v for b, v in body.items() if b[1] < TAIL}
loose = {b: v for b, v in mantle.items() if TAIL <= b[1] < NECK and b[0] >= SIDE and b not in foot}
torso = {b: v for b, v in body.items() if TAIL <= b[1] < NECK and b not in loose and (-1 - b[0], b[1], b[2]) not in loose}
m.part("Head", (0, NECK * c, Z(300))); m.part("Torso", (0, 0, Z(300))); m.part("Tail", (0, TAIL * c, Z(300)))
eyes(m, "Head", head, c, at=(1.08, Y(214), Z(270)), out=(.7, .7, .12), size=1.05)
for plate, _, _ in m.parts["Head"][1]:    # the backs of the eye plates take the skin color, so no thick white edge shows
    for b in plate:
        if b[2] < 0: plate[b] = "Purple" if b[1] > 2 else "Yellow"
mouth(m, "Head", head, c, z=Z(302))
m.grid("Head", head, s); m.grid("Torso", torso, s); m.grid("Tail", tail, s)
m.part("RightFrill", (SIDE * c, 0, Z(305))); m.grid("RightFrill", loose, s)
m.part("LeftFrill", (-SIDE * c, 0, Z(305))); m.grid("LeftFrill", mirrored(loose), s)

# feelers: yellow stalks with fat purple tips
stalk = tube([(.62, Y(262), Z(236), .27), (.78, Y(272), Z(190), .26), (.9, Y(282), Z(172), .37), (1.08, Y(298), Z(141), .33)], fine, lambda x, y, z: "Purple" if z > Z(184) else "Yellow")
m.part("RightFeeler", (.62, Y(262), Z(230))); m.grid("RightFeeler", stalk, f)
m.part("LeftFeeler", (-.62, Y(262), Z(230))); m.grid("LeftFeeler", mirrored(stalk), f)

# gills: a feathery fan of plumes, two rows deep
gills = {}; base = Vector((0, Y(430), Z(240)))
for x, y, z in [(0, .3, 1.75), (0, -1.0, 1.6), (0, -1.75, .75), (.75, .75, 1.35), (1.05, -.35, 1.45), (1.05, -1.3, 1.0), (1.6, .3, .7)]:
    for q in (x, -x) if x else (0,):
        tip = base + Vector((q, y, z)); mid = base + Vector((q * .5, y * .45, z * .6))
        gills.update(tube([(*base, .16), (*mid, .17), (*tip, .22)], fine, lambda a, b, d: "PlumeDeep" if (Vector((a, b, d)) - base).length < .8 else "Plume"))
m.part("Gills", base); m.grid("Gills", gills, f)
