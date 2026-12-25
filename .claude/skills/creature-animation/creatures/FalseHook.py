"""False Hook, a sneaky yellow octopus that wears a fishing bobber and has a steel hook for a hand. Sheet 09-Secret-and-Forgotten/79-81-Secret.png, row 3."""
BEATS = 5                                 # one loop: float, tuck in and play bobber, peek, burst out and swipe, settle
PIVOT = Vector((0, 0, -1))                # the Head's origin, to get back to this file's own coordinates
S = 58.6
Y = lambda px: (388 - px) / S             # sheet pixels to studs, side view
Z = lambda py: (824 - py) / S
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
# One arm, as (out, sideways, up). It arches out, hangs down and curls its tip. Seven of them stand around the head, and the hook arm is the eighth.
ARM = curve([(.6, 0, -1.75), (1.15, 0, -1.45), (1.7, .02, -1.55), (2.05, .06, -2.0), (2.0, .16, -2.55), (2.2, .34, -3.0), (2.62, .52, -3.0), (2.78, .6, -2.62), (2.55, .62, -2.4)])
TURNS = {f"Arm{n + 1}": a for n, a in enumerate((64, 103, 141, 180, 219, 257, 296))}           # degrees from the front, toward the creature's left
def placed(name): a = math.radians(TURNS[name]); return Matrix(((-math.sin(a), -math.cos(a), 0), (math.cos(a), -math.sin(a), 0), (0, 0, 1))).to_4x4()
def curl(name): return -1 if TURNS[name] > 180 else 1            # left and right arms curl the opposite way
LINES = {n: [placed(n) @ Vector((p.x, p.y * curl(n), p.z)) for p in ARM] for n in TURNS}
LINES["HookArm"] = curve([(0, .7, -1.9), (0, 1.3, -1.74), (0, 1.95, -1.66), (0, 2.45, -1.82)])
JOINTS = {n: 4 for n in TURNS}; JOINTS["HookArm"] = 3
def at_share(line, t): t = min(.9999, max(0, t)) * (len(line) - 1); i = int(t); return line[i].lerp(line[i + 1], t - i)


def KIND(r):
    X, Y, Z, hinge, limb, rig = r["X"], r["Y"], r["Z"], r["hinge"], r["limb"], r["SeaRig"]; path = lambda *stops: r["path"](BEATS, *stops)
    calm = path((0, 1), (1.2, 1), (1.65, 0), (3.2, 0), (3.9, 1)); sway = lambda x: math.sin(x) * calm(x)          # the idle waves stop while it hides
    tuck = path((0, 0), (1.15, 0), (1.32, -.12), (1.72, 1), (3.16, 1), (3.34, -.32), (3.62, .1), (3.95, 0))      # 1 is tucked in, below 0 is flung wide
    fins = []
    for i, (name, turn) in enumerate(TURNS.items()):
        d = placed(name) @ Vector((1, 0, 0)); down = Z.cross(d); f = limb(name, "Body", d, [(down, 7, 4, 0), (Z, 4, 5, 1.5)], bones=4, lag=.85, delay=i * 1.9); f["wave"] = sway
        for j, b in enumerate(f["bones"]): b["moves"].append((down, (52, 52, 52, 52)[j], j * .22 + (i * 3 % 7) * .05, tuck))
        f["bones"][0]["slides"] = [(Z * 1.19 - d * .27, 1, (i * 3 % 7) * .05, tuck)]; fins.append(f)
    # the hook hangs straight down under the bobber while it hides. Then it is pulled up and back, and swipes
    raise_ = path((0, 0), (1.15, 0), (1.32, .15), (1.75, -1), (3.16, -1), (3.42, .55), (3.55, .6), (3.8, -.42), (4.2, .12), (4.6, 0))
    swipe = path((0, 0), (3.1, 0), (3.5, -1), (3.86, 1), (4.35, -.12), (4.7, 0)); hide = path((0, 0), (1.25, 0), (1.75, 1), (3.16, 1), (3.36, 0))
    f = limb("HookArm", "Body", Y, [(X, 5, 3, .4), (Z, 4, 3, 1.4)], bones=3, lag=.6); f["wave"] = sway
    for j, b in enumerate(f["bones"]): b["moves"] += [(Z, (18, 12, 8)[j], j * .2, swipe), (X, (18, 18, 14)[j], j * .2, raise_)]
    f["bones"][0]["slides"] = [(Vector((0, -1.05, .85)), 1, 0, hide)]
    fins += [f, hinge("Hook", "HookArm3", Y, [(Z, 14, .7, swipe), (X, 6, 1.9, sway), (X, 18, .6, raise_)])]
    # the bobber is the lid. It drops over the eyes, lifts a little to peek, then pops up
    lid = path((0, 0), (1.2, 0), (1.36, .16), (1.7, -1.24), (1.85, -1.18), (2.62, -1.18), (2.76, -.5), (2.98, -.5), (3.1, -1.26), (3.18, -1.26), (3.36, .4), (3.62, -.14), (3.9, .06), (4.2, 0))
    tip = path((0, 1), (1.2, 1), (1.7, 0), (2.62, 0), (2.76, 1.7), (2.98, 1.7), (3.1, 0), (3.36, 3.0), (3.65, -.4), (4.1, 1)); look = path((0, 0), (2.66, 0), (2.76, -1), (2.84, -1), (2.95, 1), (3.0, 1), (3.12, 0))
    fins += [hinge("Bobber", "Body", Z, [(X, 6, 0, tip), (Y, 2.5, 1, sway), (Z, 5, .6, sway)], slides=[(Z, .98, 0, lid)]),
             hinge("Ring", "Bobber", Z, [(Y, 13, 1.7), (X, 10, .5)])]

    fit, pose, old = rig._fit, rig._pose, rig._weights; Quaternion = r["Quaternion"]
    heave = path((0, 0), (1.2, 0), (1.36, .2), (1.75, -.35), (3.0, -.35), (3.18, -.8), (3.4, 1.05), (3.95, .1), (4.4, 0)); lunge = path((0, 0), (3.2, 0), (3.5, -.45), (3.82, .8), (4.6, 0))
    float_ = path((0, 0), (1.6, 0), (1.95, 1), (2.6, .8), (3.05, .3), (3.2, 0)); lean = path((0, 0), (3.2, 0), (3.5, 14), (3.82, -13), (4.25, 3), (4.7, 0))
    def _fit(self):                                                                # joints sit on the arms
        fit(self); base = self.parts["Head"].location - PIVOT
        self.bones = [(n, p, base + at_share(LINES[n[:-1]], (int(n[-1]) - 1) / JOINTS[n[:-1]]) if n[:-1] in LINES else at, face, size) for n, p, at, face, size in self.bones]
    def weights(self, part, p):
        if part not in LINES: return old(self, part, p)
        q = p - self.parts["Head"].location + PIVOT; line = LINES[part]; n = JOINTS[part]; near = [math.exp(-(v - q).length_squared / .05) + 1e-9 for v in line]; t = sum(i * v for i, v in enumerate(near)) / sum(near) / (len(line) - 1)      # a soft nearest point, so a tight curl can't tear
        return {k: v for k, v in self._along(t, [i / n for i in range(n + 1)], [part + str(j + 1) for j in range(n)]).items() if v > .001}
    def _pose(self, u, beats, strength):
        q, move, slide = pose(self, u, beats, strength); x = math.tau * beats * u; k = float_(x)
        move.z += heave(x) + .16 * calm(x) * math.sin(x) + .2 * k * math.sin(1.0 * x * 2); move.y += lunge(x)
        q["Body"] = Quaternion(X, math.radians(lean(x) + 5 * k * math.sin(2 * x + 1))) @ Quaternion(Y, math.radians(7 * k * math.sin(x + .5))) @ Quaternion(Z, math.radians(10 * look(x))) @ q["Body"]
        return q, move, slide
    rig._fit, rig._pose, rig._weights = _fit, _pose, weights                       # only for this creature
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=1.5, beats=BEATS, bob=.05, roll=1.5, fins=fins)


m = StudModel("FalseHook", [("Yellow", "FFC21A", True), ("YellowDeep", "EDA40C", True), ("YellowLight", "FFD545", True), ("Sucker", "FFF0C8", False), ("Red", "DC2138", True), ("RedDeep", "B8142C", True),
    ("Cream", "FBEFE4", True), ("CreamDeep", "E2D0C6", True), ("Shine", "FFF8F0", False), ("Silver", "A9A8BE", True), ("SilverLight", "D3D2E2", True), ("SilverDeep", "7F7D99", True), ("Ink", "14101C", False), ("White", "FFFFFF", False)], OUT)
c = .2; s = (c, c, c)

# ---- head: a soft yellow bulb. Its top half is inside the bobber
HEAD = [(-2.2, .8), (-2.0, 1.05), (-1.6, 1.28), (-1.1, 1.34), (-.6, 1.2), (-.4, .9), (-.15, .5)]
def head_wide(z): return next((b + (d - b) * (z - a) / (e - a) for (a, b), (e, d) in zip(HEAD, HEAD[1:]) if a <= z <= e), 0)
head = solid(lambda x, y, z: math.hypot(x, y) < head_wide(z), (-1.4, -1.4, -2.3), (1.4, 1.4, 0), .16, lambda x, y, z: "YellowDeep" if z < -1.9 else "Yellow")
m.part("Head", PIVOT)
SLY = ["I . . . . . . . . .", "I I I . . . . . . .", "I I I I I . . . . .", "I I I W I I I . . .", "I I W W W I I I I .", ". I I W W W I I I I", ". I I I W W I I I .", ". . . I I I I I . ."]
eyes(m, "Head", head, .16, at=(.76, 1.04, -1.27), out=(.6, .8, 0), size=1.12, pattern=SLY, skin="Yellow"); m.grid("Head", head, (.16,) * 3)

# ---- bobber: red on top, cream below, with a square shine
def bob_wide(z): return 1.68 * max(0, 1 - (abs(z - .1) / (1.2 if z > .1 else 1.3)) ** (2.2 if z > .1 else 3.4)) ** .5
def bob_color(x, y, z):
    turn, high = math.degrees(math.atan2(x, y)), math.degrees(math.atan2(z - .1, math.hypot(x, y)))
    if 15 < turn < 41 and .56 < z < 1.02: return "Shine"
    if z > .22: return "Red" if int((abs(turn) + 15) / 30) % 2 or z > 1.0 else "RedDeep"
    return "Cream" if z > -.5 else "CreamDeep"
bob = solid(lambda x, y, z: math.hypot(x, y) < bob_wide(z), (-1.8, -1.8, -.85), (1.8, 1.8, 1.3), .16, bob_color)
m.part("Bobber", (0, 0, 0)); m.grid("Bobber", bob, (.16,) * 3)
m.grid("Bobber", solid(lambda x, y, z: math.hypot(x, y) < (.66 if z < 1.32 else .46), (-.8, -.8, 1.05), (.8, .8, 1.5), .15, lambda x, y, z: "Silver" if z < 1.32 else "SilverLight"), (.15,) * 3)
q = .14; m.part("Ring", (0, 0, 1.4)); ring_ = {(i, j, k): "SilverLight" if j > 2 else "Silver" if j > -2 else "SilverDeep" for i in range(-4, 4) for j in range(-4, 4) for k in (-1, 0) if 1.7 < math.hypot(i + .5, j + .5) < 4.2}
m.grid("Ring", ring_, (q, q, q * 1.15), Matrix.Translation((0, 0, 1.92)) @ Matrix.Rotation(math.radians(38), 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X"))

# ---- arms: short square pieces that follow the curve and get thinner, with pale suckers on the sides and underneath
h = .16
def limb_blocks(name, line, wide, count, side, suckers=()):
    """side: the arm's sideways direction. wide: a function of how far along the arm it is, 0 to 1."""
    m.part(name, line[0]); long = sum((b - a).length for a, b in zip(line, line[1:])); step = long / count
    for k in range(count):
        t = (k + .5) / count; way = (at_share(line, t + .5 / count) - at_share(line, t - .5 / count)).normalized(); w = wide(t); f = frame(at_share(line, t), way, side); half = step / 2 + w * .16; n = 1 if w > .4 else 0
        # along the frame: way, side, and out of the bend
        if n: m.grid(name, {(0, i, j): "YellowLight" if (j < 0) == (f.to_3x3().col[2].z < 0) and t < .45 else "Yellow" if k % 2 else "YellowDeep" for i in (-1, 0) for j in (-1, 0)}, (half * 2, w / 2, w / 2), f @ Matrix.Translation((-half, 0, 0)))
        else: m.grid(name, {(0, 0, 0): "Yellow" if k % 2 else "YellowDeep"}, (half * 2, w, w), f @ Matrix.Translation((-half, -w / 2, -w / 2)))
    for t in suckers:
        way = (at_share(line, t + .02) - at_share(line, t - .02)).normalized(); w = wide(t); f = frame(at_share(line, t), way, side); q = w * .5; low = -1 if f.to_3x3().col[2].z > 0 else 1
        m.grid(name, {(0, 0, 0): "Sucker"}, (q, w + .14, q), f @ Matrix.Translation((-q / 2, -w / 2 - .07, -q / 2)))
for name in TURNS:
    limb_blocks(name, LINES[name], lambda t: .74 - .52 * t, 13, placed(name).to_3x3() @ Vector((0, 1, 0)), (.27, .4, .52, .63, .74, .84))

# ---- the hook arm and its hook, traced from the side view
limb_blocks("HookArm", LINES["HookArm"], lambda t: .78 - .1 * t, 6, Vector((1, 0, 0)))
OUTLINE = [(420, 372), (375, 400), (300, 408), (270, 435), (225, 460), (170, 460), (130, 432), (118, 395), (126, 368), (196, 408), (172, 330), (185, 310), (232, 284), (170, 286), (110, 306), (65, 345), (40, 405), (42, 465), (80, 505), (150, 530), (235, 520), (300, 485), (350, 445), (420, 420)]
OUTLINE = [(Y(80 + a * .5435), Z(705 + b * .5435)) for a, b in OUTLINE]
def steel(y, z):
    a = math.hypot(y - Y(155), z - Z(912)); return "SilverLight" if a < .58 or z > -.75 else "SilverDeep" if a > 1.0 and z < -1.9 else "Silver"
m.part("Hook", (0, 2.05, -1.7)); m.grid("Hook", upright(OUTLINE, h, steel, half=2), (h, h, h))
