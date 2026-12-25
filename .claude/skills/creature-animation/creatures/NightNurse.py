"""NightNurse, a black sixgill shark with glowing slits and sleepy eyes without pupils. Sheet 04-Midnight-Zone-400m/34-36.png, row 2."""
KIND = "Fish"
m = StudModel("NightNurse", [("Black", "262042", True), ("BlackDeep", "1D1833", True), ("Indigo", "4E3E7A", True), ("IndigoDeep", "3D3066", True), ("Belly", "8671B7", True), ("BellyDeep", "7460A4", True),
    ("Turquoise", "15FBEE", True), ("Slit", "15FBEE", False), ("Glow", "A2FAF6", False), ("Mouth", "0D0A1E", False), ("Tooth", "FBE3D2", False), ("Skin", "1D1833", False), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .4; s = (c, c, c); S = 39
Y = lambda px: (350 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (560 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
line = lambda pts, v: next((a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:]) if a[0] <= v <= b[0]), pts[0][1] if v < pts[0][0] else pts[-1][1])

# body: (pixel along the side view, top, bottom, half width in pixels)
rows = [(56, 540, 590, 19), (72, 530, 602, 31), (92, 522, 620, 42), (120, 513, 630, 54), (142, 507, 634, 62), (165, 502, 637, 69), (200, 495, 638, 76), (245, 489, 638, 80), (290, 487, 635, 80), (340, 490, 629, 77), (395, 500, 616, 63),
        (440, 512, 601, 48), (480, 523, 588, 33), (520, 533, 576, 21), (560, 540, 571, 15), (585, 543, 569, 13)]
SHADE = [(58, 577), (120, 577), (165, 590), (205, 592), (212, 604), (330, 604), (345, 588), (390, 575), (440, 569), (600, 565)]      # black above, lavender below
wide = lambda px, py: (lambda t, b, w: w * max(0, 1 - (abs(py - (t + b) / 2) / ((b - t) / 2)) ** 2.05) ** (1 / 2.05))(*(line([(r[0], r[n]) for r in rows], px) for n in (1, 2, 3)))
def skin(x, y, z):
    px, py = 350 - y * S, 560 - z * S; j = math.floor(y / c); t, b = (line([(r[0], r[n]) for r in rows], px) for n in (1, 2))
    if (j, math.floor(z / c)) == (math.floor(Y(100) / c), math.floor(Z(550) / c)): return "Mouth"          # nostril
    if j - BAND in (0, 2): return "Turquoise"
    if py > line(SHADE, px) and j > BAND + 2: return "Belly" if py < b - 16 or px < 110 else "BellyDeep"
    if py < t + 20 and px > 75: return "IndigoDeep" if abs(x) * S < 24 else "Indigo"
    return "Black"
BAND = math.floor(Y(560) / c)
body = hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in rows], c, skin, power=2.05)
at = lambda b: (350 - (b[1] + .5) * c * S, 560 - (b[2] + .5) * c * S)
HEAD = 212
head = {b: v for b, v in body.items() if at(b)[0] < HEAD}; torso = {b: v for b, v in body.items() if b not in head}
m.part("Head", (0, Y(HEAD), Z(560))); m.part("Torso", (0, 0, 0))

# a grim mouth: one row cut into the front and sides, dark inside
GAP = math.floor(Z(598) / c); edge = {}
for b in [b for b in head if b[2] == GAP and at(b)[0] < 158]:
    px, py = at(b); depth = wide(px, py) - abs(b[0] + .5) * c * S
    if depth < 15 or px < 84: del head[b]
    elif depth < 48 or px < 116: head[b] = "Mouth"
def tooth(x, px, up):
    z = (GAP + (1 if up < 0 else 0)) * c
    for k, w in enumerate((.26, .17, .09)): m.grid("Head", {(0, 0, 0): "Tooth"}, (w, w, .14), Matrix.Translation((x - w / 2, Y(px) - w / 2, z + up * (k * .12 - .03))) @ Matrix.Diagonal((1, 1, up, 1)))
for k in (1, -1):
    for px in (106, 126, 146): tooth(k * (wide(px, 596) - 9) / S, px, -1)
    for px in (116, 137): tooth(k * (wide(px, 600) - 10) / S, px, 1)
    tooth(k * .5, 84, -1); tooth(k * .8, 98, 1)

SLEEPY = ["B B B B B . . . . . . . . .", "B B B B B B B B B B . . . .", "B T T T T T B B B B B B B .", "B T G G G T T T T T B B B B", "B T G G G G G G G T T T T B", ". B T G G G G G G G G T B .", ". . B T T G G G G T T B . .", ". . . B B T T T T B B . . ."]
eyes(m, "Head", head, c, at=(1.45, Y(148), Z(553)), out=(.85, .52, .1), size=1.0, pattern=SLEEPY, colors={"B": "Mouth", "T": "Slit", "G": "Glow"}, skin="Skin")
m.grid("Head", head, s)

# six glowing gill slits: thin half-moons on each side
SLIT = ["T . .", "T T .", ". T T", ". G T", ". G T", ". G T", ". G T", ". T T", "T T .", "T . ."]
for n in range(6):
    px = 222 + 24 * n; sticker(m, "Torso", torso, c, at=(wide(px, 558) / S, Y(px), Z(558)), out=(1, 0, 0), pattern=SLIT, colors={"T": "Slit", "G": "Glow"}, size=.14 if n in (1, 2, 3, 4) else .12)
m.grid("Torso", torso, s)

shade = lambda y, z, o, step=13: rays(o, step, "Indigo", "IndigoDeep")(y, z)
g = .3                                    # the fins use smaller blocks, so their tips come to a point
def whole(cells):                         # drops blocks that only touch the fin at a corner
    left, best = set(cells), set()
    while left:
        todo = [left.pop()]; one = set(todo)
        while todo:
            a = todo.pop()
            for q in range(3):
                for d in (1, -1):
                    b = tuple(v + d * (i == q) for i, v in enumerate(a))
                    if b in left: left.discard(b); one.add(b); todo.append(b)
        best = max(best, one, key=len)
    return {b: v for b, v in cells.items() if b in best}
def fin(name, pivot, poly, color): m.part(name, pivot); m.grid(name, whole(upright(poly, g, color)), (g, g, g))
fin("DorsalFin", (0, Y(350), Z(500)), P((272, 504), (290, 484), (314, 458), (340, 432), (368, 409), (398, 392), (432, 380), (420, 402), (411, 428), (407, 456), (410, 510)), lambda y, z: "Black" if 350 - y * S > 352 - (z - Z(490)) * -12 else shade(y, z, (Y(270), Z(520))))
for px, py, r in ((389, 434, 12), (372, 459, 7), (392, 465, 7)):                 # three glowing lights on each side of the back fin
    q = .1; n = r / S / q; cells = {(0, i, k): "Glow" if math.hypot(i + .5, k + .5) < n * .6 else "Slit" for i in range(-9, 9) for k in range(-9, 9) if math.hypot(i + .5, k + .5) < n}
    for x in (g, -g - .06): m.grid("DorsalFin", cells, (.06, q, q), Matrix.Translation((x, Y(px), Z(py))))
fin("BackFin", (0, Y(495), Z(526)), P((470, 524), (492, 512), (518, 503), (515, 535), (480, 540)), "IndigoDeep")
fin("AnalFin", (0, Y(495), Z(584)), P((468, 586), (490, 600), (520, 614), (512, 572), (480, 572)), "IndigoDeep")
def tail(y, z):
    px = 350 - y * S; return "Black" if px < 580 else rays((Y(545), Z(555)), 12, "Indigo", "IndigoDeep")(y, z)
fin("Tail", (0, Y(572), Z(556)), P((567, 546), (580, 528), (596, 504), (615, 478), (638, 453), (668, 430), (662, 462), (648, 494), (633, 526), (622, 556), (625, 580), (634, 608), (644, 638), (614, 622), (594, 602), (578, 584), (567, 566)), tail)

side = whole(flat([(0, -.8), (0, .85), (1.0, .95), (2.2, .7), (3.4, .1), (4.4, -.75), (5.1, -1.7), (4.1, -1.5), (3.0, -1.3), (1.8, -1.15), (.9, -1.0)], g, rays((-1.2, 1.2), 8, "Indigo", "IndigoDeep")))
both_sides(m, "Fin", (1.45, Y(275), Z(602)), side, (g, g, .2), frame((1.25, Y(272), Z(596)), (.68, -.55, -.48), (0, .5, 1)))
belly = flat([(0, -.5), (0, .5), (.7, .45), (1.3, .1), (1.6, -.45), (1.2, -.6), (.6, -.6)], c * .8, "IndigoDeep")
both_sides(m, "RearPelvic", (.6, Y(415), Z(604)), belly, (c * .8, c * .8, .17), frame((.5, Y(412), Z(600)), (.35, -.45, -.8), (0, 1, -.4)))
