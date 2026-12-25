"""Krill Lion, a tiny golden shrimp that thinks it is a lion. Sheet 09-Secret-and-Forgotten/85-87-Forgotten.png, row 1.
Everything is modeled in big units and shrunk to about 3 studs at the very end (SMALL)."""
SMALL = .3
BEATS, SECONDS = 6, 1.35                  # one loop: paddle, shy, ROAR, hold it, drop back, look who saw it
MANE = Vector((0, 2.45, 3.7))             # the middle of the mane, behind the face
PETALS, LOBES = [], []                    # filled while modeling: (part, the axis it folds around, degrees from the chest, layer)
JOINTS = 5                                # bones in a feeler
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
FEELER = curve([(.36, 3.2, 5.0), (.42, 3.1, 6.2), (.85, 3.4, 7.8), (2.0, 4.2, 8.9), (3.5, 5.2, 8.8), (4.5, 6.0, 7.8), (4.6, 6.4, 6.6), (4.0, 6.5, 5.9)], 60)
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
        late = abs(turn) / 180; far = (54, 34)[layer]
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
        whip = path((0, 0), (1.6, 0), (2.4, -1), (2.82, -1.05), (3.2, 1.2), (3.5, .8), (4.2, .9), (4.75, -.25), (5.2, .1), (5.6, 0)); n = side + "Feeler"
        fins.append(dict(part=n, shape="limb", facing=Z, wave=math.sin, bones=[dict(name=f"{n}{j + 1}", parent=f"{n}{j}" if j else "Head", moves=[
            (X, 4 + 2 * j, .75 * j + late), (Y, k * (3 + 2 * j), 1.4 + .75 * j + late), (X, (16, 15, 15, 13, 12)[j], .38 * j, whip), (Y, k * (-9, -3, -8, -16, -16)[j], .38 * j, whip), (X, 1.2, .9 * j + late, tremble)]) for j in range(JOINTS)]))
        # legs: a fast paddling wave from back to front. The front ones go up like paws
        paws = path((0, 0), (2.8, 0), (3.12, 1.15), (3.35, .95), (4.2, 1), (4.6, -.1), (4.9, 0)); tight = path((0, 0), (1.6, 0), (2.35, 1), (2.8, 1), (3.0, 0))
        for i in range(5):
            p = -i * 1.05 + (0 if k > 0 else 1.6); row = lambda x, p=p: math.sin(3 * x - p) * calm(x); lift = lambda x, p=p: (.5 + .5 * math.cos(3 * x - p)) * calm(x); bend = lambda x, p=p: math.sin(3 * x - p - .9) * calm(x)
            parent = "Body" if i < 3 else f"Segment{i - 2}"; up = (54, 38, 16, 6, 6)[i]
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


m = StudModel("KrillLion", [("Cream", "FFF4CC", True), ("Pale", "FFE87C", True), ("Sun", "FFD321", True), ("Gold", "FAB40E", True), ("Honey", "EC960A", True), ("Amber", "CC7206", True), ("Bronze", "9E5208", True), ("Brown", "6E3608", True),
    ("Ink", "1D0F12", False), ("White", "FFFFFF", False), ("Mouth", "5A1414", False), ("Tongue", "F4574F", False), ("Star", "FFFBE8", False), ("Face", "FFDC3C", True)], OUT)
T = Matrix.Translation; I = Matrix.Identity(4); SIDES_ = (("Right", 1, I), ("Left", -1, MIRROR))
def box(part, at, size, name, f=I): m.grid(part, {(0, 0, 0): name}, size, f @ T([a - b / 2 for a, b in zip(at, size)]))
def turned(degrees, axis): return Matrix.Rotation(math.radians(degrees), 4, axis)

# ---- face: three blocks wide, with a real jaw. The dark smile hangs on the jaw
HINGE = Vector((0, 2.9, 3.55)); w, d, h = 1.16, 1.05, 1.3
m.part("Head", (0, 2.0, 3.5)); m.part("Jaw", HINGE)
m.grid("Head", {(i, j, 0): "Face" for i in (-1, 0, 1) for j in (0, 1)}, (w, d, h + .1), T((-w / 2, 2.8, 3.6)))
m.grid("Jaw", {(i, j, 0): "Face" if j else "Sun" for i in (-1, 0, 1) for j in (0, 1)}, (w, d, h - .1), T((-w / 2, 2.78, 2.35)))
box("Jaw", (0, 3.9, 3.62), (2.5, 2.1, .36), "Mouth"); box("Jaw", (0, 3.92, 3.3), (1.8, 2.1, .5), "Mouth"); box("Jaw", (0, 4.05, 3.2), (1.1, 1.9, .42), "Tongue"); box("Head", (0, 3.75, 3.7), (2.7, 1.8, .3), "Mouth")
box("Head", (0, 2.3, 3.7), (3.1, 1.5, 3.1), "Bronze")                                     # the dark middle that the petals grow from
box("Head", (0, 0, 0), (.62, .62, .2), "Star", T((0, 4.92, 4.5)) @ turned(45, "Y") @ turned(90, "X"))

# ---- eyes: dark shiny blocks in cream cups, on stalks
EYE_AT = Vector((1.35, 4.05, 6.35)); foot = Vector((.95, 3.6, 4.8))
for side, k, g in SIDES_:
    m.part(side + "Stalk", g @ foot); d = EYE_AT - foot; box(side + "Stalk", (d.length / 2 - .1, 0, 0), (d.length, .46, .46), "Honey", g @ frame(foot, d, (0, 1, 0)))
    m.part(side + "Ball", g @ (EYE_AT + Vector((-.12, -.1, -.5)))); f = g @ T(EYE_AT) @ turned(-16, "Z")
    box(side + "Ball", (0, -.3, 0), (1.5, .5, 1.5), "Cream", f); box(side + "Ball", (0, .2, 0), (1.24, 1.0, 1.24), "Ink", f); box(side + "Ball", (-.22, .55, .3), (.42, .42, .42), "White", f)

# ---- mane: ten bright petals with pointed tips, and eight dark ones behind them in the gaps
def petal(name, turn, layer, sweep, wide, long, y, color, tip=None):
    """turn: degrees from the chest, plus is the creature's right. sweep: degrees it leans back."""
    a, b = math.radians(turn), math.radians(sweep); out = Vector((math.sin(a), 0, -math.cos(a))); d = out * math.cos(b) - Vector((0, 1, 0)) * math.sin(b)
    at = MANE + Vector((1.3 * out.x, y, 1.2 * out.z)); f = frame(at, d, -Vector((math.cos(a), 0, math.sin(a)))); m.part(name, at); q = wide / 2 ** .5
    box(name, (long / 2 - .3, 0, 0), (long + .6, wide, .42), color, f)
    if tip: box(name, (0, 0, 0), (q, q, .36), tip, f @ T((long, 0, 0)) @ turned(45, "Z"))
    PETALS.append((name, d.cross(Vector((0, -1, 0))).normalized(), turn, layer)); return f
f = petal("Petal0", 0, 0, 8, 1.9, 2.1, .34, "Sun", "Pale")                                 # the chest petal, with its star
box("Petal0", (0, 0, 0), (.85, .85, .2), "Star", f @ T((1.75, 0, .24)) @ turned(45, "Z"))
for i, turn in enumerate((36, 72, 108, 144)):
    for side, k, _ in SIDES_: petal(f"{side}Petal{i + 1}", turn * k, 0, 17, 1.35, 2.6, .3 if i % 2 else .2, "Sun" if i % 2 else "Gold", "Pale")
petal("Petal5", 180, 0, 22, 1.35, 2.6, .3, "Sun", "Pale")
for i, turn in enumerate((54, 90, 126, 162)):
    for side, k, _ in SIDES_: petal(f"{side}Under{i + 2}", turn * k, 1, 40, 1.5, 3.3, -.2 if i % 2 else -.35, "Amber" if i % 2 else "Honey")

# ---- body: a chest under the mane, and six segments that get smaller and curl up
m.part("Torso", (0, .2, 2.7)); box("Torso", (0, 1.0, 2.95), (2.6, 2.0, 2.5), "Honey"); box("Torso", (0, .35, 2.9), (2.8, .7, 2.7), "Sun")
SPINE = curve([(0, .35, 2.85), (0, -.5, 2.68), (0, -1.45, 2.66), (0, -2.4, 2.88), (0, -3.25, 3.42), (0, -3.85, 4.2), (0, -4.1, 5.1)], 60)
for i in range(6):
    a, b = at_share(SPINE, i / 6), at_share(SPINE, (i + 1) / 6); name = f"Segment{i + 1}"; w = 2.55 - .24 * i; m.part(name, a); d = b - a
    box(name, (d.length / 2, 0, 0), (d.length + .25, w, w), ("Honey", "Gold")[i % 2], frame(a, d, (1, 0, 0)))
    if i < 5: box(name, (d.length - .1, 0, 0), (.36, w + .22, w + .22), "Pale", frame(a, d, (1, 0, 0)))

# ---- tail fan: five petals in a cup, so it shows from every side
END = SPINE[-1]; UP = Vector((0, -.38, .92)).normalized(); OUT_ = Vector((0, .92, .38)).normalized()
for n, turn in enumerate((-64, -32, 0, 32, 64)):
    a = math.radians(turn); d = UP * math.cos(a) + Vector((1, 0, 0)) * math.sin(a); d = (d + OUT_ * abs(math.sin(a)) * .36).normalized(); side = OUT_.cross(d); side = (side + OUT_ * (.55 * math.sin(a))).normalized()
    at = END - UP * .15 + OUT_ * (.1 * abs(n - 2) - .1); name = f"Fan{n + 1}"; m.part(name, at); f = frame(at, d, side); long = 3.0 - .15 * abs(n - 2)
    box(name, (long * .3, 0, 0), (long * .7, 1.0, .4), "Honey" if n % 2 else "Amber", f); box(name, (long * .78, 0, 0), (long * .5, 1.6, .46), "Gold" if n % 2 else "Sun", f); LOBES.append((name, OUT_, -turn))

# ---- legs: a thick thigh and a claw that points down
for i, (y, z) in enumerate(((1.5, 1.95), (.6, 1.85), (-.3, 1.75), (-1.2, 1.7))):
    hip, knee, toe = Vector((.85, y, z)), Vector((1.9, y - .06, z - .42)), Vector((2.05, y + .25, z - 1.85))
    for side, k, g in SIDES_:
        for part, a, b, w, color in ((f"{side}Leg{i + 1}", hip, knee, .6, "Honey"), (f"{side}Foot{i + 1}", knee, toe, .5, "Sun")):
            m.part(part, g @ a); d = b - a; box(part, (d.length / 2, 0, 0), (d.length + .3, w, w), color, g @ frame(a, d, (0, 1, 0)))

# ---- feelers: square pieces along a curve, thinner toward the tip
for name, line in FEELERS.items():
    m.part(name, line[0]); count = JOINTS
    for i in range(count): a, b = at_share(line, i / count), at_share(line, (i + 1) / count); d = b - a; w = .42 - .035 * i; box(name, (d.length / 2, 0, 0), (d.length + w * .7, w, w), "Cream" if i == count - 1 else "Gold" if i % 2 else "Honey", frame(a, d, (0, 1, 0)))

# ---- shrink it: this is one of the smallest catches in the game
for name, (at, grids) in m.parts.items():
    for i, (cells, scale, f) in enumerate(grids): f = f.copy(); f.translation *= SMALL; grids[i] = (cells, scale * SMALL, f)
    m.parts[name] = (at * SMALL, grids)
