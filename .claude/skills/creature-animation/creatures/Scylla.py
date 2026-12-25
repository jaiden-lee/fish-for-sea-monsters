"""Scylla, a teal beast with six red-crested serpent heads over a ring of tentacles. Sheet 08-Unknown-5000m/67-69.png, row 1."""
# The six necks, from the body to the back of the head: (x, y, z) in studs, then how far the head turns out in degrees.
# In pairs they make a fan from the front. The right ones reach further forward, so all six heads show from the side too.
NECKS = {"A": ([(-1.6, -1, 9), (-2.8, -5, 13), (-3.8, -8, 18), (-4.1, -7.6, 22.4), (-4.2, -4.6, 24)], 4),
         "B": ([(1.6, 1, 9), (2.8, 2, 13.5), (3.9, 1, 18), (4.4, 1.8, 21.8), (4.6, 4.6, 22.8)], -4),
         "C": ([(-3, 1.5, 8), (-6.2, 0, 12.4), (-9, -1.4, 16.4), (-10.2, -.4, 18.8), (-10.4, 2.6, 18.9)], 10),
         "D": ([(3, 2.5, 8.5), (6.2, 5, 12.8), (9, 6.6, 16.8), (10.2, 8.4, 19), (10.6, 11.4, 19)], -10),
         "E": ([(-3.4, 3, 7), (-7.8, 2.4, 10.6), (-12, 1.8, 13.2), (-14.8, 3.6, 13.8), (-15.4, 6.6, 13.3)], 16),
         "F": ([(3.4, 3.5, 7), (7.8, 6.4, 10.4), (12, 10, 13), (14.6, 13.4, 13.6), (15.2, 16.4, 13)], -16)}


def KIND(r):
    """The body floats almost still. Every neck sways in its own slow wave, its head follows a little late and stays stiff, and its jaw opens and closes.
    The tentacles move like the Kraken ones, but lift less, so they stay clear of the low heads."""
    X, Y, Z, limb, hinge = r["X"], r["Y"], r["Z"], r["limb"], r["hinge"]; fins = []
    for n, (name, (path, _)) in enumerate(NECKS.items()):
        way = Vector(path[-1]) - Vector(path[0]); late = .75 * "ECABDF".index(name)      # the wave runs across the fan, so neighbors never bump
        neck = limb("Neck" + name, "Body", way.normalized(), [(X, 3, 2, 0), (Y, 2.5, 1.5, 1.2), (Z, 2.5, 1.5, .5)], bones=3, lag=.8, delay=late)
        fins += [neck, dict(part="Skull" + name, shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Skull" + name, parent=f"Neck{name}3", moves=[(X, -6, late + 1.9), (Z, 6, late + 2.6)])]),
                 hinge("Jaw" + name, "Skull" + name, Y, [(X, 13, late + 2, r["feather"])])]
    arms = [limb(f"Tentacle{i + 1}", "Body", d, [(Z.cross(d), 6, 3, 0), (Z, 5, 3, 1.5)], bones=4, lag=.75, delay=i * .8) for i, d in enumerate(r["around"](8))]
    return dict(spine=["Head", "Body"], wave=0, turn=(1.5, 1.5, 1.5), lobes=None, seconds=3.0, bob=.25, roll=1.5, fins=fins + arms)


m = StudModel("Scylla", [("Teal", "17908D", True), ("TealDeep", "0F686C", True), ("TealLight", "2FB3AC", True), ("Cream", "F0DDB4", True), ("CreamDeep", "D2BB8C", True), ("Red", "E04348", True), ("RedDeep", "B52C3A", True), ("RedLight", "F7675F", True),
    ("Rune", "58F2DA", False), ("Eye", "FFDC14", False), ("Lid", "083038", False), ("Mouth", "7C1522", False), ("Tongue", "C22E3A", False), ("Tooth", "FFF6DE", False), ("Sucker", "FAE4BC", False), ("Hole", "9A7C56", False)], OUT)
def on(table, v): return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])

# ---- body: a mound with a long point behind, a glowing sign on the chest and red crests in front and behind
c = 1.4; s = (c, c, c)
def skin(x, y, z):
    if z < 3: return "TealDeep"
    return "TealLight" if abs(x) + (z - 9) * .8 > 3.4 and z > 6 else "Teal" if y > -8 or z > 5 else "TealDeep"
body = hull([(8.6, 2.4, 9.4, 1.8), (7.2, .4, 11, 3.2), (4.5, 0, 12, 4.8), (0, 0, 12, 5.4), (-4, 0, 11, 5), (-7.5, 1.2, 9, 4), (-11, 2.6, 7.8, 3), (-14.5, 3.6, 7, 1.9), (-18, 4.4, 6.4, .7)], c, skin, power=2.4)
m.part("Head", (0, 0, 5)); m.grid("Head", body, s)
def draw(cells, axis, lines, width, color):
    """Lines on the front (1) or the top (2) in thin half-size plates that follow the steps. They are the same on both sides."""
    a, b = [q for q in range(3) if q != axis]; high = {}; e = c / 2; out = {}
    for q in cells: high[q[a], q[b]] = max(high.get((q[a], q[b]), -99), q[axis])
    for (u, v), t in high.items():
        for i in (2 * u, 2 * u + 1):
            for j in (2 * v, 2 * v + 1):
                p = Vector((abs(i + .5) * e, (j + .5) * e))
                for l in lines:
                    for p0, p1 in zip(l, l[1:]):
                        p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
                        if (p - p0 - d * min(1, max(0, (p - p0).dot(d) / d.length_squared))).length < width / 2: q = [0, 0, 0]; q[a], q[b], q[axis] = i, j, (t + 1) * 5; out[tuple(q)] = color
    size = [e, e, e]; size[axis] = c / 5; m.grid("Head", out, size)
draw(body, 1, [[(0, 3), (1.3, 4.4), (3.1, 6.2), (3.1, 7.8)], [(0, 7.2), (0, 9.8)], [(0, 8.5), (.9, 8.5)]], 1.1, "Rune")

g = .84
def leaf(part, f, long, wide, e=g, thick=1):
    """One red crest feather: dark at its foot, light at its tip."""
    cells = flat([(-e, -wide * .35), (-e, wide * .35), (long * .4, wide * .5), (long * .75, wide * .3), (long, e * .3), (long, -e * .3), (long * .75, -wide * .3), (long * .4, -wide * .5)], e, lambda u, v: "RedDeep" if u < long * .28 else "RedLight" if u > long * .72 else "Red", thick)
    m.grid(part, cells, (e, e, e * .8), f)
for x, y, z, out, long in ((0, 6.8, 10.4, 0, 6), (1.5, 6.4, 10, .32, 5.2), (2.8, 5.6, 9.2, .75, 4.2)):
    for sign in ((1, -1) if x else (1,)): leaf("Head", frame((x * sign, y, z), (out * sign, -.12, 1), (1, 0, -out * sign)), long, 2.6, 1.2)
for y, z, lean, long in ((-6, 9.4, .4, 6.5), (-9, 8, .7, 6.5), (-12, 6.8, 1.1, 5.5)): leaf("Head", frame((0, y, z), (0, -lean, 1), (0, 1, lean)), long, 3.6, 1.25)

# ---- the six necks: teal at the back, cream plates in front
n_ = 1.32
def neck(path):
    q = [Vector(p) for p in path]; pts = []
    for i in range(len(q) - 1):
        a, b, d, e = q[max(i - 1, 0)], q[i], q[i + 1], q[min(i + 2, len(q) - 1)]
        for k in range(12): t = k / 12; pts.append(.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3))
    pts.append(q[-1]); walk = [0]
    for a, b in zip(pts, pts[1:]): walk.append(walk[-1] + (b - a).length)
    def near(p): return min(range(len(pts)), key=lambda i: (pts[i] - p).length_squared)
    size = lambda i: 2.35 - .75 * min(1, walk[i] / walk[-1] * 1.3)
    def inside(x, y, z): p = Vector((x, y, z)); i = near(p); return (pts[i] - p).length < size(i)
    def color(x, y, z):
        p = Vector((x, y, z)); i = near(p); way = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; back = Vector((1, 0, 0)).cross(way).normalized(); k = (p - pts[i]).dot(back) / size(i)
        if k < -.2: return "CreamDeep" if walk[i] % 3.1 < 1.03 else "Cream"
        return "TealDeep" if k < .45 else "Teal"
    return solid(inside, [min(p[k] for p in pts) - 2.5 for k in range(3)], [max(p[k] for p in pts) + 2.5 for k in range(3)], n_, color)

# ---- one head, drawn once with the end of the neck at 0, 0, 0. It looks along +Y
h = .92; hs = (h, h, h)
def carve(poly, wide, color, power=3.5):
    """A shape cut out along its side view. wide: (y) -> half width. Its top and bottom edges are rounded off."""
    ys, zs = [p[0] for p in poly], [p[1] for p in poly]; w = max(wide(y) for y in ys) + 1
    def span(y):
        hits = [a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0]) for a, b in zip(poly, poly[1:] + poly[:1]) if (a[0] > y) != (b[0] > y)]
        return (min(hits), max(hits)) if hits else (0, 0)
    def inside(x, y, z):
        if not in_polygon((y, z), poly): return False
        a, b = span(y); k = max(.01, (b - a) / 2); return abs(x) <= wide(y) * max(0, 1 - abs((z - a) / k - 1) ** power) ** (1 / power) + .02
    return solid(inside, (-w, min(ys), min(zs)), (w, max(ys), max(zs)), h, color)
wide = lambda y: on([(-1.5, 2), (1, 2.6), (3, 2.3), (5, 1.6), (7, 1.2)], y)
def face(x, y, z):
    if z < .3: return "Mouth" if y > 1 and abs(x) < wide(y) - .8 else "TealDeep"
    return "TealLight" if z > 2.3 and abs(x) < .8 else "Teal"
head = carve([(7, .3), (7, 1.5), (6.2, 2.25), (4.6, 2.3), (3.2, 3), (1.4, 3.2), (-1.6, 2.6), (-1.6, -1.6), (1.4, -1.6), (2, -.4), (6.6, -.4)], wide, face)
def catch_eyes():
    """eyes() makes thick plates. This keeps one thin layer of each, because twelve eyes add up."""
    got = []; stub = type("Stub", (), {"grid": lambda self, part, cells, scale, f: got.append((cells, scale, f))})()
    eyes(stub, "", head, h, at=(1.8, 3.1, 1.5), out=(.8, .58, .14), size=1.7, colors={"K": "Lid", "Y": "Eye"}, pattern=["K K K . . .", "K Y Y K K .", "K Y K Y Y K", ". K K K K K"])
    return [({q: v for q, v in cells.items() if q[2] == 0}, (scale[0], scale[1], .4), f @ Matrix.Translation((0, 0, -.3))) for cells, scale, f in got]
EYES = catch_eyes()
jwide = lambda y: on([(0, 2.1), (2.4, 2.2), (5.6, 1.2)], y)
def jaw_skin(x, y, z):
    if abs(x) < jwide(y) - .8 and z > on([(1, -1.9), (5.6, -4)], y) + .1: return "Tongue" if abs(x) < .8 and y > 2 else "Mouth"
    return "Cream" if z > on([(0, -2), (5.6, -4.2)], y) - .3 else "CreamDeep"
jaw = {q: v for q, v in carve([(.2, .3), (2, .3), (2.6, -1.4), (4.4, -2.7), (5.6, -2.8), (5.7, -3.9), (4.6, -4.5), (2.6, -3.7), (.2, -2.2)], jwide, jaw_skin, 6).items() if q not in head}
def fangs(part, f, x, y, z, up, long, w=.5):
    for sign in (1, -1):
        for k, thin in ((0, 1), (1, .6)): a = w * thin; low = z + (k * long / 2 if up > 0 else -(k + 1) * long / 2); m.grid(part, {(0, 0, 0): "Tooth"}, (a, a, long / 2), f @ Matrix.Translation((x * sign - a / 2, y - a / 2, low)))
for name, (path, turn) in NECKS.items():
    m.part("Neck" + name, path[0]); m.grid("Neck" + name, neck(path), (n_, n_, n_))
    f = Matrix.Translation(path[-1]) @ Matrix.Rotation(math.radians(turn), 4, "Z"); k = "Skull" + name
    m.part(k, path[-1]); m.grid(k, head, hs, f)
    for cells, scale, q in EYES: m.grid(k, cells, scale, f @ q)
    fangs(k, f, 1.1, 6.3, -.3, -1, 1.9, .75)
    for x, y, z, out, back, long in ((0, .7, 2.6, 0, .8, 5), (1.1, .1, 2.4, .55, .9, 4.6), (1.9, -.5, 1.4, 1.3, 1.1, 4.2)):
        for sign in ((1, -1) if x else (1,)): leaf(k, f @ frame((x * sign, y, z), (out * sign, -back, 1), (1, 0, 0) if not x else (sign, .3, -out)), long, 1.7)
    m.part("Jaw" + name, tuple((f @ Vector((0, .8, -.6))))); m.grid("Jaw" + name, jaw, hs, f); fangs("Jaw" + name, f, .8, 5, -2.9, 1, 1.5, .7)

# ---- eight tentacles. Each is drawn flat, as (out, up, thickness), then tilted so its curl shows from the side and from the top
e = 1.48
def arm(path):
    dirs = [(Vector(p[:2]), Vector(q[:2]), p[2], q[2]) for p, q in zip(path, path[1:])]
    def color(x, y, z):
        q = Vector((x, y)); best = (9, 0)
        for a, d, ra, rb in dirs:
            v = d - a; t = min(1, max(0, (q - a).dot(v) / v.length_squared)); o = q - a - v * t; best = min(best, (o.length, (v.x * o.y - v.y * o.x) / v.length / (ra + (rb - ra) * t)))
        return "TealLight" if best[1] > .35 else "Teal" if best[1] > -.4 else "TealDeep"
    return tube([(a, b, 0, r) for a, b, r in path], e, color)
def along(path, step):
    """Points every `step` studs along the arm: place, its underside direction, thickness."""
    out = []; left = 0
    for p, q in zip(path, path[1:]):
        a, d = Vector(p[:2]), Vector(q[:2]) - Vector(p[:2]); n = d.length; t = left
        while t < n: out.append((a + d * t / n, Vector((d.y, -d.x)) / n, p[2] + (q[2] - p[2]) * t / n)); t += step
        left = t - n
    return out
PATH = [(0, 0, 2.4), (3.6, 1.4, 2.3), (7, 0, 2.05), (10, -2.8, 1.85), (13.4, -3.8, 1.6), (16.6, -2.4, 1.4), (17.8, .8, 1.3), (16.2, 3.6, 1.2), (13.2, 3, 1.15)]
right = arm(PATH)
for n, a, r, z, lean, k, mid in ((1, 46, 3.8, 4, .6, 1, .5), (2, 12, 3.8, 4.4, .6, 1, 0), (8, -22, 3.8, 4.4, .6, -1, -2), (7, -56, 3.8, 4.2, .7, -1, -4)):
    a = math.radians(a); d = Vector((math.cos(a), math.sin(a), 0)); at = Vector((d.x * r, d.y * r + mid, z)); way = Vector((-d.y, d.x, 0)) * k; f = frame(at, d, Vector((0, 0, 1)) + way * lean)
    for other, flip in ((n, False), ({1: 4, 2: 3, 8: 5, 7: 6}[n], True)):
        q0 = MIRROR @ f if flip else f; name = f"Tentacle{other}"; m.part(name, (-at.x if flip else at.x, at.y, at.z)); m.grid(name, right, (e, e, e), q0)
        for p, under, thick in along(PATH, 4.2)[2:]:
            w = min(2, thick * 1.05); p = p + under * thick * .42; ks = [q[2] for q in right if abs((q[0] + .5) * e - p.x) < .55 * e and abs((q[1] + .5) * e - p.y) < .55 * e]
            if not ks: continue
            for side, sign in (((max(ks) + 1) * e, 1), (min(ks) * e, -1)):
                m.grid(name, {(0, 0, 0): "Sucker"}, (w, w, .3), q0 @ Matrix.Translation((p.x - w / 2, p.y - w / 2, side - .15)))
                m.grid(name, {(0, 0, 0): "Hole"}, (w * .4, w * .4, .2), q0 @ Matrix.Translation((p.x - w * .2, p.y - w * .2, side + (.02 if sign > 0 else -.22))))

# ---- the whole model a little smaller, to stay within 45 studs
SMALL = 0.92
for name, (pivot, grids) in m.parts.items():
    m.parts[name] = (pivot * SMALL, [(cells, scale * SMALL, Matrix.Translation(f.translation * SMALL) @ f.to_3x3().to_4x4()) for cells, scale, f in grids])
