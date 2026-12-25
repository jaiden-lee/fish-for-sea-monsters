"""Pickle, a long green wrasse with a purple zigzag and big pink lips. Sheet 02-Kelp-Forest-50m/10-12.png, row 3."""
KIND = "Fish"
m = StudModel("Pickle", [("Green", "9FD414", True), ("Lime", "EEF21A", True), ("Moss", "6FA80C", True), ("Cream", "FDE7B3", True), ("CreamDeep", "F0D08E", True),
    ("Purple", "7027A8", True), ("Violet", "B446D8", True), ("Lips", "FF7F92", True), ("LipsDeep", "E85F78", True), ("Throat", "5A1230", False), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .22; s = (c, c, c); S = 52
Y = lambda px: (350 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (880 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]

# body: (pixel along the side view, top, bottom, half width in pixels)
rows = [(168, 850, 916, 34), (174, 838, 922, 42), (195, 818, 932, 54), (225, 804, 943, 64), (265, 797, 952, 69), (320, 795, 958, 69), (380, 798, 956, 63), (430, 808, 946, 52), (475, 826, 926, 38), (515, 846, 908, 24)]
SPOTS = [(279, 821), (326, 817), (370, 818), (412, 827)]
def skin(x, y, z):
    px, py = 350 - y * S, 880 - z * S; j, k = math.floor(y / c), math.floor(z / c)
    if px > 262 and abs(x) > .3:
        zig = k - (abs((j + 1) % 6 - 3) - 2)                    # a 6-block zigzag, 3 blocks high
        if zig in (0, 1, 2): return "Purple"
        if zig in (-1, 3): return "Lime"
    if 835 < py < 930 and abs(x) > .7 and abs(px - 256 + ((py - 885) / 14) ** 2 * 1.2) < 6: return "Moss"
    if any(abs(px - a) < 12 and abs(py - b) < 6 for a, b in SPOTS) and abs(x) > .3: return "Cream"
    if 222 < px < 238 and py < 835 and abs(x) < .3: return "Cream"
    return "Cream" if py > 906 + 10 * min(1, max(0, (px - 170) / 100)) else "Green"
body = hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in rows], c, skin, power=2.4)
cut = Y(256); head = {b: v for b, v in body.items() if (b[1] + .5) * c > cut}; torso = {b: v for b, v in body.items() if b not in head}
m.part("Head", (0, cut, 0)); m.part("Torso", (0, 0, 0))
eyes(m, "Head", head, c, at=(1.0, Y(211), Z(855)), out=(.91, .4, .1), size=1.15)
m.grid("Head", head, s); m.grid("Torso", torso, s)

# lips: a fat puckered ring of smaller blocks around a dark mouth
l = .13; ly, lz = Y(160), Z(885)
def lips(x, y, z):
    r = math.hypot(x, z - lz); return (r - .36) ** 2 + ((y - ly) * .72) ** 2 < .245 ** 2 or (r < .36 and ly - .6 < y < ly + .1) or (r < .56 and ly - .6 < y < ly)
def pink(x, y, z):
    r = math.hypot(x, z - lz); return "Throat" if r < .22 else "LipsDeep" if r < .29 or y < ly - .12 else "Lips"
m.grid("Head", solid(lips, (-.8, ly - .7, lz - .8), (.8, ly + .5, lz + .8), l, pink), (l, l, l))

def fin(name, pivot, poly, color, half=1): m.part(name, pivot); m.grid(name, upright(poly, c, color, half), s)
fin("Tail", (0, Y(504), Z(878)), P((490, 866), (512, 846), (540, 814), (572, 794), (592, 797), (600, 830), (600, 915), (594, 945), (576, 950), (545, 930), (512, 908), (490, 892)), rays((Y(470), Z(878)), 11, "Violet", "Purple"))
fin("DorsalFin", (0, Y(370), Z(806)), P((240, 812), (252, 782), (280, 760), (320, 745), (375, 740), (430, 750), (475, 776), (502, 806), (490, 838), (440, 830), (380, 815)), rays((Y(230), Z(960)), 7, "Violet", "Purple"), 2)
fin("AnalFin", (0, Y(430), Z(935)), P((376, 940), (396, 962), (425, 980), (462, 974), (486, 950), (488, 912), (430, 925)), rays((Y(380), Z(900)), 13, "Violet", "Purple"))

ray = rays((-.5, 0), 14, "Violet", "Purple")
side = flat([(0, -.3), (0, .3), (.45, .72), (1.0, .98), (1.5, .86), (1.8, .45), (1.84, -.2), (1.6, -.72), (1.1, -.98), (.5, -.72)], c, ray)
both_sides(m, "Fin", (1.1, Y(275), Z(902)), side, (c, c, .16), frame((.98, Y(273), Z(902)), (.86, -.5, -.06), (-.1, -.1, 1)))
belly = flat([(0, -.3), (0, .3), (.55, .42), (1.05, .36), (1.25, 0), (1.0, -.36), (.5, -.42)], c, ray)
both_sides(m, "Pelvic", (.4, Y(265), Z(940)), belly, (c, c, .16), frame((.4, Y(262), Z(940)), (.32, -.5, -.85), (0, 1, -.5)))
