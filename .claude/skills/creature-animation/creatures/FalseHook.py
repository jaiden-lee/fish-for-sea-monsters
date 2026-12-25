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
# One arm, as (out, sideways, up). It arches out, hangs down and curls its tip up. Seven of them stand around the head, and the hook arm is the eighth.
ARM = curve([(.5, 0, -1.8), (1.05, 0, -1.5), (1.6, .02, -1.68), (1.95, .06, -2.15), (2.16, .16, -2.7), (2.62, .34, -3.0), (3.15, .5, -2.76), (3.2, .56, -2.28), (2.84, .54, -2.1)])
TURNS = {f"Arm{n + 1}": a for n, a in enumerate((70, 106, 143, 180, 217, 254, 290))}           # degrees from the front, toward the creature's left
def placed(name): a = math.radians(TURNS[name]); return Matrix(((-math.sin(a), -math.cos(a), 0), (math.cos(a), -math.sin(a), 0), (0, 0, 1))).to_4x4()
def curl(name): return -1 if TURNS[name] > 180 else 1            # left and right arms curl the opposite way
LINES = {n: [placed(n) @ Vector((p.x, p.y * curl(n), p.z)) for p in ARM] for n in TURNS}
LINES["HookArm"] = curve([(0, .6, -1.95), (0, 1.2, -1.98), (0, 1.8, -2.24), (0, 2.35, -2.74)])
JOINTS = {n: 4 for n in TURNS}; JOINTS["HookArm"] = 3
def at_share(line, t): t = min(.9999, max(0, t)) * (len(line) - 1); i = int(t); return line[i].lerp(line[i + 1], t - i)


def KIND(r):
    X, Y, Z, hinge, limb, rig = r["X"], r["Y"], r["Z"], r["hinge"], r["limb"], r["SeaRig"]; path = lambda *stops: r["path"](BEATS, *stops)
    calm = path((0, 1), (1.2, 1), (1.65, 0), (3.2, 0), (3.9, 1)); sway = lambda x: math.sin(x) * calm(x)          # the idle waves stop while it hides
    tuck = path((0, 0), (1.15, 0), (1.32, -.12), (1.72, 1), (3.16, 1), (3.34, -.32), (3.62, .1), (3.95, 0))      # 1 is tucked in, below 0 is flung wide
    fins = []
    for i, (name, turn) in enumerate(TURNS.items()):
        d = placed(name) @ Vector((1, 0, 0)); down = Z.cross(d); f = limb(name, "Body", d, [(down, 7, 4, 0), (Z, 4, 5, 1.5)], bones=4, lag=.85, delay=i * 1.9)
        for b in f["bones"]: b["moves"] = [(axis, size, 0, lambda x, late=late: math.sin(x - late) * calm(x)) for axis, size, late in b["moves"]]      # each arm waves in its own time, but all stop together
        for j, b in enumerate(f["bones"]): b["moves"].append((down, (47, 31, 76, 21)[j], j * .14 + (i * 3 % 7) * .05, tuck))
        f["bones"][0]["slides"] = [(Z * 1.4 - d * .25, 1, (i * 3 % 7) * .05, tuck)]; fins.append(f)
    # the hook hangs straight down under the bobber while it hides. Then it is pulled up and back, and swipes
    raise_ = path((0, 0), (1.15, 0), (1.32, .15), (1.75, -1), (3.16, -1), (3.42, .55), (3.55, .6), (3.8, -.42), (4.2, .12), (4.6, 0))
    swipe = path((0, 0), (3.1, 0), (3.5, -1), (3.86, 1), (4.35, -.12), (4.7, 0)); hide = path((0, 0), (1.25, 0), (1.75, 1), (3.16, 1), (3.36, 0))
    f = limb("HookArm", "Body", Y, [(X, 5, 3, .4), (Z, 4, 3, 1.4)], bones=3, lag=.6); f["wave"] = sway
    for j, b in enumerate(f["bones"]): b["moves"] += [(Z, (18, 12, 8)[j], j * .2, swipe), (X, (18, 18, 14)[j], j * .2, raise_)]
    f["bones"][0]["slides"] = [(Vector((0, -1.05, .85)), 1, 0, hide)]
    fins += [f, hinge("Hook", "HookArm3", Y, [(Z, 14, .7, swipe), (X, 6, 1.9, sway), (X, 18, .6, raise_)])]
    # the bobber is the lid. It drops over the eyes, lifts a little to peek, then pops up
    lid = path((0, 0), (1.2, 0), (1.36, .16), (1.7, -1.95), (1.85, -1.92), (2.62, -1.92), (2.76, -.5), (2.98, -.5), (3.1, -1.92), (3.18, -1.92), (3.36, .4), (3.62, -.14), (3.9, .06), (4.2, 0))
    tip = path((0, 1), (1.2, 1), (1.7, 0), (2.62, 0), (2.76, 1.7), (2.98, 1.7), (3.1, 0), (3.36, 3.0), (3.65, -.4), (4.1, 1)); look = path((0, 0), (2.66, 0), (2.76, -1), (2.84, -1), (2.95, 1), (3.0, 1), (3.12, 0))
    shy = path((0, 0), (1.25, 0), (1.6, 1), (2.62, 1), (2.76, 0), (2.98, 0), (3.1, 1), (3.18, 1), (3.36, 0))      # the eyes sink in while the lid is down
    fins += [hinge("Eyes", "Body", Y, [], slides=[(Y, -.5, 0, shy)]), hinge("Bobber", "Body", Z, [(X, 6, 0, tip), (Y, 2.5, 1, sway), (Z, 5, .6, sway)], slides=[(Z, .98, 0, lid)]),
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


m = StudModel("FalseHook", [("Yellow", "FFC21A", True), ("YellowDeep", "EDA40C", True), ("Sucker", "FFF0C8", False), ("Red", "DC2138", True), ("RedDeep", "B8142C", True),
    ("Cream", "FBEFE4", True), ("Shine", "FFF8F0", False), ("Silver", "A9A8BE", True), ("SilverLight", "D3D2E2", True), ("SilverDeep", "7F7D99", True), ("Ink", "14101C", False), ("White", "FFFFFF", False)], OUT)
def box(part, size, name, f, two=None):
    """One block around f. two: a second color for its +y half."""
    m.grid(part, {(0, j, 0): n for j, n in enumerate((name, two) if two else (name,))}, (size[0], size[1] / (2 if two else 1), size[2]), f @ Matrix.Translation([-q / 2 for q in size]))
def along(line, t, step, side):
    """A frame on the line at share t: x runs along it, y is the way `side` points."""
    return frame(at_share(line, t), at_share(line, t + step) - at_share(line, t - step), side)

# ---- head: a round knob that shows under the bobber, with big sly eyes
h = .52; m.part("Head", PIVOT)
m.grid("Head", {(i, j, k): "YellowDeep" if k == 0 else "Yellow" for i in range(-2, 3) for j in range(-2, 3) for k in range(3) if abs(i) + abs(j) < 4}, (h, h, h), Matrix.Translation((-h / 2, -h / 2, -2.16)))
m.part("Eyes", (0, 1, -1.36))
for g in (Matrix.Identity(4), MIRROR):
    f = g @ frame((.8, 1.2, -1.36), (1, -.42, .46), (-.46, 0, 1))                         # x runs outward along the slant, -z looks out
    box("Eyes", (.98, .66, .3), "White", f @ Matrix.Translation((0, -.14, 0)))
    box("Eyes", (.27, .3, .3), "Ink", f @ Matrix.Translation((-.12, -.18, -.06)))
    box("Eyes", (1.12, .24, .44), "Ink", f @ Matrix.Translation((.02, .27, -.06)))

# ---- bobber: a ball, widest where red meets cream, with a square shine
b = .4; u = .42; m.part("Bobber", (0, 0, 0)); DOME = (3.2, 4.3, 4.6, 4.6, 4.3, 3.7, 2.6)
bob = {(i, j, k): "Cream" if k < 3 else "RedDeep" if k == 3 else "Red" for k, r in enumerate(DOME) for i in range(-4, 5) for j in range(-4, 5) if math.hypot(i, j) <= r}
for i, k in ((-2, 5), (-1, 5)): bob[i, max(j for j in range(5) if (i, j, k) in bob), k] = "Shine"
m.grid("Bobber", bob, (b, b, u), Matrix.Translation((-b / 2, -b / 2, -.72)))
box("Bobber", (1.3, 1.3, .3), "SilverDeep", Matrix.Translation((0, 0, 2.33))); box("Bobber", (.8, .8, .3), "Silver", Matrix.Translation((0, 0, 2.55)))
q = .29; m.part("Ring", (0, 0, 2.68))
m.grid("Ring", {(i, 0, k): "SilverLight" if k > 2 else "Silver" if k else "SilverDeep" for i in range(5) for k in range(5) if (i in (0, 4)) != (k in (0, 4))}, (q, .4, q), Matrix.Translation((0, 0, 2.62)) @ Matrix.Rotation(math.radians(48), 4, "Z") @ Matrix.Translation((-2.5 * q, -.2, 0)))

# ---- arms: square pieces that follow the curve and get thinner, with cream suckers on the side that curls
def pieces(name, line, wide, count, side, colors, deep=1):
    long = sum((b - a).length for a, b in zip(line, line[1:]))
    for k in range(count): t = (k + .5) / count; w = wide(t); box(name, (long / count + w * .25, w, w * deep), colors(k), along(line, t, .5 / count, side))
for name in TURNS:
    line = LINES[name]; side = placed(name).to_3x3() @ Vector((0, 1, 0)); m.part(name, line[0]); wide = lambda t: .84 - .5 * t; n = 8
    pieces(name, line, wide, n, side, lambda k: "YellowDeep" if k == n - 1 else "Yellow", .9)
    for k in (2, 3, 4, 5, 6):
        t = (k + .5) / n; f = along(line, t, .5 / n, side); w = wide(t); out = placed(name).to_3x3() @ Vector((1, 0, 0)); z = f.to_3x3().col[2]; up = 1 if (z.x * out.x + z.y * out.y) * (1 if k < 5 else 0) + z.z * (1 if k > 4 else 0) > 0 else -1
        box(name, (w * .58, w * .58, .2), "Sucker", f @ Matrix.Translation((0, 0, up * w * .45)))
m.part("HookArm", LINES["HookArm"][0]); pieces("HookArm", LINES["HookArm"], lambda t: .98 - .24 * t, 4, Vector((1, 0, 0)), lambda k: "YellowDeep" if k == 3 else "Yellow")

# ---- the hook: a thick bend that thins out to a point, with a barb
m.part("Hook", (0, 2.05, -2.38)); HOOK = curve([(0, 1.95, -2.3), (0, 2.45, -2.95), (0, 3.15, -3.4), (0, 3.95, -3.4), (0, 4.6, -2.98), (0, 4.82, -2.32), (0, 4.5, -1.76), (0, 3.9, -1.58), (0, 3.2, -1.72)])
pieces("Hook", HOOK, lambda t: .5 + .34 * math.sin(math.pi * min(1, t * 1.15)) - .42 * max(0, t - .55) / .45, 12, Vector((1, 0, 0)), lambda k: "SilverDeep" if k in (1, 2, 3, 4) else "Silver" if k in (0, 5, 6) else "SilverLight")
for size, at in (((.7, .4, .36), (0, 3.86, -1.96)), ((.55, .22, .2), (0, 4.15, -2.38))): box("Hook", size, "SilverLight", frame(at, (0, .55, -.84), (1, 0, 0)))
