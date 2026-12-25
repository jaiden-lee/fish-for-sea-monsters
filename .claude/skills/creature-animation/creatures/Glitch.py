"""Glitch, a ghostly glass catfish with a glowing pink skeleton and long whiskers. Sheet 07-The-Void-3000m/55-57.png, row 1."""
def KIND(r):
    """A slow Fish with three long whiskers on each side. They trail in long, late waves."""
    K = r["KINDS"]["Fish"]; limb, pair = r["limb"], r["pair"]; X, Y, Z = r["X"], r["Y"], r["Z"]
    fins = [f for f in K["fins"] if "Whisker" not in f["part"] and "Pelvic" not in f["part"]]
    fins += pair(limb, "Pelvic", "Spine1", -Z, [(X, 8, 6, 1.4), (Y, -6, -4, 2)], bones=2)
    for i in range(3): fins += pair(limb, f"Whisker{'ABC'[i]}", "Head", -Z, [(X, 5, 7, 0), (Y, 4, 6, 1.1)], bones=4, lag=.9, delay=.6 + i * .7)
    return {**K, "fins": fins, "turn": (5, 11, 34), "seconds": 1.9, "bob": .3}
m = StudModel("Glitch", [("Ice", "C4D4FC", True), ("IceLight", "EAF4FF", True), ("Lav", "AFA2F0", True), ("LavDeep", "8E78E0", True), ("Sky", "9FE3FB", True), ("Pane", "5F45BC", True), ("PaneDeep", "5239AA", True),
    ("Pink", "E07CFB", True), ("Knob", "F7BBFF", True), ("PinkDeep", "B845E4", True), ("Cyan", "74F2FF", True), ("Socket", "35127A", False), ("Glow", "FF52F0", False), ("GlowLight", "FFE0FF", False), ("Maw", "35127A", False)], OUT)
c = .7; s = (c, c, c); e = c / 2; S = 18.4
Y = lambda px: (370 - px) / S            # sheet pixels to studs, side view. The spine is at z = 0
Z = lambda py: (245 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
def on(table, px, n=1): return next((a[n] + (b[n] - a[n]) * (px - a[0]) / (b[0] - a[0]) for a, b in zip(table, table[1:]) if a[0] <= px <= b[0]), table[0][n] if px < table[0][0] else table[-1][n])

# body: (pixel along the side view, top, bottom, half width in studs)
rows = [(112, 238, 270, .9), (125, 229, 284, 1.45), (150, 217, 298, 2.2), (190, 202, 308, 2.95), (240, 188, 316, 3.4), (290, 181, 319, 3.3), (340, 187, 313, 3.1), (400, 201, 300, 2.7), (450, 217, 284, 2.1), (500, 229, 268, 1.4), (530, 232, 264, 1.1)]
EDGE = [(180, 262), (216, 250), (258, 256), (300, 200), (330, 190)]      # the back edge of the glass helmet, as (py, px)
FIRST = round(Y(282) / c) * c
def skin(x, y, z):
    px, py = 370 - y * S, 245 - z * S; t, b, w = (on(rows, px, n) for n in (1, 2, 3)); u, v = abs(x) / w, (2 * py - t - b) / (b - t); back = on(EDGE, py) - px
    if back > 0:                          # the helmet: pale facets with a bright rim
        if abs(x) < c and z > 1: return "IceLight"
        if back < 14: return "IceLight"
        if py > 262 + (px - 112) * .2: return "Lav"
        return "Lav" if 205 < px < 240 and py > 222 else "Ice"
    if px > 505: return "Lav"
    if px < 258: return "LavDeep"
    if v < -.66: return "Pink" if abs(x) > c and (y - FIRST) % (3 * c) < c else "Pane"      # ribs on the back
    return "Pane" if v < 0 else "PaneDeep"
body = hull([(Y(a), Z(b), Z(t), w) for a, t, b, w in rows], c, skin, power=4.6)
helmet = hull([(Y(a), Z(b) - .1, Z(t) + .3, w + .35 * (a > 150)) for a, t, b, w in rows], c, skin, power=3)      # stands a little proud of the body
helmet = {b: v for b, v in helmet.items() if on(EDGE, 245 - (b[2] + .5) * c * S) > 370 - (b[1] + .5) * c * S}
def rim(b):                               # the glass edges along the four corners
    px = 370 - (b[1] + .5) * c * S; v = (2 * (245 - (b[2] + .5) * c * S) - on(rows, px, 1) - on(rows, px, 2)) / (on(rows, px, 2) - on(rows, px, 1)); edge = (b[0] + (1 if b[0] >= 0 else -1), b[1], b[2]) not in body
    return "Ice" if v < -.62 and edge else "Lav" if v > .62 else body[b]
body = {b: rim(b) for b in body}
body = {**{b: v for b, v in body.items() if (b[1] + .5) * c < Y(200)}, **helmet}
HEAD = Y(250)
head = {b: v for b, v in body.items() if (b[1] + .5) * c > HEAD}; torso = {b: v for b, v in body.items() if b not in head}
m.part("Head", (0, HEAD, 0)); m.part("Torso", (0, 0, 0))


def draw(part, cells, axis, lines, color, deep=.14, mirror=True):
    """Lines on the outside of `cells`, in half-size plates that follow the steps. lines: (points, width). axis: 0 the sides, 2 the top."""
    a, b = [q for q in range(3) if q != axis]; top = {}; out = {}
    for q in cells:
        if q[0] >= 0: top[q[a], q[b]] = max(top.get((q[a], q[b]), -999), q[axis])
    for (u, v), t in top.items():
        for i in (2 * u, 2 * u + 1):
            for j in (2 * v, 2 * v + 1):
                p = Vector(((i + .5) * e, (j + .5) * e))
                for l, width in lines:
                    for p0, p1 in zip(l, l[1:]):
                        p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; k = min(1, max(0, (p - p0).dot(d) / (d.length_squared or 1))); w = p - p0 - d * k
                        if max(abs(w.x), abs(w.y)) < width / 2: cell = [0, 0, 0]; cell[a], cell[b] = i, j; out.setdefault(t + 1, {})[tuple(cell)] = color
    scale = [e, e, e]; scale[axis] = deep
    for t, lay in out.items():
        shift = [0, 0, 0]; shift[axis] = t * c; f = Matrix.Translation(shift); m.grid(part, lay, scale, f)
        if axis == 0: m.grid(part, lay, scale, MIRROR @ f)
        else: m.grid(part, {(-1 - i, j, k): v for (i, j, k), v in lay.items()}, scale, f)

# the skeleton: a spine, knobs and curved ribs on both sides, then again on the back
STEP = 6 * e; first = FIRST + e; ribs, knobs = [], []
for i in range(7):
    y = first - i * STEP; px = 370 - y * S; up = Z(on(rows, px, 1)) - 1.3; low = Z(on(rows, px, 2)) + 1.2
    knobs.append(([(y, -.3 * (i < 5)), (y, .3 * (i < 5))], 2.1 * e))
    if up > 1: ribs.append(([(y, .5), (y - e, up * .5), (y - 2 * e, up)], 2 * e))
    if low < -1: ribs.append(([(y, -.5), (y - e, low * .5), (y - 2 * e, low)], 2 * e))
draw("Torso", torso, 0, ribs, "Pink"); draw("Torso", torso, 0, [([(Y(255), 0), (Y(524), 0)], 2 * e)], "PinkDeep", .2); draw("Torso", torso, 0, knobs, "Knob", .4)
draw("Torso", torso, 2, [([(0, Y(262)), (0, Y(520))], 2 * e)], "PinkDeep", .2)
draw("Torso", torso, 0, [([(Y(428), Z(222)), (Y(450), Z(222))], 2 * e), ([(Y(440), Z(276)), (Y(470), Z(272))], 2 * e), ([(Y(398), Z(292)), (Y(415), Z(292))], 2 * e)], "Cyan", .16)

eyes(m, "Head", head, c, at=(2.9, Y(176), Z(243)), out=(.88, .47, .1), size=2.9, skin="Ice", colors={"B": "Socket", "G": "Glow", "L": "GlowLight"},
     pattern=["B B . . . . . . .", "B B B B . . . . .", "B B G G B B . . .", "B B G L L G B B .", "B B B G L G G B B", ". B B B G G B B .", ". . B B B B . . ."])
mouth(m, "Head", head, c, z=Z(272), size=.36, colors={"X": "Maw", "I": "Lav"}, pattern=["..XXXXXX..", ".XXXXXXXX.", "XXX....XXX", "XX......XX"])
m.grid("Head", head, s); m.grid("Torso", torso, s)

def glass(root, lead, glitch):            # fins: icy front edge, two violet rays, and one square cyan glitch
    ray = rays(root, 15, "Lav", "LavDeep")
    def color(y, z):
        px, py = 370 - y * S, 245 - z * S
        if any(a < px < b and p < py < q for a, b, p, q in glitch): return "Cyan"
        return "Sky" if lead(px, py) else ray(y, z)
    return color
def fin(name, pivot, poly, color): m.part(name, pivot); m.grid(name, upright(poly, c, color), s)
fin("DorsalFin", (0, Y(340), Z(196)), P((292, 200), (300, 172), (322, 148), (383, 122), (458, 112), (444, 145), (428, 168), (412, 182), (404, 205)), glass((Y(300), Z(230)), lambda a, b: b < 190 - (a - 290) * .62 + (max(0, a - 383)) * .5 and a < 400, [(398, 440, 144, 160)]))
fin("BackFin", (0, Y(440), Z(222)), P((412, 222), (424, 196), (452, 180), (506, 184), (488, 208), (474, 232)), glass((Y(410), Z(240)), lambda a, b: b < 200 - (a - 418) * .2 and a < 470, []))
fin("AnalFin", (0, Y(455), Z(276)), P((432, 276), (445, 300), (464, 312), (508, 316), (492, 290), (484, 262)), glass((Y(430), Z(255)), lambda a, b: b > 292 + (a - 440) * .3 and a < 478, []))
fin("Tail", (0, Y(518), Z(248)), P((508, 236), (526, 214), (546, 196), (585, 178), (634, 170), (614, 215), (594, 248), (614, 282), (634, 328), (580, 318), (544, 298), (526, 280), (508, 260)),
    glass((Y(490), Z(248)), lambda a, b: abs(b - 248) > 28 + (a - 520) * .62, [(546, 560, 236, 262)]))
def paddle(a, b): return "Sky" if b < -.9 - .1 * a and a > .8 else "Cyan" if 3.6 < a < 4.9 and 0 < b < .7 else ("Lav", "LavDeep")[int(math.degrees(math.atan2(b, a + 1.5)) // 13) % 2]
side = flat([(-.4, -.7), (-.4, .8), (1.6, 1.7), (3.6, 2.0), (5.0, 1.0), (6.6, -1.9), (4.2, -2.2), (2, -1.8)], c, paddle)
both_sides(m, "Fin", (3.0, Y(262), Z(272)), side, (c, c, .4), frame((2.9, Y(262), Z(272)), (.74, -.62, -.24), (0, .1, 1)))
belly = flat([(-.3, -.7), (-.3, .8), (1.2, 1.1), (3.4, .4), (2.4, -.8), (1, -1)], c, lambda a, b: "Sky" if b > .4 else "Lav")
both_sides(m, "Pelvic", (1.2, Y(385), Z(300)), belly, (c, c, .4), frame((1.2, Y(385), Z(298)), (.3, -.65, -.75), (0, 1, -.4)))

# whiskers: (side view pixels, studs from the middle)
WHISKERS = [[(128, 274, 1.6), (100, 288, 3.2), (76, 312, 4.8), (72, 340, 6.0), (90, 364, 6.8), (112, 378, 7.2)], [(144, 284, 2.0), (120, 306, 2.9), (112, 334, 3.8), (126, 360, 4.6), (156, 380, 5.0), (180, 386, 5.0)],
            [(162, 292, 2.2), (164, 316, 2.6), (184, 336, 3.0), (222, 346, 3.3), (262, 352, 3.4), (300, 372, 3.2)]]
for n, path in zip("ABC", WHISKERS):
    pts = [Vector((x, Y(p), Z(q))) for p, q, x in path]; last = len(pts) - 1; line = []
    for i in range(last * 40 + 1):        # a smooth curve, then one cube after another along it
        t = i / 40; k = min(int(t), last - 1); g = t - k; q = [pts[max(0, k - 1)], pts[k], pts[k + 1], pts[min(last, k + 2)]]
        line.append(.5 * (2 * q[1] + (q[2] - q[0]) * g + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * g * g + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * g ** 3))
    p = pts[0]; m.part(f"RightWhisker{n}", p); m.part(f"LeftWhisker{n}", (-p.x, p.y, p.z)); at = 0
    while at < len(line) - 1:
        share = at / len(line); w = .74 - .3 * share; to = next((k for k in range(at, len(line)) if (line[k] - line[at]).length > .8), len(line) - 1); long = (line[to] - line[at]).length + .12
        if long > .4:
            f = frame(line[at], line[to] - line[at], (0, .3, 1)) @ Matrix.Translation((-.06, -w / 2, -w / 2)); one = {(0, 0, 0): "PinkDeep" if share < .4 else "Pink"}
            m.grid(f"RightWhisker{n}", one, (long, w, w), f); m.grid(f"LeftWhisker{n}", one, (long, w, w), MIRROR @ f)
        at = to
