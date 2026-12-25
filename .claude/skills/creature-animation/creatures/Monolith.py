"""Monolith, a stone slab sunfish with a carved gold sun and gold circuit lines. Sheet 07-The-Void-3000m/55-57.png, row 3."""
KIND = "Puffer"
m = StudModel("Monolith", [("Stone", "4B4752", True), ("StoneDeep", "3C3943", True), ("Slate", "68636F", True), ("Joint", "2A2830", True), ("Tooth", "B5AFBC", False), ("Maw", "121015", False),
    ("Gold", "FFC23A", True), ("GoldDeep", "E0921E", True), ("GoldLight", "FFDC73", True), ("Socket", "17141B", False), ("Eye", "FFB81F", False), ("EyeLight", "FFE98A", False)], OUT)
c = .9; s = (c, c, c); e = c / 2; S = 15.1
Y = lambda px: (365 - px) / S            # sheet pixels to studs, side view. The sun's middle is at z = 0
Z = lambda py: (872 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
def on(table, px, n=1): return next((a[n] + (b[n] - a[n]) * (px - a[0]) / (b[0] - a[0]) for a, b in zip(table, table[1:]) if a[0] <= px <= b[0]), table[0][n] if px < table[0][0] else table[-1][n])

# the slab: (pixel along the side view, top, bottom, half width in studs). Its corners are cut off, and the sides stay flat for the sun
rows = [(123, 836, 957, 1.9), (150, 823, 957, 2.6), (190, 808, 957, 3.4), (235, 799, 957, 4.5), (290, 789, 957, 4.5), (390, 786, 957, 4.5), (465, 788, 957, 4.5), (505, 795, 947, 4.5), (524, 806, 935, 3.6)]
ROOF = [(123, 862), (136, 866), (160, 870), (186, 884), (206, 912)]      # upper lip, front to corner
FLOOR = 911
def inside(x, y, z):
    px, py = 365 - y * S, 872 - z * S
    if not 123 < px < 526: return False
    w, hi, lo = on(rows, px, 3), Z(on(rows, px, 1)), Z(on(rows, px, 2)); cut = 1.0 if px > 235 else 1.5
    if abs(x) > w or not lo < z < hi or abs(x) - (w - cut) + z - (hi - cut) > cut or abs(x) - (w - .9) + (lo + .9) - z > .9: return False
    if px < 206 and on(ROOF, px) < py < FLOOR: return px > 180 and abs(x) < w - .7
    return px > 133 or py < 880
# gold lines painted into the blocks: the middle of the head, and circuits along the back, as (block along x, first, last pixel)
CIRCUIT = [(3, 262, 300), (2, 284, 340), (3, 352, 390), (2, 376, 416), (3, 430, 484)]
def skin(x, y, z):
    px, py = 365 - y * S, 872 - z * S
    if px < 206 and on(ROOF, px) < py < FLOOR: return "Maw"
    top = not inside(x, y, z + c)
    if top and px < 226 and abs(x) < c and py < 850: return "Gold"
    if top and any(int(abs(x) / c) == i and a < px < b for i, a, b in CIRCUIT): return "Gold"
    if z > Z(on(rows, px, 1)) - 1.7 and px < 500: return "Slate" if (px < 236 or 268 < px < 470) else "Stone"
    if py > 938: return "StoneDeep"
    if px < 206 and py >= FLOOR: return "Slate" if py < FLOOR + 14 else "Stone"
    return "StoneDeep" if px > 486 or 236 < px < 268 else "Stone"
body = solid(inside, (-4.5, Y(526), -6.3), (4.5, Y(123), 6.3), c, skin)
at = lambda b: (365 - (b[1] + .5) * c * S, 872 - (b[2] + .5) * c * S)
jaw = {b: v for b, v in body.items() if at(b)[0] < 206 and at(b)[1] >= FLOOR}
head = {b: v for b, v in body.items() if b not in jaw and at(b)[0] < 262}; torso = {b: v for b, v in body.items() if b not in jaw and b not in head}
m.part("Head", (0, Y(262), 0)); m.part("Jaw", (0, Y(204), Z(918))); m.part("Torso", (0, Y(300), 0))
joint = solid(lambda x, y, z: abs(x) < 1.7 and Z(928) < z < Z(816), (-2, Y(552), -6), (2, Y(515), 6), c, "Joint"); torso = {**joint, **torso}


def runes(part, cells, axis, lines, width=.9, color="Gold", deep=.14):
    """Lines on the outside of `cells`, in half-size plates that follow the steps. axis: 0 the sides, 2 the top. See Gargoyle.py."""
    a, b = [q for q in range(3) if q != axis]; top = {}; out = {}; snap = lambda p: Vector([round(v / e) * e for v in p])
    for q in cells:
        if q[0] >= 0: top[q[a], q[b]] = max(top.get((q[a], q[b]), -999), q[axis])
    for (u, v), t in top.items():
        for i in (2 * u, 2 * u + 1):
            for j in (2 * v, 2 * v + 1):
                p = Vector(((i + .5) * e, (j + .5) * e))
                for l in lines:
                    for p0, p1 in zip(l, l[1:]):
                        p0, p1 = snap(p0), snap(p1); d = p1 - p0; k = min(1, max(0, (p - p0).dot(d) / (d.length_squared or 1))); w = p - p0 - d * k
                        if max(abs(w.x), abs(w.y)) < width / 2: cell = [0, 0, 0]; cell[a], cell[b], cell[axis] = i, j, t + 1; out[tuple(cell)] = color
    # the plate's own grid: thin along the axis, sunk a hair so it touches the block under it
    scale = [e, e, e]; scale[axis] = deep
    for t in {q[axis] for q in out}:
        lay = {q: v for q, v in out.items() if q[axis] == t}; flat0 = {tuple(0 if k == axis else q[k] for k in range(3)): v for q, v in lay.items()}
        shift = [0, 0, 0]; shift[axis] = t * c; f = Matrix.Translation(shift); m.grid(part, flat0, scale, f)
        if axis == 0: m.grid(part, flat0, scale, MIRROR @ f)
        else: m.grid(part, {(-1 - i, j, k): v for (i, j, k), v in flat0.items()}, scale, f)

# the sun, in stacked half-size layers on both flat sides
SUN = round(Y(392) / e) * e
def sun(y, z):
    """Color and height in layers."""
    r = math.hypot(y, z); a = math.degrees(math.atan2(z, y)) % 45; a = min(a, 45 - a); along, off = r * math.cos(math.radians(a)), r * math.sin(math.radians(a)); lit = z - y * .4 > 0
    if r < .9: return "GoldLight", 4
    if r < 1.85: return "Gold" if lit else "GoldDeep", 3
    if r < 2.35: return "Socket", 1
    if r < 2.95: return "GoldDeep", 2
    if along < 6.2 and off < .85 * (1 - (along - 2.9) / 3.6): return "Gold", 1
plates = {}
for j in range(-14, 14):
    for k in range(-14, 14):
        got = sun((j + .5) * e, (k + .5) * e)
        if got and abs((k + .5) * e) < 5:
            for i in range(got[1]): plates[i, j, k] = got[0]
f = Matrix.Translation((4.5, SUN, 0))
for g in (f, MIRROR @ f): m.grid("Torso", plates, (.2, e, e), g)

# circuit lines
runes("Head", head, 0, [P((224, 886), (252, 886), (268, 854))]); runes("Head", head, 0, [P((250, 892), (268, 892))])
runes("Torso", torso, 0, [P((252, 886), (268, 854), (322, 854)), P((258, 892), (322, 892)), P((462, 854), (490, 854), (504, 872), (524, 872)), P((462, 892), (524, 892))])

# angry eyes, tall at the back and low at the nose
eyes(m, "Head", head, c, at=(3.2, Y(200), Z(842)), out=(.9, .43, .1), size=3.0, skin="Socket", colors={"B": "Socket", "G": "Eye", "L": "EyeLight", "D": "GoldDeep"},
     pattern=["B B . . . . . . .", "B G B B . . . . .", "B G G G B B . . .", "B G L L G G B B .", "B G L L G G G G B", "B D G G G D B B .", ". B B B B B . . ."])
def tooth(part, px, x, py, up, long, wide=1.2):
    for sx in (-1, 1): spike(m, part, (sx * x, Y(px), Z(py)), (0, .05, up), wide, long, "Tooth", steps=3)
for px, x, long in [(140, .8, 1.5), (160, 2.3, 1.2)]: tooth("Head", px, x, on(ROOF, px) - 6, -1, long + .4)
for px, x, long in [(143, 1.6, 1.7), (172, 2.7, 1.5)]: tooth("Jaw", px, x, FLOOR + 4, 1, long + .2)
m.grid("Head", head, s); m.grid("Jaw", jaw, s); m.grid("Torso", torso, s)

def lines(*paths):
    """Fin color: gold bands two blocks wide along lines through sheet pixels, on dark stone."""
    paths = [P(*p) for p in paths]
    def color(y, z):
        for l in paths:
            for (a, b), (d, f) in zip(l, l[1:]):
                if min(b, f) - .01 <= z <= max(b, f) + .01 and abs(y - a - (d - a) * (z - b) / (f - b)) < c: return "Gold"
        return "Slate" if abs(z) > 8.6 else "Stone"
    return color
def fin(name, pivot, poly, color, half=2): m.part(name, pivot); m.grid(name, upright(poly, c, color, half), s)
fin("DorsalFin", (0, Y(378), Z(796)), P((284, 796), (326, 758), (367, 733), (463, 712), (524, 712), (500, 745), (489, 770), (474, 800)), lines([(378, 800), (400, 760), (422, 708)], [(428, 800), (444, 760), (474, 708)]))
fin("BellyFin", (0, Y(400), Z(948)), P((306, 948), (340, 980), (375, 1003), (470, 1021), (514, 1021), (488, 985), (478, 965), (470, 945)), lines([(396, 940), (412, 976), (430, 1024)], [(436, 940), (454, 976), (480, 1024)]))
FAN = [P((534, 852), (560, 852), (586, 826), (620, 826)), P((546, 804), (566, 792), (586, 770), (620, 754))]
def fan(y, z):                            # four gold bands that step outward, the same above and below the middle
    z = abs(z)
    for l in FAN:
        for (a, b), (d, f) in zip(l, l[1:]):
            if d - .01 <= y <= a + .01 and abs(z - b - (f - b) * (y - a) / (d - a)) < c: return "Gold"
    return "Stone"
fin("Tail", (0, Y(532), 0), P((526, 822), (540, 784), (557, 760), (584, 747), (600, 785), (612, 822), (612, 922), (600, 959), (584, 997), (557, 984), (540, 960), (526, 922)), fan)
band = lambda a, b: "Gold" if abs(b - (.35 - .42 * a)) < .55 and a > .4 else "Slate" if b > .3 - .42 * a else "StoneDeep"
side = flat([(-.8, -1.4), (-.8, 1.4), (1.6, 2.7), (3.8, 2.1), (5.4, .3), (7.0, -2.8), (4, -2.8), (1.4, -2.4)], c, band)
both_sides(m, "Fin", (4.4, Y(256), Z(925)), side, (c, c, .6), frame((4.2, Y(256), Z(925)), (.8, -.58, -.12), (0, .1, 1)))
