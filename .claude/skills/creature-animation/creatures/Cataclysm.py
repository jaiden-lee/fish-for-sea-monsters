"""Cataclysm, a purple armored megalodon with six yellow eyes, golden teeth and pink lightning. Sheet 08-Unknown-5000m/64-66.png, row 3."""
KIND = "Fish"
m = StudModel("Cataclysm", [("Purple", "6E2FA0", True), ("PurpleLight", "8A41C4", True), ("PurpleDeep", "552480", True), ("Violet", "3C1760", True), ("Lilac", "B98FCB", True), ("LilacDeep", "9A6FB0", True), ("Pink", "FA2CC4", True), ("Gold", "FFB820", True), ("GoldDeep", "E2920C", True),
    ("Tooth", "FFBE2C", False), ("ToothTip", "FFDA6A", False), ("Maw", "250A1C", False), ("Socket", "1D0830", False), ("Yellow", "FFD400", False), ("Pale", "FFF68C", False), ("Amber", "F58A00", False)], OUT)
c = 1.; s = (c, c, c); S = 15; e = .66; es = (e, e, e)       # the fins use half-size blocks, so the lightning stays sharp
Y = lambda px: (345 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (880 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
def on(table, v):                         # read a value between two entries of a table
    return next((b + (d - b) * (v - a) / (f - a) for (a, b), (f, d) in zip(table, table[1:]) if a <= v <= f), table[0][1] if v < table[0][0] else table[-1][1])

# ---- body, in sheet pixels along the side view
TOP = [(50, 851), (64, 850), (66, 836), (94, 834), (100, 820), (135, 812), (175, 804), (215, 802), (300, 797), (356, 802), (401, 814), (454, 830), (502, 845), (552, 856)]
LOW = [(50, 872), (62, 886), (72, 887), (78, 1004), (92, 1012), (114, 1020), (140, 1008), (196, 988), (240, 968), (300, 957), (380, 934), (446, 911), (520, 893), (552, 888)]
WIDE = [(50, 18), (72, 33), (90, 42), (130, 62), (165, 76), (205, 88), (240, 90), (300, 86), (360, 78), (400, 68), (452, 50), (500, 34), (552, 20)]
ROOF = [(72, 888), (105, 882), (150, 880), (185, 892), (218, 922)]; FLOOR = [(72, 980), (110, 976), (140, 968), (170, 954), (218, 922)]; BACK = 160      # the open mouth, and its throat wall
LIP = [(50, 868), (75, 868), (100, 862), (130, 864), (165, 876), (195, 884), (225, 906), (242, 902), (254, 884), (272, 870), (322, 870), (343, 890), (332, 920)]
BELLY = [(343, 912), (388, 902), (430, 878), (434, 898), (484, 876), (488, 890), (530, 878)]
PLATES = [262, 326, 392, 446, 494, 538]                            # the back edge of each armor plate
def plate(px, py):
    """Which plate, and how many blocks a point is in front of its back edge. The edges slant forward toward the belly."""
    q = px + (py - 800) * .16; n = next((i for i, v in enumerate(PLATES) if q < v), None); return n, (PLATES[n] - q) / S if n is not None else 9, (q - PLATES[n - 1]) / S if n else 9
def reach(px, py, more=0):
    """Half the width of the body at a point of the side view, in pixels. more: how far a plate stands out."""
    top, low, w = on(TOP, px) - more, on(LOW, px), on(WIDE, px) + more; h = (low - top) / 2; t = abs(py - top - h) / h
    return w * (1 - t ** 2.5) ** (1 / 2.5) if t < 1 else -1
def inside(x, y, z):
    px, py = 345 - y * S, 880 - z * S; n, before, after = plate(px, py); lift = 11 if before < 2 and py < min(on(BELLY, px), on(LIP, px) if px < 343 else 999) and px > 200 else 0
    return reach(px, py, lift) > abs(x) * S
def skin(x, y, z):
    px, py, a = 345 - y * S, 880 - z * S, abs(x) * S
    if px < 218 and on(ROOF, px) < py < on(FLOOR, px): return "Maw" if px > BACK and a < on(WIDE, px) - 8 else None
    if BACK - 16 < px < 222 and on(ROOF, px) - 16 < py < on(FLOOR, px) + 16 and a < on(WIDE, px) - 20: return "Maw"
    if px < 345 and py > on(LIP, px):
        return "LilacDeep" if py > on([(80, 1004), (114, 1004), (240, 954), (345, 936)], px) else "Lilac"
    if px >= 330 and py > on(BELLY, px): return "Lilac" if py < on(LOW, px) - 14 else "LilacDeep"
    n, before, after = plate(px, py)
    if before < 1.05: return "PurpleLight"
    if after < 1.05 and n: return "Violet"
    return "Purple" if py < on([(50, 850), (130, 850), (300, 838), (400, 846), (552, 868)], px) else "PurpleDeep"
body = solid(inside, (-8, Y(552), Z(1006)), (8, Y(48), Z(780)), c, skin)
at = lambda b: (345 - (b[1] + .5) * c * S, 880 - (b[2] + .5) * c * S, abs(b[0] + .5) * c * S)
jaw = {b: v for b, v in body.items() if at(b)[0] < 238 and at(b)[1] > (on(FLOOR, at(b)[0]) if at(b)[0] < 218 else 922) and v != "Maw"}
for b in list(jaw):                       # hollow the jaw behind its lip
    px, py, a = at(b)
    if 100 < px < 214 and a < reach(px, py) - 24:
        if py < on(FLOOR, px) + 15: del jaw[b]
        elif py < on(FLOOR, px) + 31 and py < on(LOW, px) - 14: jaw[b] = "Maw"
head = {b: v for b, v in body.items() if b not in jaw and at(b)[0] < 262}; torso = {b: v for b, v in body.items() if b not in head and b not in jaw}
m.part("Head", (0, Y(255), Z(872))); m.part("Jaw", (0, Y(218), Z(922))); m.part("Torso", (0, 0, Z(872)))

# ---- three angry eyes on each side
EYE6 = [". . . . . K K .", ". . . K K Y Y K", ". K K Y P P Y K", "K Y Y P P Y O K", "K O Y Y Y O K .", ". K K K K K . ."]
class Deep:                               # makes the eye plates one thick layer, so they sink into the head
    def grid(self, part, plate, scale, f): m.grid(part, {(i, j, -1): v for (i, j, k), v in plate.items() if k == 0}, (scale[0], scale[1], 1.1), f @ Matrix.Translation((0, 0, .15)))
def eye(px, py, out, size):
    eyes(Deep(), "Head", head, c, at=(reach(px, py) / S, Y(px), Z(py)), out=out, size=size, pattern=[" ".join(r.split()[::-1]) for r in EYE6], colors={"K": "Socket", "Y": "Yellow", "P": "Pale", "O": "Amber"}, skin="Socket")
eye(150, 842, (.9, .4, .25), 2.3); eye(206, 836, (.94, .22, .3), 2.5); eye(186, 866, (.93, .35, .05), 2.3)

# ---- golden teeth: stepped fangs, one box per step
def fang(part, p, out, width, length, colors, steps=4):
    n = Vector(out).normalized(); a = Vector((0, 1, 0)).cross(n) if abs(n.y) < .8 else Vector((1, 0, 0)); a.normalize(); f = Matrix((a, n.cross(a), n)).transposed().to_4x4(); f.translation = Vector(p); h = length / steps
    for i in range(steps):
        w = width * (1 - i / steps * .85); low = i * h - (.5 if i == 0 else 0)
        m.grid(part, {(0, 0, 0): colors[min(len(colors) - 1, i * len(colors) // steps)]}, (w, w, (i + 1) * h - low), f @ Matrix.Translation((-w / 2, -w / 2, low)))
def teeth(part, table, line, up):
    for px, x, wide, long in table:
        for sx in (-1, 1) if x else (1,): fang(part, (sx * x / S, Y(px), Z(on(line, px) - up * 6)), (0, .1, up), wide, long, ("GoldDeep", "Tooth", "Tooth", "ToothTip"))
teeth("Head", [(84, 8, 1.05, 2.0), (90, 25, 1.05, 2.5), (108, 40, 1.1, 2.6), (130, 53, 1.1, 2.5), (154, 64, 1.05, 2.0)], ROOF, -1)
teeth("Jaw", [(88, 0, 1.1, 2.3), (92, 18, 1.1, 2.7), (110, 34, 1.1, 2.6), (132, 47, 1.1, 2.3), (155, 58, 1.05, 1.9)], FLOOR, 1)

# ---- lightning on the shoulders, in thin plates that follow the steps of the body
def mark(part, cells, polys, name):
    q = c / 2; high = {}; out = {}
    for i, j, k in cells: high[j, k] = max(high.get((j, k), -99), i)
    for (j, k), v in high.items():
        for u in (0, 1):
            for w in (0, 1):
                if any(in_polygon(((2 * j + u + .5) * q, (2 * k + w + .5) * q), poly) for poly in polys): out[(v + 1) * 5, 2 * j + u, 2 * k + w] = name; out[-(v + 1) * 5 - 1, 2 * j + u, 2 * k + w] = name
    m.grid(part, out, (c / 5, q, q))
mark("Torso", torso, [P((354, 806), (300, 822), (302, 834), (268, 860), (322, 852), (318, 840), (338, 832))], "Pink")
SLITS = ["XX..XX..XX..", "XX..XX..XX..", ".XX..XX..XX.", "..XX..XX..XX", "..XX..XX..XX", ".XX..XX..XX.", "XX..XX..XX..", "XX..XX..XX.."]      # gills, bent like chevrons
j0, k0 = math.floor(Y(262) * 2), math.floor(Z(870) * 2); mark("Torso", torso, [[((j0 - i) / 2, (k0 - r) / 2), ((j0 - i + 1) / 2, (k0 - r) / 2), ((j0 - i + 1) / 2, (k0 - r + 1) / 2), ((j0 - i) / 2, (k0 - r + 1) / 2)] for r, row in enumerate(SLITS) for i, ch in enumerate(row) if ch == "X"], "Socket")
m.grid("Head", head, s); m.grid("Jaw", jaw, s); m.grid("Torso", torso, s)

# ---- fins
def bolt(poly, *lines, wide=.62):
    """Fin colors: a pink zigzag line that gets thinner toward its last point, and a lighter front edge."""
    def color(u, v):
        for line in lines:
            for n, (a, b) in enumerate(zip(line, line[1:])):
                a, b, q = Vector(a), Vector(b), Vector((u, v)); d = b - a; t = min(1, max(0, (q - a).dot(d) / d.length_squared))
                if (q - a - d * t).length < wide * (1 - .35 * t * (n == len(line) - 2)): return "Pink"
        return "PurpleDeep" if all(in_polygon((u + x, v + z), poly) for x, z in ((1.4, 0), (1.0, 1.0))) else "Purple"
    return color
def fin(name, pivot, poly, color, half=2): m.part(name, pivot); m.grid(name, upright(poly, e, color, half), es)
DORSAL = P((288, 815), (312, 772), (348, 730), (396, 706), (472, 688), (448, 724), (426, 748), (434, 766), (416, 786), (420, 830))
fin("DorsalFin", (0, Y(345), Z(806)), DORSAL, bolt(DORSAL, P((350, 818), (414, 757), (372, 748), (450, 703))))
TAIL = P((505, 853), (528, 846), (550, 806), (592, 776), (655, 758), (622, 808), (606, 828), (606, 850), (586, 874), (598, 912), (612, 934), (622, 984), (572, 952), (545, 926), (528, 890), (505, 885))
fin("Tail", (0, Y(536), Z(872)), TAIL, bolt(TAIL, P((542, 866), (598, 826), (566, 812), (636, 771)), P((542, 878), (588, 900), (566, 922), (610, 966))), half=1)
fin("AnalFin", (0, Y(462), Z(905)), P((436, 900), (444, 922), (468, 936), (484, 938), (478, 916), (474, 890)), lambda y, z: "PurpleDeep")
SIDE = [(-.6, -2.2), (-.4, 2.4), (2.6, 3.8), (6.0, 4.0), (9.8, 2.6), (13, 0), (15.6, -3.0), (12, -3.0), (9.4, -3.1), (8.4, -2.3), (6.4, -3.4), (5.0, -2.6), (2, -2.8)]
zig = bolt(SIDE, [(1, .6), (6.0, 1.9), (4.8, -1.2), (10.0, .6), (13.6, -1.9)], wide=.64)
side = flat(SIDE, e, lambda u, v: "Pink" if zig(u, v) == "Pink" else "Purple" if not in_polygon((u + .4, v + 1.5), SIDE) else "PurpleDeep", thick=2)
both_sides(m, "Fin", (4.6, Y(290), Z(934)), side, (e, e, e), frame((4.4, Y(290), Z(932)), (.62, -.6, -.5), (.1, .46, .88)))
rear = flat([(-.4, -1), (-.4, 1.2), (1.8, 1.2), (4.2, -.8), (2.2, -1.0)], e, lambda u, v: "PurpleDeep")
both_sides(m, "Pelvic", (2.4, Y(236), Z(958)), rear, (e, e, e), frame((2.4, Y(236), Z(960)), (.2, -.8, -.6), (0, .6, -.8)))

# ---- golden hooks: two on the brow, a row down the back and three down each flank
HOOK = [["......XX", "....XXXX", "..XXXXX.", ".XXXXXX.", "XXXXXXX."], [".....XX", "...XXXX", "..XXXX.", "XXXXXX."]]
def hook(rows, px, cx=0):
    """A hook drawn from the front (left) to the back, standing on the body at pixel px, cx blocks out from the middle."""
    i0 = round(cx / c); low = min(max(k for i, j, k in {**head, **torso} if i == i0 and j == math.floor(Y(px + d) / c)) for d in (0, 22)) * 2 + 1; front = math.floor(Y(px) / e)
    for part in ("Head" if px < 235 else "Torso",):
        for side_ in ((1, -1) if cx else (1,)):
            cells = {}
            for r, row in enumerate(rows):
                for q, ch in enumerate(row):
                    if ch == "X":
                        w = 1
                        for i in range(-w, w): cells[(i + 2 * i0 + 1 if side_ > 0 else -(i + 2 * i0 + 1) - 1) if cx else i, front - q, low + len(rows) - 1 - r] = "GoldDeep" if r == len(rows) - 1 else "Gold"
            m.grid(part, cells, es)
hook(HOOK[1], 188, 2); hook(HOOK[1], 262, 2); hook(HOOK[0], 424); hook(HOOK[1], 480)
for px, py, w, l in ((398, 852, 1.9, 3.4), (446, 860, 1.7, 3.0), (494, 866, 1.4, 2.5)):
    for sx in (-1, 1): fang("Torso", (sx * reach(px, py) / S, Y(px), Z(py)), (sx * .75, -.65, .1), w, l, ("GoldDeep", "Gold", "Gold"), steps=3)
