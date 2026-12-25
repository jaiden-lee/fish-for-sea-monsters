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
    ("Ink", "1D0F12", False), ("Iris", "5C2C16", False), ("White", "FFFFFF", False), ("Mouth", "5A1414", False), ("Tongue", "F4574F", False), ("Star", "FFFBE8", False), ("Face", "FFDC3C", True)], OUT)


def draw(part, cells, e, thick, f):
    """A flat drawing in plain colors, made of as few blocks as possible. cells: {(across, up): color}."""
    left = dict(cells)
    while left:
        i, j = min(left, key=lambda b: (b[1], b[0])); color = left[i, j]; w = h = 1
        while left.get((i + w, j)) == color: w += 1
        while all(left.get((i + q, j + h)) == color for q in range(w)): h += 1
        for a in range(w):
            for b in range(h): del left[i + a, j + b]
        m.grid(part, {(0, 0, 0): color}, (w * e, h * e, thick), f @ Matrix.Translation((i * e, j * e, 0)))
SPARK = ["....W....", "....W....", "...WWW...", "..WWWWW..", "WWWWWWWWW", "..WWWWW..", "...WWW...", "....W....", "....W...."]
def star(part, at, out, up, e):
    """A bright four-pointed star with a dark edge."""
    n = Vector(out).normalized(); u = Vector(up); u = (u - n * u.dot(n)).normalized(); f = Matrix((u.cross(n), u, n)).transposed().to_4x4(); f.translation = Vector(at)
    on = {(i - 4, 4 - j) for j, row in enumerate(SPARK) for i, ch in enumerate(row) if ch == "W"}; g = f @ Matrix.Translation((-e / 2, -e / 2, 0))
    draw(part, {(i + a, j + b): "Amber" for i, j in on for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))}, e, .3, g @ Matrix.Translation((0, 0, -.18)))
    draw(part, {q: "Star" for q in on}, e, .2, g)

# ---- face: a wide ball with a real mouth. The jaw is its own piece
FACE = Vector((0, 3.35, 3.8)); R = (2.05, 1.6, 1.48); e = .2; SPLIT = 3.8
SMILE = {20: (6, 7), 19: (5, 7), 18: (0, 7), 17: (0, 6), 16: (0, 5), 15: (0, 4)}      # row of blocks: from and to, counted from the middle
def in_mouth(b): i = b[0] if b[0] >= 0 else -1 - b[0]; return b[2] in SMILE and SMILE[b[2]][0] <= i < SMILE[b[2]][1]
ball_ = ball(FACE, R, e, "Face", power=1.95)
def skin(x, y, z): return "Pale" if z > 4.7 else "Sun" if z < 2.9 else "Face"
head, jaw = {}, {}
HINGE = Vector((0, 2.75, 3.7))
for b in ball_:
    x, y, z = ((q + .5) * e for q in b); deep = sum((abs(p - f) / (k - .3)) ** 2 for p, f, k in zip((x, y, z), FACE, R)) < 1        # inside, behind the skin
    if y > 4.85 or y < 2.4: continue
    if y < HINGE.y + .1: head[b] = "Mouth" if deep and z < 4.4 else skin(x, y, z)
    elif in_mouth(b): continue
    elif z > SPLIT: head[b] = "Mouth" if deep and z < 4.4 else skin(x, y, z)
    else: jaw[b] = skin(x, y, z)
for b in list(jaw):                                                       # hollow out the jaw, and lay a tongue in it
    x, y, z = ((q + .5) * e for q in b); deep = sum((abs(p - f) / (k - .3)) ** 2 for p, f, k in zip((x, y, z), FACE, R)) < 1
    if deep and z > 2.75: del jaw[b]
    elif deep: jaw[b] = "Mouth"
tongue = ball((0, 3.85, 2.9), (.55, .62, .34), e, "Tongue"); jaw.update({b: v for b, v in tongue.items() if b not in jaw and (b[1] + .5) * e < 4.5})
m.part("Head", (0, 2.0, 3.5)); m.part("Jaw", HINGE)
star("Head", (0, 4.27, 4.95), (0, .54, .84), (0, 0, 1), .125)
m.grid("Head", head, (e,) * 3); m.grid("Jaw", jaw, (e,) * 3)
m.grid("Head", ball(MANE - Vector((0, .45, 0)), (1.75, .6, 1.6), .45, "Brown"), (.45,) * 3)                        # the dark middle that the petals grow from

# ---- eyes: dark shiny balls in gold cups, on stalks
c = .18; EYE_AT = Vector((7.5, 22.5, 35.5)) * c; LOOK = Vector((.42, .9, .12)).normalized()
def eyeball(x, y, z):
    d = Vector((x, y, z)) - EYE_AT; t = d.dot(LOOK); i, k = round(d.x / c), round(d.z / c)
    if -.3 < t < -.02: return "Cream"                                                         # the rim of the cup
    if d.length > .67: return None
    if t < 0: return "Gold"
    if i in (0, 1) and k in (1, 2) and d.y > .3: return "White"
    return "Iris" if k < -1 and t > .3 else "Ink"
eye = ball(EYE_AT, .84, c, eyeball)
stalk = {(i, j, k): "Honey" if k % 2 else "Gold" for i in (-1, 0) for j in (-1, 0) for k in range(5)}; foot = Vector((.8, 3.75, 4.8)); lift = EYE_AT - LOOK * .3 - foot
f = frame(foot, (1, 0, 0), (0, 1, 0)); up = lift.normalized(); side = Vector((0, 1, 0)).cross(up).normalized(); f = Matrix((side, up.cross(side), up)).transposed().to_4x4(); f.translation = foot - up * .15
for s, k in (("Right", 1), ("Left", -1)):
    g = f if k > 0 else MIRROR @ f
    m.part(s + "Stalk", (foot.x * k, foot.y, foot.z)); m.grid(s + "Stalk", stalk, (.17, .17, (lift.length - .2) / 5), g)
    m.part(s + "Ball", ((EYE_AT.x - .12) * k, EYE_AT.y - .1, EYE_AT.z - .5)); m.grid(s + "Ball", eye if k > 0 else mirrored(eye), (c, c, c))

# ---- mane: three layers of petals, bright in front and dark at the back. The two back layers share their bones
q = .23
def petal(part, turn, layer, sweep, wide, long, y, shades, tip=2, puffy=False):
    """turn: degrees from the chest, plus is the creature's right. sweep: degrees it leans back. wide: half widths in blocks, row by row."""
    a, b = math.radians(turn), math.radians(sweep); out = Vector((math.sin(a), 0, -math.cos(a))); d = out * math.cos(b) - Vector((0, 1, 0)) * math.sin(b); t = Vector((math.cos(a), 0, math.sin(a)))
    at = MANE + Vector((1.42 * out.x, y, 1.3 * out.z)); f = frame(at, d, -t); size = long / len(wide); lit, dim, root, end = shades; cells = {}
    for i, n in enumerate(wide):
        if sweep == 60 and i < 2: continue                              # out of sight
        for j in range(-n, n + 1):
            up = -j * (1 if turn > 0 else -1) if abs(turn) not in (0, 180) else 1
            cells[i, j, 0] = root if i < (4 if layer == 0 else 2) else end if i >= len(wide) - tip else lit if up > 0 or j == 0 and i > 2 else dim
            if puffy and i > 1 and abs(j) < n - .5: cells[i, j, 1] = cells[i, j, 0]
    m.grid(part, cells, (size, q, .13), f @ Matrix.Translation((0, -q / 2, 0))); return at, d, d.cross(Vector((0, -1, 0))).normalized(), f
BRIGHT, MIDDLE, DARK = ("Sun", "Gold", "Honey", "Cream"), ("Honey", "Amber", "Bronze", "Sun"), ("Bronze", "Bronze", "Brown", "Honey")
LEAF = [1, 1, 2, 2, 2, 2, 1, 1, 1, 0]
def leaf(name, turn, layer, *more):
    a = math.radians(turn); at = MANE + Vector((1.42 * math.sin(a), more[3], -1.3 * math.cos(a))); m.part(name, at); _, _, axis, f = petal(name, turn, layer, *more, puffy=layer == 0); PETALS.append((name, axis, turn, layer)); return f
f = leaf("Petal0", 0, 0, 8, [2, 3, 4, 4, 4, 4, 4, 3, 3, 2, 1, 0], 2.75, .34, BRIGHT, 3)              # the chest petal, with its star
q = .28
p, n = f @ Vector((1.32, 0, .24)), f.to_3x3().col[2]; star("Petal0", p, n, (0, 0, 1), .15)
for i, turn in enumerate((36, 72, 108, 144)):
    for s, k in (("Right", 1), ("Left", -1)): leaf(f"{s}Petal{i + 1}", turn * k, 0, 17, LEAF, 3.0, .3 if i % 2 else .2, BRIGHT)
leaf("Petal5", 180, 0, 22, LEAF, 2.8, .3, BRIGHT)
for i, turn in enumerate((18, 54, 90, 126, 162)):
    for s, k in (("Right", 1), ("Left", -1)):
        name = f"{s}Under{i + 1}"; leaf(name, turn * k, 1, 42, LEAF, 2.95, -.02 if i % 2 else -.1, MIDDLE)
        if i: petal(name, (turn - 18) * k, 1, 60, LEAF, 3.0, -.4 if i % 2 else -.5, DARK, 2)
petal("Petal5", 180, 1, 60, LEAF, 3.1, -.4, DARK, 2)

# ---- body: a chest under the mane, and six round segments that get smaller and curl up. Each has a pale rim at the back that covers the next one
h = .32; SHELL = ["Bronze", "Honey", "Gold", "Sun", "Pale"]
def band(part, at, way, wide, high, rows, step):
    """Slices across the body. rows: (how much smaller, color above, color below), from front to back."""
    f = frame(at, way, (0, 0, 1)); f = Matrix((f.to_3x3().col[0], -f.to_3x3().col[2], f.to_3x3().col[1])).transposed().to_4x4(); f.translation = Vector(at); cells = {}
    n = math.ceil(max(wide, high) / h) + 1
    for i, (less, top, low) in enumerate(rows):
        for j in range(-n, n):
            for k in range(-n, n):
                if (abs(j + .5) * h / (wide - less)) ** 2.4 + (abs(k + .5) * h / (high - less)) ** 2.4 <= 1: cells[i, j, k] = top if (k + .5) * h > -.35 * high else low
    m.grid(part, cells, (step, h, h), f)
m.part("Torso", (0, .2, 2.7))
band("Torso", (0, 1.7, 3.1), (0, -1, -.16), 1.42, 1.4, [(.1, "Bronze", "Bronze")] + [(.12, "Amber", "Bronze"), (.06, "Honey", "Amber"), (0, "Gold", "Honey"), (0, "Gold", "Honey"), (0, "Sun", "Honey"), (-.04, "Pale", "Gold")], .3)
SPINE = curve([(0, .35, 2.85), (0, -.5, 2.68), (0, -1.45, 2.66), (0, -2.4, 2.88), (0, -3.25, 3.42), (0, -3.85, 4.2), (0, -4.1, 5.1)], 60)
WIDE = [1.42, 1.34, 1.22, 1.06, .9, .74]
for i, w in enumerate(WIDE):
    a, b = at_share(SPINE, i / 6), at_share(SPINE, (i + 1) / 6); name = f"Segment{i + 1}"; way = (b - a).normalized(); m.part(name, a)
    band(name, a - way * .02, way, w, w * .98, [(.2, "Brown", "Brown"), (.02, "Honey", "Amber"), (0, "Sun", "Honey"), (-.06, "Pale", "Gold")], ((b - a).length + .06) / 4)

# ---- tail fan: seven petals in a cup, so it shows from every side
END = SPINE[-1]; UP = Vector((0, -.38, .92)).normalized(); OUT_ = Vector((0, .92, .38)).normalized(); g_ = .31
SCALLOP = [1, 1, 1, 2, 2, 2, 3, 3, 2, 1]
for n, turn in enumerate((-69, -46, -23, 0, 23, 46, 69)):
    a = math.radians(turn); d = UP * math.cos(a) + Vector((1, 0, 0)) * math.sin(a); d = (d + OUT_ * abs(math.sin(a)) * .36).normalized()
    side = OUT_.cross(d); side = (side + OUT_ * (.55 * math.sin(a))).normalized(); at = END - UP * .15 + OUT_ * (.08 * abs(n - 3) - .1); long = 3.4 if n == 3 else 3.3 if abs(n - 3) < 3 else 2.9
    f = frame(at, d, side); cells = {}; odd = n % 2
    for i, w in enumerate(SCALLOP):
        for j in range(-w, w + 1):
            color = "Bronze" if i < 2 else "Cream" if i >= 9 else "Pale" if j == 0 else ("Honey" if i < 5 else "Gold") if odd else ("Gold" if i < 5 else "Sun")
            if abs(j) == w and 2 < i < 8: color = "Honey" if odd else "Gold"
            cells[i, j, 0] = color
    name = f"Fan{n + 1}"; m.part(name, at); m.grid(name, cells, (long / 10, g_, .13), f @ Matrix.Translation((0, -g_ / 2, 0))); LOBES.append((name, OUT_, -turn))

# ---- legs: a short thick thigh and a claw that curls down to a point
def block(part, p, w, way, size, color): m.grid(part, {(0, 0, 0): color}, (size, w, w), frame(p, way, (0, 1, 0)) @ Matrix.Translation((-size / 2, -w / 2, -w / 2)))
for i, (y, z) in enumerate(((1.5, 1.95), (.75, 1.85), (0, 1.75), (-.85, 1.65), (-1.7, 1.75))):
    hip, knee = Vector((.85, y, z)), Vector((1.85, y - .06, z - .42)); line = curve([knee, knee + Vector((.34, .04, -.55)), knee + Vector((.34, .16, -1.15)), knee + Vector((.05, .34, -1.65))], 20)
    for s, k in (("Right", 1), ("Left", -1)):
        flip = lambda p: Vector((p.x * k, p.y, p.z)); m.part(f"{s}Leg{i + 1}", flip(hip)); m.part(f"{s}Foot{i + 1}", flip(knee))
        way = (knee - hip).normalized(); long = (knee - hip).length
        for j, color in enumerate(("Amber", "Honey", "Gold")): block(f"{s}Leg{i + 1}", flip(hip + way * long * (j + .5) / 3), (.42, .46, .5)[j], flip(way), long / 3 + .02, color)
        for j, color in enumerate(("Amber", "Gold", "Sun", "Cream")):
            t = (j + .4) / 4; block(f"{s}Foot{i + 1}", flip(at_share(line, t)), (.46, .4, .32, .22)[j], flip(at_share(line, t + .1) - at_share(line, t - .1)), .47, color)

# ---- feelers: square beads along a curve, thinner toward the tip
for name, line in FEELERS.items():
    m.part(name, line[0]); count = 34; step = sum((b - a).length for a, b in zip(line, line[1:])) / count
    for i in range(count):
        t = (i + .5) / count; way = at_share(line, t + .5 / count) - at_share(line, t - .5 / count); block(name, at_share(line, t), .33 - .17 * t, way, step * 1.12, "Amber" if i < 2 else "Cream" if i >= count - 3 else "Gold" if i % 4 < 2 else "Sun")

# ---- shrink it: this is one of the smallest catches in the game
for name, (at, grids) in m.parts.items():
    for i, (cells, scale, f) in enumerate(grids): f = f.copy(); f.translation *= SMALL; grids[i] = (cells, scale * SMALL, f)
    m.parts[name] = (at * SMALL, grids)
