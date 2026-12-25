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
GLARE = {"RightGlare": Vector((0, 1, 0)), "LeftGlare": Vector((0, 1, 0))}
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
                 hinge("Live" + name[-1], "Plug" + name[-1], -Y, [], slides=[(-WAY[name], 1.6, 0, glow(1.62 + i * .05, on))]),
                 hinge("Stare" + name[-1], "Plug" + name[-1], -Y, [], slides=[(-UPS[name], .4, 0, glow(1.66 + i * .05, on - .05))]),
                 hinge("Band" + name[-1], name + "3", -Y, [], slides=[(-BAND[name], .52, 0, glow(1.55 + i * .04, on - .1))])]
    for side, k in (("Right", 1), ("Left", -1)):
        fins += [hinge(side + "Glare", "Body", Y, [], slides=[(-GLARE[side + "Glare"], 1.7, 0, glow(1.8, 2.88))]),
                 hinge(side + "Circuit", "Body", Y, [], slides=[(Vector((-.9 * k, .1, -.42)), 1.7, 0, glow(1.5, 2.98))])]
    fins += [hinge("BackCircuit", "Body", Y, [], slides=[(Vector((0, .8, -.6)), 1.6, 0, glow(1.44, 3.04))]), hinge("Power", "Body", Y, [], slides=[(-FACING, .6, 0, glow(1.98, 2.74))]),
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


m = StudModel("Blackout", [("Dome", "46297A", True), ("DomeDeep", "372062", True), ("DomeLight", "5A36A0", True), ("Dark", "1B0F30", False), ("Violet", "7B3FE0", True), ("LilacDeep", "A98BEE", True),
    ("Lilac", "C6B0F7", True), ("LilacLight", "E4D8FC", True), ("Cable", "3A2558", True), ("CableDeep", "2A1A42", True), ("Plug", "42306A", True), ("PlugDeep", "2A1A42", True),
    ("Pink", "FF2FA6", False), ("Hot", "FF8ADB", False), ("Button", "2A1650", False), ("White", "FFD9F4", False)], OUT)


def bar(a, b, wide, n, color, deep=None, side=None):
    """A row of n blocks from a to b, with its frame. color: one name, or one per block. side: the way its width goes. deep: its thickness."""
    a, b = Vector(a), Vector(b); d = b - a; deep = deep or wide; side = Vector(side) if side else d.cross(Vector((0, 0, 1)) if abs(d.normalized().z) < .8 else Vector((0, 1, 0)))
    return {(i, 0, 0): color if isinstance(color, str) else color[i] for i in range(n)}, (d.length / n, wide, deep), frame(a, d, side) @ Matrix.Translation((0, -wide / 2, -deep / 2))


def box(at, size, color, f=Matrix.Identity(4)): return {(0, 0, 0): color}, size, f @ Matrix.Translation([a - b / 2 for a, b in zip(at, size)])
def disc(d, low, thick, color, f): return [box((0, 0, low + thick / 2 - .01 * n), (d, d * .4142, thick), color, f @ Matrix.Rotation(math.radians(45 * n), 4, "Z")) for n in range(4)]      # bars turned by 45 degrees make a round plate


# ---- the dome: one block grid in rounded steps, on top of a black face
c, h = 1.3, 1.2; m.part("Head", PIVOT); dome = {}
for k, (row, color) in enumerate((((5, 5, 7, 7, 7, 5, 3), "Dark"), ((3, 5, 7, 7, 7, 5, 3), "DomeDeep"), ((3, 5, 7, 7, 7, 5, 3), "DomeDeep"), ((0, 3, 5, 5, 5, 3, 0), "Dome"), ((0, 0, 3, 3, 3, 0, 0), "DomeLight")), -1):
    for j, w in enumerate(row, -3): dome.update({(i, -j, k): color for i in range(-(w // 2), w // 2 + 1) if w})
m.grid("Head", dome, (c, c, h), Matrix.Translation((-c / 2, -c / 2, 0)))
def skin_(turn, z):
    """A point on the smooth dome that the steps follow. turn: 0 at the front, in degrees."""
    r = 4.75 * math.sqrt(max(0, 1 - (z / 5.15) ** 2)); a = math.radians(turn); return Vector((math.sin(a) * r, math.cos(a) * r, z))

# ---- the power button: a dark round plate on the slope, and the big symbol that can sink into it
right = Vector((1, 0, 0)); up = FACING.cross(right); up = up if up.z > 0 else -up; at = FACING * 4.75
plane = Matrix((-right, up, FACING)).transposed().to_4x4(); plane.translation = at
for q in disc(5.1, -2., 2.12, "Button", plane): m.grid("Head", *q)
m.part("Power", at); R = 1.72
for n in range(7):                                             # an open ring of straight bars, and the line
    m.grid("Power", *box((0, -R, .2 + .015 * (n % 2)), (1.62, .72, .5), "Pink", plane @ Matrix.Rotation(math.radians((n - 3) * 45), 4, "Z")))
m.grid("Power", *box((0, 1.15, .24), (.74, 2.5, .56), "Hot", plane))

# ---- angry eyes, flat on the face
for name, k in (("RightGlare", 1), ("LeftGlare", -1)):
    m.part(name, Vector((1.6 * k, 4.5, -.6))); g = MIRROR if k < 0 else Matrix.Identity(4); f = g @ Matrix.Translation((1.75, 4.6, -.42)) @ Matrix.Rotation(math.radians(-24), 4, "Y")
    for q in (box((0, 0, 0), (2.6, .36, .7), "Pink", f), box((.12, 0, -.42), (1.6, .33, .5), "Pink", f), box((.1, .1, -.1), (1.6, .36, .5), "White", f)): m.grid(name, *q)

# ---- glowing cracks: straight bars along the dome, from the rim to the button
def circuit(part, pivot, lines):
    m.part(part, pivot)
    for a, b in lines:
        A, B = skin_(*a), skin_(*b); out = (A + B).normalized(); d = (B - A).normalized(); m.grid(part, *bar(A - d * .12, B + d * .12, .34, 1, "Pink", .7, d.cross(out)))
FLANK = [((72, 1.3), (62, 2.7)), ((62, 2.7), (92, 3.3)), ((92, 3.3), (118, 2.6)), ((118, 2.6), (124, 1.3)), ((92, 3.3), (100, 4.6)), ((46, 1.5), (62, 2.7))]
circuit("RightCircuit", (2, 0, 2), FLANK); circuit("LeftCircuit", (-2, 0, 2), [((-a[0], a[1]), (-b[0], b[1])) for a, b in FLANK])
circuit("BackCircuit", (0, -2, 2), [((172, 1.3), (186, 2.8)), ((186, 2.8), (172, 4.3))])

# ---- the umbrella edge and the frill under it, both made of petals that overlap
m.part("Brim", (0, 0, 1.4)); m.part("Frill", (0, 0, -1)); COUNT = 12
for q in range(COUNT):
    a = math.tau * q / COUNT; out = Vector((math.sin(a), math.cos(a), 0)); side = Vector((out.y, -out.x, 0)); top, low, wide = brim(min(a, math.tau - a)); odd = q % 2; push = .12 * odd; low = min(low, top - .8)
    P = [out * (4.35 + push) + Z_UP * (top + .15), out * (wide + .1 + push) + Z_UP * (low + .55), out * (wide + .75 + push) + Z_UP * (low - (.55 if odd else .1))]
    m.grid("Brim", *bar(P[0], P[1], 2.75, 1, ("Violet", "LilacDeep")[odd], .5, side)); m.grid("Brim", *bar(P[1] + (P[1] - P[2]) * .12, P[2], 2.5 if odd else 3., 1, ("Lilac", "LilacLight")[odd], .46, side))
for q in range(10):
    a = math.tau * (q + .5) / 10; out = Vector((math.sin(a), math.cos(a), 0)); side = Vector((out.y, -out.x, 0)); odd = q % 2
    m.grid("Frill", *bar(out * 2.7 + Z_UP * (FRILL_TOP - .1), out * (4.3 if odd else 3.9) + Z_UP * (FRILL_LOW + (.0 if odd else .55)), 1.75 if odd else 2.3, 1, ("Lilac", "LilacLight")[odd], .46, side))

# ---- cables: many short pieces along a smooth curve, a pink band, then a plug with angry eyes and two prongs
WAY, BAND, UPS = {}, {}, {}; PIECES = 6
for name, line in LINES.items():
    m.part(name, line[0]); n = name[-1]; right = Vector((1, 0, 0))
    for k in range(PIECES):
        a, b = along(line, k / PIECES), along(line, (k + 1) / PIECES); d = (b - a).normalized(); w = 1.12 - .04 * k + .02 * (k % 2); m.grid(name, *bar(a - d * .22, b + d * .22, w, 1, ("CableDeep", "Cable")[k % 2], w, right))
    mid = along(line, .66); way = (along(line, .7) - along(line, .62)).normalized(); BAND[name] = way
    m.grid(name, *bar(mid - way * .85, mid - way * .12, 1.42, 1, "Plug", 1.42, right)); m.part("Band" + n, mid); m.grid("Band" + n, *bar(mid - way * .2, mid + way * .25, 1.26, 1, "Pink", 1.26, right))
    end = line[-1]; way = (line[-1] - line[-5]).normalized(); WAY[name] = way; up = right.cross(way).normalized(); up = up if up.z > 0 else -up; UPS[name] = up
    for part in ("Plug", "Live", "Stare"): m.part(part + n, end)
    m.grid("Plug" + n, *bar(end - way * .2, end + way * .7, 1.6, 1, "PlugDeep", 1.5, right)); m.grid("Plug" + n, *bar(end + way * .55, end + way * 2.5, 2.3, 1, "Plug", 1.9, right))
    for k in (-1, 1):
        m.grid("Live" + n, *bar(end + way * 2.2 + right * .55 * k, end + way * 3.9 + right * .55 * k, .5, 1, "Hot", .5, right))
        spot = end + way * 1.5 + up * .9 + right * .52 * k; m.grid("Stare" + n, *bar(spot - right * .4 * k + way * .18, spot + right * .4 * k - way * .18, .4, 1, "Pink", .3, way))
