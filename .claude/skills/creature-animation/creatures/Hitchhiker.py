"""Hitchhiker, a grumpy blue octopus that hides under a rusty bucket and marches in eight rain boots. Sheet 09-Secret-and-Forgotten/82-84-Secret.png, row 2."""
TURNS = [math.tau * (i + .5) / 8 for i in range(8)]              # the way each arm points, front right first
BEATS, SECONDS = 5, 1.4
ANKLE = (3.75, 1.35)                                              # where an arm goes into its boot: out from the middle, and up
SMOOTH = lambda t: min(1, max(0, t)) ** 2 * (3 - 2 * min(1, max(0, t)))


def KIND(r):
    """The boots march three rounds in a wave around the body, straight up and flat down. Then it ducks, tips its bucket up to peek left and right,
    and drops it: the bucket bounces and the handle clanks after it. The boots stand on the ground by themselves, and each arm is solved to reach from the body to its boot."""
    X, Y, Z, hinge, Quaternion = (r[k] for k in ("X", "Y", "Z", "hinge", "Quaternion")); N = round(BEATS * SECONDS * 30); path = lambda *stops: r["path"](BEATS, *stops)
    def table(f):
        """A wave from one value per frame."""
        v = [f(i / N * BEATS) for i in range(N)]; w = lambda x: v[round(x / math.tau / BEATS * N) % N]; w.steady = True; return w
    P = lambda f: (lambda t: f(t * math.tau))
    march = P(path((0, .15), (.35, 1), (2.9, 1), (3.25, 0), (4.8, 0)))
    ring = lambda late, wave: lambda t: march(t) * wave(math.tau * (t - .3) - late)
    tip = P(path((3.05, -3.5), (3.4, -13.5), (3.7, 23), (3.84, 18), (4.3, 20), (4.45, -14), (4.57, 1), (4.69, -9.5), (4.79, -2), (4.9, -3.5)))
    duck = P(path((3.05, 0), (3.4, -.3), (3.68, .32), (3.84, .25), (4.3, .28), (4.46, -.24), (4.62, .05), (4.8, 0)))
    look = P(path((3.7, 0), (3.88, 15), (3.98, 15), (4.16, -15), (4.26, -15), (4.42, 0)))
    clank = P(path((3.1, 0), (3.42, 9), (3.74, -30), (3.92, 8), (4.06, -6), (4.3, 2), (4.46, -14), (4.58, 46), (4.72, -32), (4.85, 20), (4.97, -11), (5.08, 5)))
    pop = P(path((3.4, 0), (3.72, 1), (4.0, .75), (4.12, 1), (4.3, .9), (4.46, 0)))
    pitch, roll, yaw = (lambda t: 2.6 * ring(0, math.sin)(t) + 24 * max(0, duck(t)) - 8 * max(0, -duck(t))), (lambda t: 2.6 * ring(0, math.cos)(t)), (lambda t: look(t) + 3 * ring(.8, math.sin)(t))
    up = lambda t: duck(t) + .05 * march(t) * math.sin(math.tau * 8 * t)
    def stomp(i):
        def f(t):                                                # a quick lift and a faster stamp, three times
            for k in range(3):
                s = t - .06 - k * .98 - i / 8 * .98
                if 0 < s < .24: return SMOOTH(s / .24)
                if .24 <= s < .4: return 1 - ((s - .24) / .16) ** 2
            return 0
        return f
    parts = {o.name: o for o in m.objects}; at = parts["Head"].location.copy(); arms = []
    def trunk(t): return Matrix.Translation(at + Z * up(t)) @ (Quaternion(X, math.radians(pitch(t))) @ Quaternion(Y, math.radians(roll(t))) @ Quaternion(Z, math.radians(yaw(t)))).to_matrix().to_4x4() @ Matrix.Translation(-at)
    trunks = [trunk(i / N * BEATS) for i in range(N)]
    def solve(i):
        """Four angles per frame that keep the end of the arm in its boot: a turn at the shoulder, and three bends."""
        o, boot = parts[f"Arm{i + 1}"], parts[f"Boot{i + 1}"].location; d = Vector((math.cos(TURNS[i]), math.sin(TURNS[i]), 0)); bend = d.cross(Z); f = stomp(i)
        rel = [v.co for v in o.data.vertices]; way = (sum(rel, Vector()) / len(rel)).normalized(); far = max(p.dot(way) for p in rel); joints = [o.location + way * far * j / 3 for j in range(3)]
        def hand(M, a):
            for j, q in enumerate((Quaternion(Z, a[0]) @ Quaternion(bend, a[1]), Quaternion(bend, a[2]), Quaternion(bend, a[3]))): M = M @ Matrix.Translation(joints[j]) @ q.to_matrix().to_4x4() @ Matrix.Translation(-joints[j])
            return M
        ends = (boot.copy(), boot - Z * .35)
        def miss(n, a):
            M = hand(trunks[n], a); h = f(n / N * BEATS); goal = Matrix.Translation(Z * 1.0 * h + d * .12 * h) ; out = []
            for w, p in zip((1, .35), ends): out += [q * w for q in (M @ p - goal @ p)]
            return np.array(out + [.05 * v for v in a])
        a = np.zeros(4); rows = []
        for n in range(-6, N):
            for _ in range(5):
                e = miss(n % N, a); J = np.array([(miss(n % N, a + np.eye(4)[k] * 1e-3) - e) / 1e-3 for k in range(4)]).T; a = a - np.linalg.lstsq(J, e, rcond=None)[0]
            if n >= 0: rows.append(np.degrees(a))
        wave = lambda k: table(lambda t: float(rows[round(t / BEATS * N) % N][k])); n = f"Arm{i + 1}"; lift = table(f)
        arms.append(dict(part=n, shape="limb", facing=d, wave=math.sin, bones=[dict(name=n + "1", parent="Trunk", moves=[(Z, 1, 0, wave(0)), (bend, 1, 0, wave(1))]),
            dict(name=n + "2", parent=n + "1", moves=[(bend, 1, 0, wave(2))]), dict(name=n + "3", parent=n + "2", moves=[(bend, 1, 0, wave(3))])]))
        return hinge(f"Boot{i + 1}", "Root", d, [(bend, 9, 0, lift)], slides=[(Z, 1.0, 0, lift), (d, .12, 0, lift)])
    boots = [solve(i) for i in range(8)]
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, beats=BEATS, seconds=SECONDS, bob=0, roll=0,
        fins=[dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Trunk", parent="Root", moves=[(X, 1, 0, table(pitch)), (Y, 1, 0, table(roll)), (Z, 1, 0, table(yaw))], slides=[(Z, 1, 0, table(up))])]),
              hinge("Brow", "Trunk", Y, [(X, -5, 0, table(pop))], slides=[(Z, .16, 0, table(pop))]),
              hinge("Bucket", "Trunk", Z, [(X, 1, 0, table(lambda t: tip(t) + 2.6 * ring(1.0, math.sin)(t))), (Y, 1, 0, table(lambda t: 3 * ring(1.0, math.cos)(t)))]),
              hinge("Handle", "Bucket", Z, [(X, 1, 0, table(lambda t: clank(t) + 7 * ring(1.9, math.sin)(t)))]), *arms, *boots])


m = StudModel("Hitchhiker", [("Red", "E04F36", True), ("RedDeep", "B93A28", True), ("Stripe", "FBEBDD", True), ("Rust", "A35A30", True), ("RustDeep", "74402B", True), ("Grey", "A79DAE", True), ("GreyDeep", "7C7386", True),
    ("Blue", "4DA6E6", True), ("BlueDeep", "2E82C4", True), ("Sucker", "F0DDDA", False), ("SuckerDeep", "C9A9AB", False), ("Boot", "FFCB1F", True), ("BootDeep", "EDA40E", True), ("Sole", "4A3B42", True),
    ("Ink", "17152A", False), ("Eye", "FFE03A", False)], OUT)
c = .25; s = (c, c, c)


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


# ---- head: a soft dome that fits inside the bucket, with a skirt where the arms start
def in_head(x, y, z):
    r = math.hypot(x, y)
    if z > 2.4: return (r / 1.78) ** 2.3 + ((z - 2.4) / 2.2) ** 2.3 < 1
    return z > 1.1 and r < 1.78 - .75 * ((2.4 - z) / 1.3) ** 2
ch = .28; head = solid(in_head, (-2, -2, .9), (2, 2, 4.7), ch, lambda x, y, z: "BlueDeep" if z < 2.0 else "Blue")
m.part("Head", (0, 0, 1.9))
GLARE = ["K K K . . . . . . .", "K Y Y K K K . . . .", "K Y Y I I I K K K .", "K Y Y I I I Y Y K K", "K Y Y I W I Y Y Y K", "K Y Y I I I Y Y Y K", ". K Y Y Y Y Y Y K .", ". . K K K K K K . ."]
class Plain:                              # the eye plates in as few blocks as possible
    def grid(self, part, plate, scale, f): draw(part, {b[:2]: v for b, v in plate.items() if b[2] == 0}, scale[0], .3, f @ Matrix.Translation((0, 0, scale[2] - .3)))
eyes(Plain(), "Head", head, ch, at=(.88, 1.5, 3.48), out=(.42, .9, .02), size=1.3, pattern=GLARE, colors={"K": "Ink", "Y": "Eye", "I": "Ink", "W": "Sucker"}, skin="Ink")
mouth(m, "Head", head, ch, z=2.6, pattern=["..XXXX..", ".XX..XX.", "XX....XX"], size=.1)
m.grid("Head", head, (ch,) * 3)
m.part("Brow", (0, 1.4, 4)); f = frame((.02, 1.36, 3.62), (1, -.24, .46), (0, 1, 0))
for g in (f, MIRROR @ f): m.grid("Brow", {(i, j, k): "Blue" if k else "BlueDeep" for i in range(6) for j in (0, 1) for k in (0, 1)}, (.26, .24, .19), g)

# ---- bucket, drawn upright with its rim at 0 and then tilted back around the rear edge of the rim
TILT = Matrix.Translation((0, -2.5, 3.1)) @ Matrix.Rotation(math.radians(14), 4, "X") @ Matrix.Translation((0, 2.6, 0))
import random; dice = random.Random(8)
RUST = [(dice.uniform(-math.pi, math.pi), dice.uniform(.2, 3.3), dice.uniform(.45, .85), dice.uniform(.3, .6)) for _ in range(14)] + [(1.75, 2.7, .6, .4), (1.2, .9, .4, .35), (2.6, 2.6, .5, .5), (2.9, 1.6, .5, .5)]
def rust(x, y, z):
    a = math.atan2(y, x); best = 9
    for u, v, w, h in RUST: d = (a - u + math.pi) % math.tau - math.pi; best = min(best, abs(d) * 2.1 / w + abs(z - v) / h)
    return best + .35 * math.sin(a * 9 + 2) * math.sin(z * 8 + a * 3)
wide = lambda z: 2.42 - .19 * z + (.2 if z < .5 else 0)
def in_bucket(x, y, z):
    r = math.hypot(x, y); return r < wide(z) and (r > wide(z) - .54 or 2.75 < z < (3.25 if r < 1.35 else 9))
def bucket_skin(x, y, z):
    r = math.hypot(x, y)
    if z < 2.75 and all(in_bucket(*p) for p in ((x + math.copysign(.28, x), y, z), (x, y + math.copysign(.28, y), z), (x, y, z + .28))): return "RustDeep"
    q = rust(x, y, z) if z < 3.25 else 9 if r > 1.35 else rust(x + 1, y * 1.4, 2.6)
    if q < .45: return "RustDeep"
    if q < 1: return "Rust"
    return "RedDeep" if z < .5 or z > 3.25 and r > 1.35 else "Stripe" if 1.25 < z < 2.0 else "Red"
cb = .28; bucket = solid(in_bucket, (-2.8, -2.8, 0), (2.8, 2.8, 3.55), cb, bucket_skin)
m.part("Bucket", TILT @ Vector((0, -2.6, 0))); m.grid("Bucket", bucket, (cb,) * 3, TILT)

# handle: a square wire with bolts and a rusty grip
BOLT = 2.0; m.part("Handle", TILT @ Vector((0, 0, BOLT))); wire = {}
points = [Vector(p) for p in ((2.38, 0, BOLT), (2.42, 0, 3.3), (2.0, 0, 4.15), (1.2, 0, 4.6), (0, 0, 4.7))]
for p, q in zip(points, points[1:]):
    for t in range(25):
        a = [round(v / c) for v in p.lerp(q, t / 24)]
        for i in (-1, 0):
            for j in (-1, 0):
                for k in (-1, 0): wire[a[0] + i, a[1] + j, a[2] + k] = "Grey"
wire = {b: v for b, v in {**mirrored(wire), **wire}.items() if abs(b[0] + .5) > 4}
m.grid("Handle", wire, s, TILT)
m.grid("Handle", {(i, j, k): "RustDeep" if i in (-3, 2) or (i, k) in ((-1, 1), (0, 1)) and j else "Rust" for i in range(-3, 3) for j in (-1, 0) for k in (0, 1)}, (.36, .36, .36), TILT @ Matrix.Translation((0, 0, 4.22)))
for k in (1, -1):
    m.grid("Handle", {(i, j, 0): "GreyDeep" for i in (-1, 0) for j in (-1, 0)}, (.42, .42, .55), TILT @ Matrix(((0, 0, k, 1.95 * k), (0, 1, 0, 0), (1, 0, 0, BOLT), (0, 0, 0, 1))))
    m.grid("Handle", {(0, 0, 0): "Grey"}, (.42, .42, .3), TILT @ Matrix(((0, 0, k, 2.5 * k), (0, 1, 0, -.21), (1, 0, 0, BOLT - .21), (0, 0, 0, 1))))

# ---- arms, all from one drawing that points along X, with pale suckers on both sides, and a boot on each
PATH = [(1.2, 1.9, .5), (2.1, 2.1, .5), (2.75, 2.5, .5), (3.3, 2.52, .5), (3.68, 2.1, .46), (3.75, 1.5, .4), (3.75, 1.2, .3)]
def arm_skin(x, y, z):
    near = min(((x - a - (b - a) * t / 8) ** 2 + (z - p - (q - p) * t / 8) ** 2, p + (q - p) * t / 8) for (a, p, _), (b, q, _) in zip(PATH, PATH[1:]) for t in range(9)); return "BlueDeep" if z < near[1] - .22 or x < 3.5 and z < 1.5 else "Blue"
arm = tube([(a, 0, b, w) for a, b, w in PATH], ch, arm_skin)
e = .26
boot = {(i, j, k): "BootDeep" if k == 3 or k == 0 and i > 3 else "Boot" for k, n in enumerate((6, 6, 4, 4)) for i in range(n) for j in range(-2, 2) if not (k == 1 and i == 5 and j in (-2, 1))}
sole = {(i, j, 0): "Sole" for i in range(6) for j in range(-2, 2)}; cuff = {(i, j, 0): "Boot" for i in range(4) for j in range(-2, 2)}
for n, turn in enumerate(TURNS):
    F = Matrix.Rotation(turn, 4, "Z"); name = f"Arm{n + 1}"
    m.part(name, F @ Vector((1.35, 0, 1.95))); m.grid(name, arm, (ch,) * 3, F)
    for side in (1, -1):
        for x, z in ((2.0, 1.78), (2.45, 1.98), (2.92, 2.12), (3.36, 1.95)):
            g = F @ Matrix(((side, 0, 0, x), (0, 0, side, .53 * side), (0, 1, 0, z), (0, 0, 0, 1)))
            m.grid(name, {(0, 0, 0): "Sucker"}, (.38, .38, .18), g @ Matrix.Translation((-.19, -.19, 0))); m.grid(name, {(0, 0, 0): "SuckerDeep"}, (.16, .16, .05), g @ Matrix.Translation((-.08, -.08, .17)))
    name = f"Boot{n + 1}"; root = ANKLE[0] - 2 * e
    m.part(name, F @ Vector((ANKLE[0], 0, ANKLE[1])))
    m.grid(name, sole, (.28, .3, .24), F @ Matrix.Translation((root - .06, 0, 0))); m.grid(name, boot, (e, e, e), F @ Matrix.Translation((root, 0, .22))); m.grid(name, cuff, (.3, .3, .26), F @ Matrix.Translation((root - .08, 0, .22 + 4 * e - .02)))
