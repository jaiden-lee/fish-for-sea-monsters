"""Hitchhiker, a grumpy blue octopus that hides under a rusty bucket and marches in eight rain boots. Sheet 09-Secret-and-Forgotten/82-84-Secret.png, row 2."""
TURNS = [math.tau * (i + .5) / 8 for i in range(8)]              # the way each arm points, front right first
BEATS, SECONDS = 5, 1.4
ANKLE = (3.8, 1.35)                                              # where an arm goes into its boot: out from the middle, and up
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


m = StudModel("Hitchhiker", [("Red", "E04F36", True), ("RedDeep", "B93A28", True), ("Stripe", "FBEBDD", True), ("Rust", "A35A30", True), ("RustDeep", "74402B", True), ("Grey", "A79DAE", True),
    ("Blue", "4DA6E6", True), ("BlueDeep", "2E82C4", True), ("Sucker", "F0DDDA", False), ("Boot", "FFCB1F", True), ("Cuff", "E8A512", True), ("Sole", "4A3B42", True), ("Ink", "17152A", False), ("Eye", "FFE03A", False)], OUT)
T = Matrix.Translation; I = Matrix.Identity(4)
def box(part, at, size, name, f=I): m.grid(part, {(0, 0, 0): name}, size, f @ T([a - b / 2 for a, b in zip(at, size)]))
def bar(part, a, b, wide, deep, name, side, f=I): a, b = Vector(a), Vector(b); box(part, ((b - a).length / 2, 0, 0), ((b - a).length, wide, deep), name, f @ frame(a, b - a, side))

# ---- head: a round blue body. Its top is inside the bucket, and shows when the bucket tips up
h = .92; m.part("Head", (0, 0, 1.9)); m.part("Brow", (0, 1.4, 4)); head = {}
for k, row in enumerate(((0, 3, 3, 3, 0), (3, 5, 5, 5, 3))):
    for j, w in enumerate(row, -2): head.update({(i, j, k): ("BlueDeep", "Blue")[k] for i in range(-(w // 2), w // 2 + 1) if w})
m.grid("Head", head, (h, h, 1.1), T((-h / 2, -h / 2, 1.0)))
box("Head", (0, .05, 4.05), (3.5, 3.6, 2.5), "Blue")
for g in (I, MIRROR):                     # big yellow eyes with a dark rim, cut off by heavy brows
    f = g @ T((1.0, 1.72, 3.86)) @ Matrix.Rotation(math.radians(-24), 4, "Z")
    box("Head", (0, 0, 0), (1.75, .5, 1.45), "Ink", f); box("Head", (0, .06, 0), (1.42, .56, 1.12), "Eye", f); box("Head", (-.18, .12, -.05), (.5, .6, .74), "Ink", f)
    box("Brow", (0, 0, 0), (2.0, 1.0, .55), "BlueDeep", g @ T((.98, 1.8, 4.6)) @ Matrix.Rotation(math.radians(-24), 4, "Z") @ Matrix.Rotation(math.radians(-22), 4, "Y"))
    box("Head", (.2, 0, 0), (.52, .3, .2), "Ink", g @ T((0, 2.28, 3.0)) @ Matrix.Rotation(math.radians(24), 4, "Y"))

# ---- bucket, drawn upright with its rim at 0 and then tilted back around the rear edge of the rim
TILT = T((0, -2.5, 3.75)) @ Matrix.Rotation(math.radians(14), 4, "X") @ T((0, 2.6, 0))
b, t = .8, .84
RUST = {(0, 3, 1): "Rust", (-2, 2, 2): "RustDeep", (2, 2, 1): "Rust", (-3, 1, 1): "Rust", (-3, -1, 0): "Rust", (3, -1, 2): "Rust", (3, -1, 1): "RustDeep", (3, 1, 0): "Rust",
    (1, -3, 2): "Rust", (0, -3, 1): "RustDeep", (1, 2, 3): "Rust", (-2, 0, 3): "Rust", (2, -1, 3): "RustDeep", (-1, 3, 0): "RustDeep", (-1, 1, 4): "Rust", (0, 1, 4): "RustDeep", (1, -1, 4): "Rust"}
pail = {}
for k, row in enumerate(((5, 7, 7, 7, 7, 7, 5), (3, 5, 7, 7, 7, 5, 3), (3, 5, 7, 7, 7, 5, 3), (0, 5, 5, 5, 5, 5, 0), (0, 3, 5, 5, 5, 3, 0))):
    for j, w in enumerate(row, -3): pail.update({(i, j, k): RUST.get((i, j, k), "RedDeep" if k == 0 or k == 4 and max(abs(i), abs(j)) < 2 else "Stripe" if k == 2 else "Red") for i in range(-(w // 2), w // 2 + 1) if w})
m.part("Bucket", TILT @ Vector((0, -2.6, 0))); m.grid("Bucket", pail, (b, b, t), TILT @ T((-b / 2, -b / 2, 0)))

# handle: a big arch of grey wire from bolt to bolt, with a rusty grip
BOLT = 2.0; m.part("Handle", TILT @ Vector((0, 0, BOLT))); ARCH = [(3.0, 0, 1.9), (3.0, 0, 4.0), (2.25, 0, 5.1), (.9, 0, 5.55)]
for g in (I, MIRROR):
    box("Handle", (2.95, 0, BOLT), (.75, 1.0, 1.0), "Grey", TILT @ g)
    for p, q in zip(ARCH, ARCH[1:]): p, q = Vector(p), Vector(q); d = (q - p).normalized() * .1; bar("Handle", p - d, q + d, .46, .46, "Grey", (0, 1, 0), TILT @ g)
box("Handle", (0, 0, 5.6), (2.3, .85, .85), "Rust", TILT)

# ---- arms, all from one drawing that points along X: a high arch, with pale suckers along the under side, and a boot on every one
PATH = [(1.2, 2.1), (3.05, 2.6), (3.85, 1.95), (3.85, 1.1)]
for n, turn in enumerate(TURNS):
    F = Matrix.Rotation(turn, 4, "Z"); name = f"Arm{n + 1}"; m.part(name, F @ Vector((1.35, 0, 1.95)))
    for i, (p, q) in enumerate(zip(PATH, PATH[1:])):
        p, q = Vector((p[0], 0, p[1])), Vector((q[0], 0, q[1])); d = (q - p).normalized() * .2; w = (1.1, 1.0, .88)[i]; bar(name, p - d, q + d, w, w, ("Blue", "Blue", "BlueDeep")[i], (0, 1, 0), F)
    for x, z in ((2.35, 1.92), (3.15, 1.98)): box(name, (x, 0, z), (.52, 1.22, .52), "Sucker", F)
    name = f"Boot{n + 1}"; m.part(name, F @ Vector((ANKLE[0], 0, ANKLE[1])))
    box(name, (4.1, 0, .14), (1.85, 1.24, .28), "Sole", F); box(name, (4.1, 0, .55), (1.68, 1.1, .6), "Boot", F); box(name, (3.8, 0, 1.0), (1.06, 1.04, .7), "Boot", F); box(name, (3.8, 0, 1.4), (1.26, 1.3, .3), "Cuff", F)
