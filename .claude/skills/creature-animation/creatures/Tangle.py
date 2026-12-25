"""Tangle, a striped bass with a back fin of kelp leaves. Sheet 02-Kelp-Forest-50m/13-15.png, row 3."""
KIND = "Fish"
m = StudModel("Tangle", [("Green", "81962A", True), ("Dark", "626420", True), ("Cream", "FEE6B4", True), ("CreamDeep", "F0D295", True),
    ("Lime", "BFC40A", True), ("LimeDeep", "939F16", True), ("Vein", "EDED5E", True), ("GreenDeep", "687C1E", True),
    ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Mouth", "4A1218", False), ("Tongue", "FF6F8E", False), ("Lid", "81962A", False)], OUT)
c = .25; s = (c, c, c); S = 50
Y = lambda px: (353 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (885 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]

# body: (pixel along the side view, top, bottom, half width in pixels)
rows = [(116, 866, 918, 26), (128, 858, 928, 38), (145, 845, 938, 49), (172, 829, 948, 60), (200, 817, 955, 67), (230, 809, 960, 72), (265, 805, 962, 74), (310, 805, 962, 73), (355, 811, 957, 67),
        (400, 823, 946, 54), (440, 840, 931, 40), (470, 854, 923, 29), (490, 859, 921, 23), (515, 861, 922, 18)]
line = lambda pts, v: next((a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:]) if a[0] <= v <= b[0]), pts[0][1] if v < pts[0][0] else pts[-1][1])
FACE = [(116, 868), (150, 876), (175, 888), (198, 902), (215, 892), (232, 872), (262, 872)]             # green above, cream below
BANDS = [[(800, 264), (842, 264), (843, 277), (930, 277)], [(800, 290), (842, 290), (843, 302), (930, 302)],      # edges of the pale stripes, by height
         [(800, 339), (842, 339), (843, 352), (950, 352)], [(815, 365), (854, 365), (855, 377), (935, 377)],
         [(825, 402), (867, 402), (868, 415), (925, 415)], [(835, 427), (867, 427), (868, 440), (920, 440)]]
DOTS = [(465, 882, 10), (496, 884, 8), (467, 909, 10), (404, 909, 10)]
def skin(x, y, z):
    px, py = 353 - y * S, 885 - z * S
    if px < line([(805, 226), (842, 252), (960, 252)], py):
        if abs(px - line([(845, 230), (865, 240), (900, 240), (922, 228)], py)) < 6.4 and 848 < py < 925 and abs(x) > .4: return "Dark"        # gill
        return "Green" if py < line(FACE, px) else "Cream"
    if any((px - a) ** 2 + (py - b) ** 2 < r * r for a, b, r in DOTS): return "Cream"
    if py > line([(250, 936), (290, 950), (345, 950), (380, 935), (440, 917), (515, 928)], px): return "Cream" if px < 480 else "Dark"
    e = [line(b, py) for b in BANDS]; return "Cream" if any(a <= px < b for a, b in zip(e[::2], e[1::2])) else "Dark"
body = hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in rows], c, skin, power=2.35)
head = {b: v for b, v in body.items() if (b[1] + .5) * c > 1.9}; torso = {b: v for b, v in body.items() if b not in head}

class Catch:                                                                           # collects the two eye plates and backs them with skin instead of white
    def __init__(self, lid): self.lid, self.plates = lid, []
    def grid(self, part, plate, scale, f): self.plates.append(({**{(i, j, k - 4): self.lid for i, j, k in plate}, **{b: v if b[2] > -2 else self.lid for b, v in plate.items()}}, scale, f))
# an open, smiling mouth cut into the snout, dark inside, with a tongue
m.part("Head", (0, 1.9, .3)); m.part("Torso", (0, 0, .2))
k = Catch("Lid"); eyes(k, "", head, c, at=(1.1, 3.0, .45), out=(.92, .34, .2), size=1.1)
for q in k.plates: m.grid("Head", *q)
for b in list(head):
    y, k = (b[1] + .5) * c, b[2]
    if k in (-2, -1) and y > (4.0 if k == -1 else 4.25): del head[b]
    elif k in (-2, -1) and y > (3.75 if k == -1 else 4.0): head[b] = "Mouth"
m.grid("Head", {(i, j, 0): "Tongue" for i in range(-3, 3) for j in range(3) if not (j == 2 and i in (-3, 2))}, (.15, .13, .2), Matrix.Translation((0, 4.15, -.52)))
m.grid("Head", head, s); m.grid("Torso", torso, s)


def leaf(poly, base, tip):
    """A leaf with a bright middle vein, one light and one shaded half, and a darker foot."""
    a, b = Vector(P(base)[0]), Vector(P(tip)[0]); d = (b - a).normalized(); n = Vector((-d.y, d.x)); size = (b - a).length
    def color(y, z):
        q = Vector((y, z)) - a; u, v = q.dot(d), q.dot(n)
        if abs(v) < .13: return "Vein"
        return "LimeDeep" if v < 0 or u < size * .22 else "Lime"
    return upright(P(*poly), c, color)
m.part("DorsalFin", (0, Y(345), Z(822)))
fins = {}
for l in [leaf([(224, 822), (232, 785), (245, 763), (262, 752), (286, 743), (282, 765), (284, 790), (278, 822)], (246, 815), (284, 746)),
          leaf([(286, 822), (290, 775), (310, 748), (335, 731), (378, 713), (373, 745), (370, 775), (356, 797), (350, 822)], (292, 812), (376, 717)),
          leaf([(355, 830), (373, 782), (390, 764), (405, 758), (430, 761), (466, 754), (452, 780), (440, 802), (418, 822), (408, 836)], (362, 815), (463, 757))]: fins = {**l, **fins}
fins = {**upright(P((232, 826), (240, 793), (360, 793), (380, 826)), c, "LimeDeep"), **fins}          # joins the leaves at the foot
m.grid("DorsalFin", fins, s)
m.part("BackFin", (0, Y(450), Z(846))); m.grid("BackFin", leaf([(420, 842), (440, 812), (460, 802), (502, 799), (496, 822), (482, 842), (466, 862), (440, 862)], (424, 840), (499, 802)), s)
m.part("Tail", (0, Y(505), Z(890))); m.grid("Tail", upright(P((492, 866), (512, 850), (545, 826), (582, 812), (590, 835), (578, 890), (590, 932), (586, 967), (562, 961), (530, 940), (492, 916)), c, rays((Y(470), Z(890)), 11, "Green", "GreenDeep")), s)
m.part("AnalFin", (0, Y(415), Z(942))); m.grid("AnalFin", upright(P((370, 945), (388, 975), (415, 989), (452, 992), (456, 970), (468, 945), (455, 922)), c, rays((Y(375), Z(925)), 12, "Lime", "LimeDeep")), s)

side = flat([(0, -.26), (0, .26), (.5, .5), (1.0, .77), (1.5, .77), (1.76, .52), (2.01, .27), (2.01, -.27), (1.76, -.52), (1.5, -.77), (1.0, -.77), (.5, -.5)], c, rays((-.5, 0), 11, "Lime", "LimeDeep"))
both_sides(m, "Fin", (1.3, 1.65, -.4), side, (c, c, .15), frame((1.2, 1.7, -.4), (.74, -.65, -.16), (-.1, -.25, 1)))
belly = flat([(0, -.26), (0, .26), (.5, .52), (1.0, .52), (1.26, .26), (1.51, 0), (1.26, -.26), (1.0, -.52), (.5, -.52)], c, rays((-.4, 0), 14, "Lime", "LimeDeep"))
both_sides(m, "Pelvic", (.55, 2.0, -1.35), belly, (c, c, .15), frame((.5, 2.0, -1.25), (.35, -.55, -.85), (0, 1, -.5)))
