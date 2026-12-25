"""Krill Lion, a tiny golden shrimp that thinks it is a lion. Sheet 09-Secret-and-Forgotten/85-87-Forgotten.png, row 1.
Everything is modeled in big units and shrunk to about 3 studs at the very end (SMALL)."""
SMALL = .285
BEATS, SECONDS = 6, 1.35                  # one loop: paddle, shy, ROAR, hold it, drop back, look who saw it
MANE = Vector((0, 2.45, 3.7))             # the middle of the mane, behind the face
PETALS, LOBES = [], []                    # filled while modeling: (part, the axis it folds around, degrees from the chest, layer)
JOINTS = 6                                # bones in a feeler
def curve(pts, n=40):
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
def at_share(line, t): t = min(.9999, max(0, t)) * (len(line) - 1); i = int(t); return line[i].lerp(line[i + 1], t - i)
FEELER = curve([(.3, 3.2, 4.8), (.34, 3.1, 6.2), (.8, 3.4, 7.7), (2.0, 4.1, 8.7), (3.5, 4.9, 8.7), (4.6, 5.6, 7.7), (4.8, 6.0, 6.4), (4.2, 6.1, 5.4), (3.5, 6.1, 5.5)], 60)
FEELERS = {"RightFeeler": FEELER, "LeftFeeler": [Vector((-p.x, p.y, p.z)) for p in FEELER]}


def KIND(r):
    X, Y, Z, hinge, rig, Quaternion = (r[k] for k in ("X", "Y", "Z", "hinge", "SeaRig", "Quaternion")); path = lambda *stops: r["path"](BEATS, *stops); beat = math.tau
    def steady(f): f.steady = True; return f
    calm = path((0, 1), (1.6, 1), (2.2, .12), (4.35, .12), (4.9, .55), (5.6, .8)); proud = path((3.05, 0), (3.35, 1), (4.15, 1), (4.4, 0)); quiver = path((1.9, 0), (2.4, 1), (2.75, 1), (2.95, 0))
    tremble = steady(lambda x: proud(x) * math.sin(9 * x) + .35 * quiver(x) * math.sin(11 * x))
    sway = lambda x: math.sin(x) * calm(x); fins = []

    # ---- mane: folds back flat, then bursts open from the chest up both sides
    fold = path((0, .12), (1.45, .12), (1.7, 0), (2.35, 1), (2.8, 1.05), (3.02, -.52), (3.2, -.2), (3.36, -.3), (4.2, -.27), (4.65, .42), (5.0, .02), (5.35, .15))
    for name, axis, turn, layer in PETALS:
        late = abs(turn) / 180; far = (54, 36)[layer]
        fins.append(hinge(name, "Head", Y, [(axis, far, beat * (.3 * late + .07 * layer), fold), (axis, 4, 2.4 * late + .7 * layer, sway), (axis, 2.2, 2.2 * late + layer, tremble)]))

    # ---- tail: the segments flex one after the other, and the fan snaps open late
    tuck = path((0, 0), (1.6, 0), (1.75, -.08), (2.4, 1), (2.8, 1.06), (3.1, 0)); high = path((0, 0), (2.85, 0), (3.17, 1), (3.4, .72), (4.2, .78), (4.65, -.4), (5.1, .1), (5.5, 0))      # tail between its legs, then held high
    for i in range(6):
        fins.append(hinge(f"Segment{i + 1}", f"Segment{i}" if i else "Body", -Y, [(X, 2.6 + .5 * i, .55 * i + .4), (X, (10, 18, 24, 27, 27, 25)[i], .1 * i, tuck), (X, -(8, 9, 10, 10, 9, 8)[i], .1 * i, high), (Z, 2.2, .5 * i + 1.1, sway)]))
    shut = path((0, .3), (1.6, .3), (2.35, 1), (2.85, 1.05), (3.06, -.24), (3.22, .02), (3.4, -.08), (4.2, -.06), (4.7, .5), (5.1, .24), (5.4, .3))
    for name, normal, turn in LOBES:
        fins.append(hinge(name, "Segment6", Z, [(normal, turn * .74, beat * (.16 + .03 * abs(turn) / 22), shut), (normal, 2.6 * (1 if turn > 0 else -1 if turn < 0 else 0), 1.9 + abs(turn) / 40), (X, 4, 2.6 + abs(turn) / 50), (X, 2, 1 + turn / 40, tremble)]))

    # ---- face: a real jaw, and eyes on stalks that duck and pop up
    jaw = path((0, 0), (.35, -.12), (.7, .05), (1.1, -.12), (1.5, 0), (2.2, .42), (2.82, .46), (3.08, -1.08), (3.3, -.94), (4.15, -1), (4.45, .3), (5.3, .24), (5.7, -.12), (5.85, .05))
    fins.append(hinge("Jaw", "Head", Y, [(X, 27, 0, jaw), (X, 2.4, .8, tremble)]))
    duck = path((0, 0), (1.55, 0), (1.72, -.12), (2.3, 1), (2.8, 1), (3.08, -.4), (3.3, -.12), (4.2, -.16), (4.55, .5), (4.85, 0)); look = path((4.4, 0), (4.72, 1), (4.98, 1), (5.24, -1), (5.5, -1), (5.8, 0))
    for side, k, late in (("Right", 1, 0), ("Left", -1, .4)):
        tilt = Vector((.38 * k, .22, .9)).normalized()
        fins += [hinge(side + "Stalk", "Head", Z, [(X, 5, 1.0 + late, sway), (Y, 5 * k, .3 + late, sway), (X, 20, 0, duck), (Y, 9 * k, 0, duck), (Y, -11, -.35, look), (X, 1.6, late, tremble)], slides=[(tilt * -.62 * SMALL, 1, .1, duck)]),
                 hinge(side + "Ball", side + "Stalk", Z, [(X, 6, 1.9 + late, sway), (Y, 5 * k, 1.2 + late, sway), (X, 26, .3, duck), (Z, 26, -.5, look)])]
        # feelers: slow waves from root to tip. They droop when it is shy, and whip up and out with the roar
        back_ = path((0, 0), (1.2, 0), (1.85, 1.75), (2.82, 1.8), (3.2, 1.2), (3.5, .8), (4.2, .9), (4.75, -.25), (5.2, .1), (5.6, 0)); n = side + "Feeler"
        fins.append(dict(part=n, shape="limb", facing=Z, wave=math.sin, bones=[dict(name=f"{n}{j + 1}", parent=f"{n}{j}" if j else "Head", moves=[
            (X, 4 + 1.6 * j, .75 * j + late), (Y, k * (3 + 1.6 * j), 1.4 + .75 * j + late), (X, (15, 13, 12, 11, 10, 9)[j], .38 * j, back_), (Y, k * (-8, -3, -6, -12, -12, -12)[j], .38 * j, back_), (X, 1.2, .9 * j + late, tremble)]) for j in range(JOINTS)]))
        # legs: a fast paddling wave from back to front. The front ones go up like paws
        paws = path((0, 0), (2.8, 0), (3.12, 1.15), (3.35, .95), (4.2, 1), (4.6, -.1), (4.9, 0)); tight = path((0, 0), (1.6, 0), (2.35, 1), (2.8, 1), (3.0, 0))
        for i in range(5):
            p = -i * 1.05 + (0 if k > 0 else 1.6); row = lambda x, p=p: math.sin(3 * x - p) * calm(x); lift = lambda x, p=p: (.5 + .5 * math.cos(3 * x - p)) * calm(x); bend = lambda x, p=p: math.sin(3 * x - p - .9) * calm(x)
            parent = ("Body", "Segment1", "Segment1", "Segment2", "Segment3")[i]; up = (54, 38, 16, 6, 6)[i]
            fins += [hinge(f"{side}Leg{i + 1}", parent, Vector((k, 0, 0)), [(X, 21, 0, row), (Y, -13 * k, 0, lift), (X, up, .09 * i, paws), (Y, -(20, 18, 14, 10, 8)[i] * k, .09 * i, paws), (Y, 20 * k, 0, tight), (X, 3, i, tremble)]),
                     hinge(f"{side}Foot{i + 1}", f"{side}Leg{i + 1}", -Z, [(X, 19, 0, bend), (Y, 10 * k, 0, lift), (X, -14, .2, paws), (Y, 24 * k, .2, tight)])]

    # ---- the whole body: crouch, rear up and hold, plop down, look around
    fit, pose, old = rig._fit, rig._pose, rig._weights
    rear = path((0, 0), (1.6, 0), (2.35, -9), (2.82, -11), (3.12, 35), (3.34, 29), (4.2, 31), (4.55, -7), (4.8, 2.5), (5.1, 0)); chin = path((0, 0), (1.6, 0), (2.35, -11), (2.82, -13), (3.12, 2), (3.35, -5), (4.2, -3), (4.6, -6), (5.0, 0))
    hop = path((0, 0), (1.6, 0), (2.35, -.75), (2.82, -.85), (3.12, 1.0), (3.4, .7), (4.2, .8), (4.55, -.4), (4.85, .1), (5.2, 0)); turn = path((4.42, 0), (4.76, 27), (5.0, 27), (5.28, -27), (5.52, -27), (5.9, 0))
    back = path((0, 0), (1.6, 0), (2.4, -.6), (2.82, -.7), (3.15, .5), (4.2, .3), (4.7, 0))
    def _fit(self):
        fit(self); base = self.parts["Torso"].location - Vector((0, .2, 2.7)) * SMALL
        def where(n, at):
            if n == "Body": return base + Vector((0, -.4, 2.6)) * SMALL
            return base + at_share(FEELERS[n[:-1]], (int(n[-1]) - 1) / JOINTS) * SMALL if n[:-1] in FEELERS else at
        self.base = base; self.bones = [(n, p, where(n, at), face, size) for n, p, at, face, size in self.bones]
    def weights(self, part, p):
        if part in ("Head", "Torso"): return {"Head" if part == "Head" else "Body": 1.}
        if part not in FEELERS: return old(self, part, p)
        q = (p - self.base) / SMALL; line = FEELERS[part]; near = [math.exp(-(v - q).length_squared / .05) + 1e-9 for v in line]; t = sum(i * v for i, v in enumerate(near)) / sum(near) / (len(line) - 1)
        return {k: v for k, v in self._along(t, [i / JOINTS for i in range(JOINTS + 1)], [part + str(j + 1) for j in range(JOINTS)]).items() if v > .001}
    def _pose(self, u, beats, strength):
        q, move, slide = pose(self, u, beats, strength); x = beat * beats * u; deg = math.radians
        q["Body"] = Quaternion(X, deg(rear(x) + 3 * sway(x) + .7 * tremble(x))) @ Quaternion(Z, deg(2.5 * sway(x - 1))) @ Quaternion(Y, deg(3 * sway(x - .6)))
        q["Head"] = Quaternion(Z, deg(turn(x) - 2 * sway(x - 1.6))) @ Quaternion(X, deg(chin(x) + 3 * sway(x - 1.1) + 1.3 * tremble(x - .6))) @ Quaternion(Y, deg(4 * sway(x - 1.4) - .22 * turn(x)))
        move = Vector((.1 * sway(x - .3), back(x), .24 * sway(x - .4) + hop(x))) * SMALL
        return q, move, slide
    rig._fit, rig._pose, rig._weights = _fit, _pose, weights                       # only for this creature
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=SECONDS, beats=BEATS, bob=0, roll=0, fins=fins)


m = StudModel("KrillLion", [("Cream", "FFF4CC", True), ("Pale", "FFE87C", True), ("Sun", "FFD321", True), ("Gold", "FAB40E", True), ("Honey", "EC960A", True), ("Amber", "C76A06", True), ("Bronze", "9E5208", True), ("Rosy", "FF9A6E", True),
    ("Ink", "1D0F12", False), ("White", "FFFFFF", False), ("Mouth", "5A1414", False), ("Tongue", "F4574F", False), ("Star", "FFFBE8", False), ("Face", "FFEE9E", True)], OUT)
T = Matrix.Translation; I = Matrix.Identity(4); SIDES_ = (("Right", 1, I), ("Left", -1, MIRROR))
def box(part, at, size, name, f=I): m.grid(part, {(0, 0, 0): name}, size, f @ T([a - b / 2 for a, b in zip(at, size)]))
def turned(degrees, axis): return Matrix.Rotation(math.radians(degrees), 4, axis)
def star(part, f, size):
    """A four-pointed star: a cross with a small diamond in the middle."""
    for a, b, h in ((1, .2, .2), (.2, 1, .24)): box(part, (0, 0, 0), (size * a, size * b, h), "Star", f)
    box(part, (0, 0, 0), (size * .42, size * .42, .28), "Star", f @ turned(45, "Z"))

# ---- face: a small pale ball in steps, with a real jaw, a soft muzzle and rosy cheeks. The smile curls up at both ends
HINGE = Vector((0, 2.9, 3.6)); a, b, h = .42, .62, .41
def ball_(rows, paint):
    """rows: (layer, widths of the back, middle and front ring). Every ring steps in, so the face is round from all sides."""
    return {(i, j, k): paint.get((abs(i), j, k), "Face") for k, *rings in rows for j, w in enumerate(rings) for i in (range(-(w // 2), w // 2 + 1) if w else ())}
m.part("Head", (0, 2.0, 3.5)); m.part("Jaw", HINGE); at = T((-a / 2, 2.7, 3.6)); CHEEK = {(3, 1, 0): "Rosy"}
m.grid("Head", ball_([(0, 7, 7, 5), (1, 7, 7, 5), (2, 5, 5, 3)], CHEEK), (a, b, h), at)
m.grid("Jaw", ball_([(-1, 7, 7, 5), (-2, 5, 5, 3), (-3, 3, 3, 0)], {**{(i, 2, -1): "Mouth" for i in (0, 1)}, (0, 2, -2): "Tongue", (1, 2, -2): "Mouth"}), (a, b, h), at)
for x in (-.76, .76): box("Head", (x, 4.51, 3.78), (.32, .16, .42), "Mouth")
box("Jaw", (0, 4.5, 3.45), (1.84, .17, .29), "Mouth")                                       # the lip that joins the corners
box("Head", (0, 3.55, 3.62), (1.9, 1.6, .16), "Mouth"); box("Head", (0, 4.6, 3.83), (1.22, .5, .42), "Cream"); box("Head", (0, 4.68, 4.13), (.56, .5, .3), "Bronze")      # the muzzle and the nose
box("Head", (0, 2.3, 3.72), (2.3, 1.1, 1.7), "Bronze")                                     # the dark middle that the petals grow from

# ---- eyes: shiny dark balls in gold cups, on stalks
EYE_AT = Vector((1.0, 3.8, 6.1)); foot = Vector((.62, 3.4, 4.7)); ROUND = ((1, .42), (.74, .74), (.42, 1))      # three crossed blocks make a round one
for side, k, g in SIDES_:
    m.part(side + "Stalk", g @ foot); d = EYE_AT - foot; box(side + "Stalk", (d.length / 2 - .1, 0, 0), (d.length, .36, .36), "Honey", g @ frame(foot, d, (0, 1, 0)))
    m.part(side + "Ball", g @ (EYE_AT + Vector((-.08, -.1, -.45)))); f = g @ T(EYE_AT) @ turned(-14, "Z")
    for n, (w, t) in enumerate(ROUND):
        box(side + "Ball", (0, -.3, 0), (1.7 * w, .5 + .12 * n, 1.7 * t), "Gold", f); box(side + "Ball", (0, .12, 0), (1.14 * w, .75 + .12 * n, 1.14 * t), "Ink", f)
    box(side + "Ball", (-.17, .55, .2), (.36, .26, .38), "White", f)

# ---- mane: a sunburst in three layers. Every petal has a light and a dark half, like cut gold, and a point
def petal(name, turn, layer, sweep, wide, long, y, light, dark, tip):
    """turn: degrees from the chest, plus is the creature's right. sweep: degrees it leans back."""
    a, b = math.radians(turn), math.radians(sweep); out = Vector((math.sin(a), 0, -math.cos(a))); d = out * math.cos(b) - Vector((0, 1, 0)) * math.sin(b)
    at = MANE + Vector((1.2 * out.x, y, 1.1 * out.z)); f = frame(at, d, -Vector((math.cos(a), 0, math.sin(a)))); m.part(name, at)
    flip = turn < 0; r = wide / 2 ** .5; m.grid(name, {(0, -1, 0): dark if flip else light, (0, 0, 0): light if flip else dark}, (long + .5, wide / 2, .4), f @ T((-.5, 0, -.2)))
    box(name, (0, 0, 0), (r, r, .34), tip, f @ T((long, 0, 0)) @ turned(45, "Z"))
    PETALS.append((name, d.cross(Vector((0, -1, 0))).normalized(), turn, layer)); return f
f = petal("Petal0", 0, 0, 5, 2.1, 2.2, .45, "Honey", "Amber", "Honey")                     # the chest petal, with its star
star("Petal0", f @ T((1.95, 0, .3)), 1.8)
for i, turn in enumerate((38, 73, 108, 144)):
    for side, k, _ in SIDES_: petal(f"{side}Petal{i + 1}", turn * k, 0, 10, 1.45, 2.5, .34 if i % 2 else .2, "Sun", "Gold", "Sun")
petal("Petal5", 180, 0, 11, 1.45, 2.6, .34, "Sun", "Gold", "Sun")
for i, turn in enumerate((20, 55, 91, 126, 162)):
    for side, k, _ in SIDES_: petal(f"{side}Under{i + 1}", turn * k, 1, 22, 1.55, 2.9, -.2 if i % 2 else -.32, "Amber", "Bronze", "Amber")

# ---- body: a chest under the mane, and six ringed segments that get smaller and curl up
def round_(part, x, long, w, name, f, steps=((1, .5), (.8, .8), (.5, 1))):
    """A short round piece: a few crossed blocks."""
    for n, (p, q) in enumerate(steps): box(part, (x, 0, 0), (long - .1 * n, w * p, w * q), name, f)
m.part("Torso", (0, .2, 2.7)); round_("Torso", 0, 2.2, 3.05, "Amber", frame((0, 1.1, 2.85), (0, -1, 0), (1, 0, 0)), ((1, .68), (.68, 1)))
SPINE = curve([(0, .4, 2.85), (0, -.75, 2.72), (0, -1.95, 2.72), (0, -3.15, 3.0), (0, -4.15, 3.7), (0, -4.75, 4.65), (0, -4.95, 5.7)], 60)
for i in range(6):
    a, b = at_share(SPINE, i / 6), at_share(SPINE, (i + 1) / 6); name = f"Segment{i + 1}"; w = 2.95 - .33 * i; m.part(name, a); d = b - a; f = frame(a, d, (1, 0, 0))
    round_(name, d.length / 2, d.length + .25, w, "Amber" if i % 2 else "Gold", f, *([((1, .68), (.68, 1))] if i > 2 else [])); round_(name, d.length * .42, .26, w + .3, "Honey" if i % 2 else "Sun", f)

# ---- tail fan: seven wide petals in a cup, so it shows from every side
END = SPINE[-1]; UP = Vector((0, -.38, .92)).normalized(); OUT_ = Vector((0, .92, .38)).normalized()
for n, turn in enumerate((-81, -54, -27, 0, 27, 54, 81)):
    a = math.radians(turn); d = UP * math.cos(a) + Vector((1, 0, 0)) * math.sin(a); d = (d + OUT_ * abs(math.sin(a)) * .36).normalized(); side = OUT_.cross(d); side = (side + OUT_ * (.5 * math.sin(a))).normalized()
    at = END - UP * .15 + OUT_ * (.09 * (n % 2) - .05); name = f"Fan{n + 1}"; m.part(name, at); f = frame(at, d, side); long = 3.05 - .12 * abs(n - 3); light, dark = ("Sun", "Gold") if n % 2 else ("Honey", "Amber")
    m.grid(name, {(0, 0, 0): dark, (0, -1, 0): dark}, (long * .5, .36, .34), f @ T((0, 0, -.17))); m.grid(name, {(0, 0, 0): dark, (0, -1, 0): light}, (long * .5, .64, .4), f @ T((long * .42, 0, -.2)))
    box(name, (long * .95, 0, 0), (.42, .8, .34), "Pale", f); LOBES.append((name, OUT_, -turn))

# ---- legs: a round thigh and a claw that curves down to a point
for i, (y, z) in enumerate(((.8, 1.9), (-.05, 1.8), (-.85, 1.75), (-1.7, 1.75), (-2.6, 2.0))):
    s = 1 - .07 * i; hip = Vector((.8, y, z)); knee = hip + Vector((1.25, .1, -.2)) * s; ankle = knee + Vector((.42, .1, -.9)) * s; toe = ankle + Vector((-.12, .28, -.72)) * s
    for side, k, g in SIDES_:
        for part, a, b, w, color in ((f"{side}Leg{i + 1}", hip, knee, .54, "Honey"), (f"{side}Foot{i + 1}", knee, ankle, .46, "Gold"), (f"{side}Foot{i + 1}", ankle, toe, .28, "Pale")):
            if part not in m.parts: m.part(part, g @ a)
            d = b - a; box(part, (d.length / 2, 0, 0), (d.length + .22, w * s, w * s), color, g @ frame(a, d, (0, 1, 0)))

# ---- feelers: short pieces along a curl, thinner toward the tip
for name, line in FEELERS.items():
    m.part(name, line[0]); count = 10
    for i in range(count): a, b = at_share(line, i / count), at_share(line, (i + 1) / count); d = b - a; w = .36 - .018 * i; box(name, (d.length / 2, 0, 0), (d.length + w * .5, w, w), "Cream" if i > 7 else "Gold" if i % 2 else "Honey", frame(a, d, (0, 1, 0)))

# ---- shrink it: this is one of the smallest catches in the game
for name, (at, grids) in m.parts.items():
    for i, (cells, scale, f) in enumerate(grids): f = f.copy(); f.translation *= SMALL; grids[i] = (cells, scale * SMALL, f)
    m.parts[name] = (at * SMALL, grids)
