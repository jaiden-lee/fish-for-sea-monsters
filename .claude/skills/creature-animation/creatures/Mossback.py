"""Mossback, a leafy sea dragon with amber lanterns and a fern-spiral tail. Sheet 09-Secret-and-Forgotten/73-75-Secret.png, row 2."""
LEAVES, FRUIT, COILS = [], [], 13      # leaves: (name, parent, axis, order). fruit: (name, parent, order)


def KIND(r):
    """A calm serpent. A wave lifts every leaf from head to tail. When it reaches the tail, the spiral rolls open like a fern and curls up again."""
    X, Y, Z, limb, hinge, path = (r[k] for k in ("X", "Y", "Z", "limb", "hinge", "path")); beat = math.tau
    look = path(4, (.1, 0), (.55, 1), (1.1, -.35), (1.7, 0))
    fins = [hinge("Face", "Head", Y, [(X, 6, 0, look), (X, 2.5, .6), (Z, 4, 0), (Y, 2, 1)])]      # first, because the antlers hang on it
    for side, m, late in (("Right", 1, 0), ("Left", -1, .5)):
        fins.append(limb(side + "Antler", "Face", (m, 0, 0), [(X, 2.5, 2.5, 1 + late), (Y, 2 * m, 2 * m, .4 + late)], bones=3, lag=.7))
        fins.append(hinge(side + "Ear", "Face", (m, 0, 0), [(Z, 7 * m, 1 + late), (X, 5, .3 + late)]))
    lift = path(4, (0, 0), (.16, -.12), (.62, 1), (.8, 1), (1.35, -.16), (1.75, 0))
    for name, parent, axis, order in LEAVES:
        fins.append(hinge(name, parent, Z, [(axis, 34, (.12 + .135 * order) * beat, lift), (axis, 4.5, .75 * order + 1), (Z, 3, .6 * order)]))
    swing = path(4, (.35, 0), (.8, 1), (1.3, -.8), (1.8, .55), (2.3, -.3), (2.75, .12), (3.1, 0))      # lanterns: late, and they need a while to settle
    for name, parent, order in FRUIT: fins.append(hinge(name, parent, -Z, [(X, 17, .13 * beat * order, swing), (X, 5, 1.6 + .9 * order), (Y, 7, .6 + 1.3 * order)]))
    unroll = path(4, (1.05, 0), (1.35, -.1), (2.3, 1), (2.6, 1), (3.6, -.06), (3.95, 0))
    for j in range(COILS):
        fins.append(hinge(f"Coil{j + 1}", f"Coil{j}" if j else "Spine2", Z, [(X, 6 + 10 * min(1, j / 4), .035 * beat * j, unroll), (X, 1.2, .5 * j), (Z, 2.2, .45 * j + 1.5)]))
    return dict(spine=["Head", "Body", "Spine1", "Spine2"], wave=.8, turn=(3, 4, 9), lobes=None, seconds=2.0, beats=4, bob=.16, roll=2.5, fins=fins)


m = StudModel("Mossback", [("Ivory", "FBEBCB", True), ("IvoryDeep", "DCC196", True), ("Gold", "E9B443", True), ("Dark", "2B6B34", True), ("Deep", "1D4F2A", True), ("Moss", "3F8436", True), ("LeafDeep", "6BAA22", True), ("Leaf", "8CCB2A", True), ("Light", "B2E03C", True),
    ("Pale", "E9F596", True), ("Amber", "FFB31F", True), ("AmberLight", "FFDD55", True), ("AmberDeep", "EE8A12", True), ("Iris", "D6F21E", False), ("Shade", "173F2A", False), ("Ink", "14183A", False)], OUT)
c = .26; s = (c, c, c); S, SY = 112, 104; UPHEAD = 72      # the head sits higher than in the art, clear above the body
Y = lambda px: (700 - px) / SY           # pixels of the enlarged side view to studs
Z = lambda py: (825 - py) / S
H = lambda py: Z(py - UPHEAD)          # the same for everything on the head
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]


def sweep(path, e, color):
    """Square steps along a path of (x, y, z, blocks thick). color: a function of how far along it is, 0 to 1."""
    cells = {}; pts = [(Vector(p[:3]), p[3]) for p in path]; total = sum((b[0] - a[0]).length for a, b in zip(pts, pts[1:])); done = 0
    for (a, na), (b, nb) in zip(pts, pts[1:]):
        long = (b - a).length; steps = max(2, int(long / e * 4))
        for t in range(steps + 1):
            t /= steps; n = max(1, round(na + (nb - na) * t)); lo = [round(v / e - n / 2) for v in a.lerp(b, t)]
            for i in range(n):
                for j in range(n):
                    for k in range(n): cells[lo[0] + i, lo[1] + j, lo[2] + k] = color((done + long * t) / total)
        done += long
    return cells
def flatten(part, deep=.34):
    """Plates from eyes() are four thin layers. One deep block per pixel looks the same and has far fewer triangles."""
    m.parts[part] = (m.parts[part][0], [({b: v for b, v in q.items() if b[2] == 0}, Vector((k.x, k.y, deep)), f @ Matrix.Translation((0, 0, .1 - deep))) for q, k, f in m.parts[part][1]])


class Line:
    """A curve in the side view with a thickness: points of (y, z, radius)."""
    def __init__(self, pts):
        self.p = [(Vector((a, b)), r) for a, b, r in pts]; self.at = [0]
        for (a, _), (b, _) in zip(self.p, self.p[1:]): self.at.append(self.at[-1] + (b - a).length)
        self.long = self.at[-1]
    def near(self, y, z):
        """How far away, how far along in studs, the radius there, and the height above the line, toward the back."""
        q = Vector((y, z)); best = None
        for (a, ra), (b, rb), s0 in zip(self.p, self.p[1:], self.at):
            d = b - a; t = min(1, max(0, (q - a).dot(d) / d.length_squared)); v = q - a - d * t
            if not best or v.length < best[0]: n = Vector((d.y, -d.x)).normalized(); best = (v.length, s0 + d.length * t, ra + (rb - ra) * t, v.dot(n))
        return best
    def point(self, s0):
        for (a, _), (b, _), u, v in zip(self.p, self.p[1:], self.at, self.at[1:]):
            if s0 <= v: return a.lerp(b, (s0 - u) / (v - u))
        return self.p[-1][0]

# ---- neck and body: ivory with chest plates in front, layered moss on the back
spine = Line([(Y(a), Z(b), q / S) for a, b, q in ((402, 242, 46), (374, 325, 50), (378, 420, 62), (420, 518, 88), (500, 588, 108), (600, 610, 112), (720, 588, 98), (860, 566, 78), (1000, 594, 58), (1110, 630, 45), (1160, 642, 42))])
def trunk(x, y, z):
    d, u, q, up = spine.near(y, z); q *= 1.08 if up > 0 else 1; return (abs(x) / (q * 1.02)) ** 2.4 + (d / q) ** 2.4 <= 1
def hide(x, y, z):
    d, u, q, up = spine.near(y, z); a = abs(x)
    if up > q * (.45 if u < 2.8 else .58 - .55 * max(0, u - 6.8)) - a * .12: return "Deep" if (u + a * .9) % 1.04 < .27 else "Dark"          # dark pointed scales
    if up < -q * .2 and u < 4.6: return "IvoryDeep" if (u - .35 * a) % 1.04 < .27 else "Ivory"
    return "Ivory"
trunk_cells = solid(trunk, (-1.2, Y(1160), 0), (1.2, Y(290), 5.9), c, hide)
neck = {b: v for b, v in trunk_cells.items() if (b[2] + .5) * c > 3.9}; torso = {b: v for b, v in trunk_cells.items() if b not in neck}
m.part("Head", (0, Y(385), Z(355))); m.part("Torso", (0, 0, Z(590)))
SWIRL = [". . V V V V V V . .", ". V G G G G G V V .", "V G G V V V G G V V", "V G V V G G V G G V", "V G V G V G V V G V", "V G V G V V V V G V", "V G G V G G G G G V", "V V G G V V G G V V", ". V V G G G G G G G", ". . V V V V V V G G"]      # a gold curl set in an ivory plate, so it lies flush
for px, py, size, out in ((492, 556, 1.2, (1, .22, .05)), (735, 590, 1.15, (1, -.05, .05))): eyes(m, "Torso", torso, c, at=(.9, Y(px), Z(py)), out=out, size=size, pattern=SWIRL, colors={"G": "Gold", "V": "Ivory"})
flatten("Torso", .3)
m.grid("Torso", torso, s); m.grid("Head", neck, s)

# ---- skull: a long flared snout, green crest, angry almond eyes
e = .2; E3 = (e, e, e)
rows = [(22, 388, 428, 20), (36, 376, 446, 34), (78, 374, 446, 34), (100, 370, 426, 30), (160, 348, 412, 32), (205, 322, 402, 38), (250, 278, 402, 58), (300, 238, 402, 84), (350, 222, 394, 90), (395, 232, 378, 74), (425, 268, 345, 40)]
def bone(x, y, z):
    px, py, a = 700 - y * SY, 825 - z * S + UPHEAD, abs(x)
    if px > 318 and py < 262 + (px - 318) * .3 and a < .12 + (px - 318) / 260: return "Dark" if a > .12 else "Moss"
    if px > 398: return "Dark"
    if py > 372 and px > 200 or 418 < py and px < 90: return "IvoryDeep"
    return "Ivory"
skull = hull([(Y(a), H(b), H(t), w / S) for a, t, b, w in rows], e, bone, power=2.7)
m.part("Face", (0, Y(385), H(345)))
EYE_ = ["S S S . . . . .", "S I I I S S . .", "S I I K I I S .", "S I I K I I S S", ". S I K I I S S", ". . S S S S . ."]      # back to front
eyes(m, "Face", skull, e, at=(.62, Y(290), H(302)), out=(.93, .36, .08), size=.62, pattern=[" ".join(q.split()[::-1]) for q in EYE_], colors={"S": "Shade", "I": "Iris", "K": "Ink"})
flatten("Face", .2)
for q in (1, -1): m.grid("Face", {(0, 0, 0): "Shade"}, (.12, .16, .14), Matrix.Translation((q * .27 - .06, Y(62), H(408))))
m.grid("Face", skull, E3)
ear = flat([(0, -.16), (0, .16), (.4, .36), (.9, .3), (1.5, 0), (.9, -.24), (.4, -.3)], e, lambda a, b: "IvoryDeep" if abs(b) < .12 and .2 < a < .8 else "Ivory", 2)
both_sides(m, "Ear", (.45, Y(380), H(285)), ear, E3, frame((.45, Y(375), H(285)), (.62, -.72, .32), (0, .4, 1)))

# ---- leaf antlers: two boughs each side, with leaflets, and lanterns on the lower one
g = .16; G3 = (g, g, g)
def bough(points, leaflets):
    cells = sweep(points, g, lambda t: "Dark" if t < .25 else "Moss"); P3 = [Vector(p[:3]) for p in points]; lens = [0]
    for a, b in zip(P3, P3[1:]): lens.append(lens[-1] + (b - a).length)
    for t, d in leaflets:
        want = t * lens[-1]; i = next(i for i in range(len(P3) - 1) if want <= lens[i + 1] + 1e-6); at = P3[i].lerp(P3[i + 1], (want - lens[i]) / (lens[i + 1] - lens[i])); d = Vector(d).normalized()
        for b, v in sweep([(*at, 1), (*(at + d * .3), 1), (*(at + d * .38), 2), (*(at + d * .62), 2), (*(at + d * .8), 1)], g, lambda t: "LeafDeep" if t < .4 else "Light").items(): cells.setdefault(b, v)
    return cells
UP, FRONT, BACK = (.1, .15, 1), (.1, .75, .75), (.5, -.9, -.1)      # leaflets stand off the bough, with air between them
antler = {**bough([(.3, Y(365), H(240), 2), (.8, Y(430), H(160), 2), (1.6, Y(560), H(100), 2), (2.6, Y(740), H(66), 1.6)], [(.3, FRONT), (.56, UP), (.8, UP), (.46, BACK), (.7, BACK), (1, (.4, -.8, .35))]),
          **bough([(.8, Y(430), H(160), 2), (1.8, Y(570), H(172), 2), (2.7, Y(730), H(168), 2), (3.5, Y(880), H(110), 1.6)], [(.45, UP), (.72, UP), (1, (.4, -.6, .6))])}
m.part("RightAntler", (.3, Y(365), H(240))); m.grid("RightAntler", antler, G3); m.part("LeftAntler", (-.3, Y(365), H(240))); m.grid("LeftAntler", mirrored(antler), G3)
f_ = .18
def lantern(name, at, parent, order, stem=.45):
    """A faceted amber fruit on a stem. at: where the stem starts, on the right side."""
    cells = {}; top = -round(stem / f_)
    for k in range(top, 1): cells.update({(i, j, k): "Moss" for i in (0,) for j in (0,)})
    shape = [(1, "Dark"), (2, "Amber"), (2, "AmberLight"), (2, "AmberLight"), (2, "Amber"), (1, "AmberDeep")]
    for n, (w, col) in enumerate(shape):
        for i in range(-w, w):
            for j in range(-w, w):
                a, b = max(i, -1 - i), max(j, -1 - j)
                if n in (1, 4) and a + b == 2: continue
                cells[i, j, top - 1 - n] = "Amber" if col == "AmberLight" and a + b == 2 else col
    for sd, q in (("Right", 1), ("Left", -1)):
        f = Matrix.Translation(Vector((q * at[0], at[1], at[2]))); m.part(sd + name, (q * at[0], at[1], at[2])); m.grid(sd + name, cells, (f_, f_, f_), f); FRUIT.append((sd + name, parent.replace("Side", sd), order + (q < 0) * .5))
lantern("Fruit1", (2.3, Y(660), H(172)), "SideAntler2", 1.0, .6); lantern("Fruit2", (3.1, Y(805), H(142)), "SideAntler3", 1.7, .7)

# ---- leaves
def leaf(long, wide, tone, lobes=0):
    """A pointed leaf: a light rib one block wide, and one half lighter than the other. lobes: cuts in the edge, like a fern."""
    A, B = ("Light", "Leaf") if tone == "light" else ("Leaf", "LeafDeep"); n = round(long / LG); cells = {}
    for i in range(n):
        t = (i + .5) / n; w = wide / 2 * (math.sin(math.pi / 2 * min(1, .1 + t / .4)) if t < .4 else 1 - ((t - .4) / .6) ** 1.35); q = int(w / LG)
        if lobes and .2 < t < .85 and (t * lobes) % 1 > .72: q = int(q * .62)
        for j in range(-q, q + 1): cells[i, j, 0] = "Pale" if j == 0 and .06 < t < .86 else A if j >= 0 else B
    return cells
LG = .2
def grow(name, foot, tip, wide, tone, order, out=(1, 0, .35), lift=None, lobes=0, pair=True):
    """foot and tip: (x, pixel y, pixel z). out: the way its face looks. lift: the way the wave pushes it."""
    a = Vector((foot[0], Y(foot[1]), Z(foot[2]))); b = Vector((tip[0], Y(tip[1]), Z(tip[2]))); d = (b - a).normalized(); f = frame(a, d, Vector(out).cross(d)) @ Matrix.Translation((0, -LG / 2, 0))
    axis = d.cross(Vector(lift or out)).normalized(); y = a.y; parent = "Body" if y > -.6 else "Spine1" if y > -3.4 else "Spine2"
    cells = leaf((b - a).length, wide, tone, lobes); scale = (LG, LG, .2)
    if pair: both_sides(m, name, a, cells, scale, f); LEAVES.extend([("Right" + name, parent, axis, order), ("Left" + name, parent, Vector((axis.x, -axis.y, -axis.z)), order + .35)])
    else: m.part(name, a); m.grid(name, cells, scale, f); LEAVES.append((name, parent, axis, order))
UPOUT = (.7, 0, 1)
grow("Ruff1", (.35, 412, 285), (1.25, 590, 240), 1.1, "mid", 0, (.45, .2, .9), (.2, 0, 1)); grow("Ruff2", (.42, 412, 385), (1.4, 585, 420), 1.2, "light", .8, (.8, .3, .5), (.6, 0, 1))
grow("Fin1", (.85, 590, 630), (2.0, 770, 815), 1.55, "light", 2.4, (.9, .2, .5), UPOUT, 3); grow("Fin2", (.75, 455, 640), (2.2, 440, 815), 1.4, "mid", 1.8, (.6, .75, .4), UPOUT, 3)
grow("Crest1", (0, 610, 500), (0, 800, 345), 1.15, "mid", 3, (1, 0, 0), (0, 1, .6), pair=False); grow("Crest2", (0, 790, 510), (0, 985, 375), 1.1, "light", 4.2, (1, 0, 0), (0, 1, .6), pair=False)
grow("Plume", (.4, 905, 540), (1.75, 1190, 300), 1.55, "light", 5.4, (.85, .1, .5), (0, .4, 1), 3); grow("Rear", (.4, 960, 600), (1.5, 1110, 815), 1.5, "mid", 6.6, (1, .2, .3), UPOUT, 3)
lantern("Fruit3", (.72, Y(850), Z(585)), "Spine1", 3.2, .7)

# ---- the tail: a fern spiral in rings, each its own part
t_ = .23; start = Vector((Y(1130), Z(636))); R0, R1, TURNS = 1.6, .36, 1.3
def coil(n):
    pts = [(start.x, start.y, .4)]; mid = start + Vector((-.55, R0))
    for i in range(n + 1):
        t = i / n; a = -math.pi / 2 - math.tau * TURNS * t; q = R1 + (R0 - R1) * (1 - t) ** 1.15; pts.append((mid.x + q * math.cos(a), mid.y + q * math.sin(a), .4 - .18 * t))
    return Line(pts)
tail = coil(72); step = tail.long / COILS; lo = -9
rings = {j: {} for j in range(COILS)}
for (i, j, k), v in solid(lambda x, y, z: tail.near(y, z)[0] < .7, (-.7, start.x - 4, start.y - .8), (.7, start.x + .6, start.y + 4.6), t_, "Leaf").items():
    x, y, z = (i + .5) * t_, (j + .5) * t_, (k + .5) * t_; d, u, q, up = tail.near(y, z); n = min(COILS - 1, int(u / step)); part = u / step - n; full = q * (.86 + .3 * part)
    if (abs(x) / full) ** 2.4 + (d / full) ** 2.4 <= 1: rings[n][i, j, k] = "Deep" if part > .7 else "Moss" if up < -q * .1 else "Dark"
seen = {b[1:] for q in rings.values() for b in q}; loose = {(j, k) for j, k in seen if sum(o in seen for o in ((j + 1, k), (j - 1, k), (j, k + 1), (j, k - 1))) < 2}      # no stray single blocks
rings = {n: {b: v for b, v in q.items() if b[1:] not in loose} for n, q in rings.items()}
for n in range(COILS):
    at = tail.point(n * step); name = f"Coil{n + 1}"; k = t_ * (1 + .0006 * (n + 1)); m.part(name, (0, at.x, at.y)); q = tail.near(at.x, at.y)[2] * .8
    core = solid(lambda x, y, z: x * x + (y - at.x) ** 2 + (z - at.y) ** 2 < q * q, (-1, at.x - 1, at.y - 1), (1, at.x + 1, at.y + 1), t_, "Dark")      # a joint inside the ring before, so no gap opens
    m.grid(name, {**core, **rings[n]}, (k, k, k), Matrix.Translation((0, at.x * -.0006 * (n + 1), at.y * -.0006 * (n + 1))))
