"""Blackout, a dark jellyfish with a glowing power button and four plug-tipped cables. Sheet 09-Secret-and-Forgotten/76-78-Secret.png, row 1."""
BEATS = 4                                 # one loop: two calm pulses, a power cut, then everything snaps back on with one big pulse
PIVOT = Vector((0, 0, 0))                 # the Head's origin, to get back to this file's own coordinates
# Cables, from the body to the plug: (x, y, z) in studs. Each hangs at its own height, so all four show from the side.
CABLES = {"CableA": [(2.2, -.8, -1.0), (2.8, -1.9, -2.9), (3.5, -3.7, -3.5), (4.0, -5.6, -2.6), (4.3, -7.2, -1.5)],
          "CableB": [(-2.2, -.8, -1.0), (-2.8, -1.7, -3.2), (-3.5, -3.4, -4.3), (-4.0, -5.4, -3.8), (-4.3, -7.1, -3.0)],
          "CableC": [(.9, -.3, -1.0), (1.1, -.9, -3.7), (1.3, -2.4, -5.4), (1.45, -4.5, -5.8), (1.5, -6.5, -5.1)],
          "CableD": [(-.9, -.3, -1.0), (-1.1, -.6, -4.0), (-1.3, -1.8, -6.2), (-1.45, -3.8, -7.1), (-1.5, -5.8, -6.8)]}
def curve(pts, n=60):
    """A smooth line through the points, as n + 1 evenly spaced points."""
    P = [Vector(p) for p in pts]; P = [P[0] * 2 - P[1], *P, P[-1] * 2 - P[-2]]; fine = []
    for a, b, d, e in zip(P, P[1:], P[2:], P[3:]):
        for k in range(40): t = k / 40; fine.append(.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3))
    fine.append(P[-2]); walk = [0]
    for a, b in zip(fine, fine[1:]): walk.append(walk[-1] + (b - a).length)
    out = []; k = 0
    for i in range(n + 1):
        w = walk[-1] * i / n
        while k < len(fine) - 2 and walk[k + 1] < w: k += 1
        out.append(fine[k].lerp(fine[k + 1], min(1, (w - walk[k]) / (walk[k + 1] - walk[k] or 1))))
    return out
LINES = {n: curve(p) for n, p in CABLES.items()}
def along(line, t): t = min(.9999, max(0, t)) * (len(line) - 1); i = int(t); return line[i].lerp(line[i + 1], t - i)

DOME, HIGH = 4.5, 4.7                     # half width and height of the dark dome
def brim(turn):
    """The umbrella edge. turn: 0 at the front. It lifts over the eyes. Returns the top z, the low z and the radius there."""
    a = abs(turn); side = smooth_((a - .6) / .75); back = smooth_((a - 1.) / 1.); wave = math.cos(10 * turn + math.pi)
    return 1.95 - .5 * side, 1.3 - 1.8 * side - .55 * back - .28 * wave * (.4 + .6 * side), 4.62 + .85 * side + .22 * wave * side
def smooth_(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
FRILL_TOP, FRILL_LOW = -1.1, -3.1
GLARE = {"RightGlare": Vector((.47, .88, 0)).normalized(), "LeftGlare": Vector((-.47, .88, 0)).normalized()}
TILT = math.radians(50); FACING = Vector((0, math.cos(TILT), math.sin(TILT)))          # where the power button looks


def KIND(r):
    """The dome is stiff. Two round skins open and close under it, and the cables wave from base to plug all the time.
    Lights are pieces that sink into something dark: that is how they go out."""
    X, Y, Z, hinge, limb, path, rig = r["X"], r["Y"], r["Z"], r["hinge"], r["limb"], r["path"], r["SeaRig"]
    glow = lambda off, on: path(BEATS, (0, 0), (off, 0), (off + .1, 1), (on, 1), (on + .07, -.12), (on + .3, 0))
    squeeze = path(BEATS, (0, 0), (.32, .6), (1, 0), (1.32, .6), (1.9, 0), (2.62, -.4), (2.98, 1.35), (3.75, 0))
    lift = path(BEATS, (0, -.1), (.5, .45), (1.05, -.1), (1.5, .4), (2.6, -1.5), (3.15, 1.7), (3.95, -.1))
    surge = path(BEATS, (0, 0), (1.6, 0), (2.6, -.5), (3.12, .8), (3.9, 0))
    nod = path(BEATS, (0, 0), (1.6, 0), (2.55, -9), (3.0, 9), (3.6, -2), (3.98, 0))
    limp = path(BEATS, (0, 0), (1.7, 0), (2.6, 1), (2.95, 1), (3.15, -1), (3.4, .7), (3.65, -.3), (3.95, 0))
    fins = []
    for i, name in enumerate(CABLES):
        m = 1 if CABLES[name][0][0] > 0 else -1; f = limb(name, "Body", -Y, [(X, 5, 2.6, 0), (Z, 4 * m, 2.6 * m, 1.6)], bones=4, lag=.95, delay=i * 1.35)
        for j, b in enumerate(f["bones"]): b["moves"].append((X, (5, 6, 7, 9)[j], j * .42 + i * .1, limp))
        on = 3.22 + i * .05
        fins += [f, hinge("Plug" + name[-1], name + "4", -Y, [(X, 7, i * 1.35 + 3.6), (Z, 6 * m, i * 1.35 + 5)]),
                 hinge("Live" + name[-1], "Plug" + name[-1], -Y, [], slides=[(-WAY[name], 1.07, 0, glow(1.62 + i * .05, on))]),
                 hinge("Band" + name[-1], name + "3", -Y, [], slides=[(-BAND[name], .56, 0, glow(1.55 + i * .04, on - .1))])]
    for side, k in (("Right", 1), ("Left", -1)):
        fins += [hinge(side + "Glare", "Body", Y, [], slides=[(-GLARE[side + "Glare"], .8, 0, glow(1.8, 2.88))]),
                 hinge(side + "Circuit", "Body", Y, [], slides=[(Vector((-.9 * k, .1, -.42)), 1.0, 0, glow(1.5, 2.98))])]
    fins += [hinge("BackCircuit", "Body", Y, [], slides=[(Vector((0, .8, -.6)), 1.0, 0, glow(1.44, 3.04))]), hinge("Power", "Body", Y, [], slides=[(-FACING, .5, 0, glow(1.98, 2.74))]),
             *r["ring"]("Brim", "Body", -Z, Y, 30, 8, [(12, 0, squeeze), (12, .4, squeeze)]), *r["ring"]("Frill", "Body", -Z, Y, 40, 8, [(15, .5, squeeze), (17, 1.0, squeeze)])]

    fit, pose, old = rig._fit, rig._pose, rig._weights
    def mine(self, p): return p - self.parts["Head"].location + PIVOT
    def _fit(self):                                                                # joints sit on the cables and on the edge of the dome, not on straight lines
        fit(self); base = self.parts["Head"].location - PIVOT; new = []
        for name, parent, at, face, size in self.bones:
            if name[:-1] in LINES: at = base + along(LINES[name[:-1]], (int(name[-1]) - 1) / 4)
            if name[:-2] in ("Brim", "Frill"):
                q = math.tau * (int(name[-2]) - 1) / 8; d = Vector((-math.sin(q), math.cos(q), 0)); s = "AB".index(name[-1]) / 2
                if name[0] == "B": t, l, w = brim(q if q < math.pi else math.tau - q); at = base + d * (4.4 + (w - 4.4) * s) + Z * (t + (l - t) * s)
                else: at = base + d * (2.4 + 1.8 * s) + Z * (FRILL_TOP + (FRILL_LOW - FRILL_TOP) * s)
            new.append((name, parent, at, face, size))
        self.bones = new
    def weights(self, part, p):
        q = mine(self, p)
        if part in LINES:
            line = LINES[part]; t = min(range(len(line)), key=lambda i: (line[i] - q).length_squared) / (len(line) - 1)
            hold = r["smooth"](t / .16); w = {k: v * hold for k, v in self._along(t, [0, .25, .5, .75, 1], [part + str(j) for j in (1, 2, 3, 4)]).items()}; w["Body"] = 1 - hold
        elif part in ("Brim", "Frill"):
            turn = math.atan2(-q.x, q.y); low, top = (brim(abs(turn))[1], brim(abs(turn))[0]) if part == "Brim" else (FRILL_LOW, FRILL_TOP)
            x = min(1.999, max(0, (top - q.z) / (top - low) * 2)); j = int(x); k = x - j; turn = turn / math.tau * 8 % 8; i = int(turn); t = r["smooth"](turn - i); w = {}
            for share, n in ((1 - t, i % 8 + 1), (t, (i + 1) % 8 + 1)):
                for b, v in ((f"{part}{n}{'A' if j else ''}" if j else "Body", 1 - k), (f"{part}{n}{'AB'[j]}", k)): w[b] = w.get(b, 0) + v * share
        else: return old(self, part, p)
        w = {k: v for k, v in w.items() if v > .001}; total = sum(w.values()); return {k: v / total for k, v in w.items()}
    def _pose(self, u, beats, strength):
        q, move, slide = pose(self, u, beats, strength); x = math.tau * beats * u; move.z += lift(x); move.y += surge(x); q["Body"] = Quaternion(X, math.radians(nod(x))) @ q["Body"]; return q, move, slide
    Quaternion = r["Quaternion"]; rig._fit, rig._pose, rig._weights = _fit, _pose, weights      # only for this creature
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=1.8, beats=BEATS, bob=.08, roll=2.5, fins=fins)


m = StudModel("Blackout", [("Dome", "46297A", True), ("DomeDeep", "372062", True), ("DomeLight", "5A36A0", True), ("Dark", "1B0F30", True), ("Violet", "7B3FE0", True), ("LilacDeep", "A98BEE", True),
    ("Lilac", "C6B0F7", True), ("LilacLight", "E4D8FC", True), ("Cable", "3A2558", True), ("CableDeep", "2A1A42", True), ("Plug", "42306A", True), ("PlugDeep", "231638", True),
    ("Pink", "FF2FA6", False), ("Hot", "FF8ADB", False), ("Rose", "D41586", False), ("Button", "2A1650", False)], OUT)
c = .4; s = (c, c, c)

# ---- the dome: dark facets, with a black face under it
def facet(x, y, z):
    turn, up = math.atan2(abs(x), y), math.asin(min(1, z / math.sqrt(x * x + y * y + z * z)))
    return ("Dome", "DomeDeep", "DomeLight")[(int(turn / .7) + 2 * int(up / .52)) % 3 if z > .4 else 1]
dome = solid(lambda x, y, z: z > (.4 if y > 1.2 else 0) and (x * x + y * y) / DOME ** 2 + (z / HIGH) ** 2 <= 1 and Vector((x, y, z)).dot(FACING) < 3.8, (-5, -5, 0), (5, 5, 5), c, facet)
face = solid(lambda x, y, z: (x / 3.7) ** 2 + (y / 4.0) ** 2 <= 1 - (max(0, abs(z + .1) - .7) / 1.7) ** 2 * .9 and -2 < z, (-4, -4.4, -2), (4, 4.4, .4), c, "Dark")
m.part("Head", PIVOT); m.grid("Head", {**face, **dome}, s)

# ---- the power button: a flat dark plate set into the dome, and the big symbol that can sink into it
right = Vector((1, 0, 0)); up = FACING.cross(right); up = up if up.z > 0 else -up; e = .2
at = FACING * 4.2; plane = Matrix((-right, up, FACING)).transposed().to_4x4(); plane.translation = at
m.grid("Head", {(i, j, 0): "Button" for i in range(-7, 7) for j in range(-7, 7) if (i + .5) ** 2 + (j + .5) ** 2 < 42}, (.35, .35, .7), plane @ Matrix.Translation((0, 0, -.7)))
def symbol(i, j):
    far = math.hypot(i, j); return 5.4 < far < 8.5 and not (abs(i) <= 4 and j > 0) or abs(i) <= 1 and 1 <= j <= 10
shape = {(i, j) for i in range(-10, 11) for j in range(-10, 12) if symbol(i, j)}
halo = {(i + a, j + b) for i, j in shape for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))}
low = plane @ Matrix.Translation((-e / 2, -e / 2 - .16, 0))
m.part("Power", at); m.grid("Power", {(i, j, 0): "Pink" for i, j in halo}, (e, e, .28), low @ Matrix.Translation((0, 0, -.2))); m.grid("Power", {(i, j, 0): "Hot" for i, j in shape}, (e, e, .3), low @ Matrix.Translation((0, 0, -.12)))

# ---- angry eyes
ANGRY = ["PP..........", "PHPP........", "PHHHPP......", "PHHHHHPP....", ".PHHHHHHPP..", ".PHHHHHHHHPP", "..PPHHHHHHHP", "....PPPPPPPP"]
for name, out in GLARE.items():
    k = 1 if name[0] == "R" else -1; e_ = .2; w, h = len(ANGRY[0]) * e_, len(ANGRY) * e_; side = Vector((0, 0, 1)).cross(out); spot = Vector((out.x * 3.8, out.y * 4.05, -.4))
    f = Matrix((side, Vector((0, 0, 1)), out)).transposed().to_4x4(); f.translation = spot
    # side points to the creature's left for both eyes, so the right one is drawn the other way round
    cells = {((i if k < 0 else len(ANGRY[0]) - 1 - i), len(ANGRY) - 1 - j, 0): {"P": "Pink", "H": "Hot"}[ch] for j, row in enumerate(ANGRY) for i, ch in enumerate(row[::-1]) if ch != "."}
    m.part(name, spot); m.grid(name, cells, (e_, e_, .5), f @ Matrix.Translation((-w / 2, -h / 2, -.28)))

# ---- circuit lines: straight bars that lie on the dome. Points are (degrees around from the front, degrees up)
def skin(turn, high): a, b = math.radians(turn), math.radians(high); return Vector((math.sin(a) * math.cos(b) * DOME, math.cos(a) * math.cos(b) * DOME, math.sin(b) * HIGH))
def circuit(part, pivot, lines, flip=False):
    m.part(part, pivot)
    for line in lines:
        P = [skin(*p) for p in line]; P = [Vector((-p.x, p.y, p.z)) for p in P] if flip else P
        for n, (a, b) in enumerate(zip(P, P[1:])):
            d = b - a; out = (a + b).normalized(); side = out.cross(d).normalized(); out = d.cross(side).normalized(); f = Matrix((d.normalized(), side, out)).transposed().to_4x4(); f.translation = a - d.normalized() * .17
            m.grid(part, {(0, 0, 0): "Pink"}, (d.length + .34, .36, .54 + n * .012), f @ Matrix.Translation((0, -.18, -.3)))
FLANK = [[(42, 38), (60, 32), (76, 46), (100, 38), (108, 12)], [(76, 46), (88, 66)], [(100, 38), (126, 48)], [(60, 32), (64, 12)]]
circuit("RightCircuit", (2, 0, 2), FLANK); circuit("LeftCircuit", (-2, 0, 2), FLANK, True)
circuit("BackCircuit", (0, -2, 2), [[(180, 74), (172, 58), (188, 44), (176, 30), (180, 12)], [(188, 44), (214, 34), (216, 14)], [(172, 58), (148, 60)]])

# ---- the umbrella edge and the frill under it, both in points
def edge(x, y, z):
    turn = math.atan2(x, y); top, low, wide = brim(turn); t = (top - z) / (top - low)
    if not -.12 < t < 1: return None
    if abs(math.hypot(x, y) - (4.4 + (wide - 4.4) * max(0, t) ** .8)) > .36: return None
    return "LilacLight" if t > .78 else "Lilac" if t > .45 else "LilacDeep" if t > .18 else "Violet"
m.part("Brim", (0, 0, 1.4)); m.grid("Brim", solid(lambda *p: True, (-6, -6, -1.8), (6, 6, 2.4), c, edge), s)
def frill(x, y, z):
    turn = math.atan2(x, y); t = (FRILL_TOP - z) / (FRILL_TOP - FRILL_LOW); far = math.hypot(x, y); petal = abs(math.sin(5 * turn))
    if t < 0 or t > .5 + .5 * petal ** .7 or abs(far - (2.5 + 1.75 * t)) > .42: return None
    return "LilacLight" if t > .36 + .5 * petal ** .7 else "Lilac" if petal > .5 else "LilacDeep"
m.part("Frill", (0, 0, -1)); m.grid("Frill", solid(lambda *p: True, (-5, -5, -3), (5, 5, -.8), c, frill), s)

# ---- cables: a ribbed hose of short square rings, then a plug with a face on every side
def box(part, f, wide, tall, a, b, name, n=2):
    """A box around the middle line, from a to b along it."""
    m.grid(part, {(i, j, 0): name for i in range(-n // 2, n // 2) for j in range(-n // 2, n // 2)}, (wide / n, tall / n, b - a), f @ Matrix.Translation((0, 0, a)))
def facing(at, way, roll=0.):
    side = Vector((1, 0, 0)); side = (side - way * side.dot(way)).normalized(); up = way.cross(side); a = math.radians(roll)
    f = Matrix((side * math.cos(a) + up * math.sin(a), up * math.cos(a) - side * math.sin(a), way)).transposed().to_4x4(); f.translation = at; return f
WAY, BAND = {}, {}; RINGS = 13
LOOK = ["H.....H", "HH...HH", ".HH.HH."]
for name, line in LINES.items():
    m.part(name, line[0]); long = sum((b - a).length for a, b in zip(line, line[1:])); step = long / RINGS
    for k in range(RINGS):
        t = (k + .5) / RINGS; at = along(line, t); way = (along(line, t + .5 / RINGS) - along(line, t - .5 / RINGS)).normalized()
        w = (1.12 if k % 2 else .96) * (1.12 - .12 * t); reach = step * (.5 if k % 2 else .68); box(name, facing(at, way), w, w, -reach, reach, "Cable" if k % 2 else "CableDeep")
    t = .625; at = along(line, t); way = (along(line, t + .03) - along(line, t - .03)).normalized(); BAND[name] = way; n = name[-1]
    box(name, facing(at, way), 1.42, 1.42, -.78, -.1, "PlugDeep"); m.part("Band" + n, at); box("Band" + n, facing(at, way), 1.26, 1.26, -.12, .36, "Pink")
    end = line[-1]; way = (line[-1] - line[-5]).normalized(); WAY[name] = way; roll = 24 if line[0].x > 0 else -24; f = facing(end, way, roll)
    m.part("Plug" + n, end); m.part("Live" + n, end)
    box("Plug" + n, f, 1.3, 1.3, -.15, .3, "PlugDeep"); box("Plug" + n, f, 2.2, 1.95, .25, 1.4, "PlugDeep"); box("Plug" + n, f, 1.95, 1.7, 1.35, 2.6, "Plug")
    for k in (-1, 1): m.grid("Live" + n, {(0, 0, 0): "Pink", (0, 0, 1): "Hot"}, (.42, .42, .75), f @ Matrix.Translation((.48 * k - .21, -.21, 2.15)))
    q = .2
    for u, v, deep in ((0, 1, .85), (0, -1, .85), (1, 0, .975), (-1, 0, .975)):                   # a face on each of the four sides, its forehead toward the cable
        o = (f.to_3x3() @ Vector((u, v, 0))); g_ = frame(end + way * 1.95 + o * deep, o.cross(way), -way); g_ = Matrix((-way.cross(o), -way, o)).transposed().to_4x4(); g_.translation = end + way * 2.0 + o * deep
        m.grid("Live" + n, {(i, 2 - j, 0): {"H": "Hot", "P": "Pink"}[ch] for j, row in enumerate(LOOK) for i, ch in enumerate(row) if ch != "."}, (q, q, .16), g_ @ Matrix.Translation((-3.5 * q, -1.5 * q, -.08)))
