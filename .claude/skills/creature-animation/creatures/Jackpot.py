"""Jackpot, a laughing red koi whose scales are big gold coins that chime in a row. Sheet 09-Secret-and-Forgotten/82-84-Secret.png, row 1."""
BEATS = 4


def KIND(r):
    """A lazy koi swim. Once per loop it laughs: the coins flip open one after another from head to tail, and then all of them jingle together."""
    X, Y, Z, path, hinge, limb, pair = r["X"], r["Y"], r["Z"], r["path"], r["hinge"], r["limb"], r["pair"]
    laugh = path(BEATS, (0, 0), (.3, 0), (.52, -.5), (.8, 1), (1.06, -.4), (1.32, 1), (1.58, -.4), (1.84, 1), (2.1, -.4), (2.36, 1), (2.62, -.4), (2.95, 1), (3.35, .85), (3.8, 0))
    nod = path(BEATS, (0, 0), (.25, 0), (.5, -.4), (.9, 1), (1.3, .6), (1.7, 1), (2.1, .6), (2.5, 1), (3.1, .9), (3.8, 0))
    # one coin: a tiny dip, a big pop, a bounce, and later the jingle of all coins together
    pop = path(BEATS, (0, 0), (.12, -.06), (.36, 1), (.54, .97), (.84, .0), (.98, .2), (1.14, 0), (BEATS, 0))
    def jingle(late): return path(BEATS, (0, 0), (2.95 + late, 0), (3.1 + late, 1), (3.26 + late, .1), (3.4 + late, .7), (3.55 + late, 0), (3.68 + late, .3), (3.8 + late, 0))
    coins = []
    for part, bone, t, n, at, order in COINS:
        late = math.tau * (.55 + 1.35 * order); ring = jingle(.1 * (order * 7 % 1)); lift = n.cross(t)
        coins.append(hinge(part, bone, n, [(lift, 84, late, pop), (lift, 26, 0, ring), (lift, 2.2, 1 + 4 * order, math.sin), (t, 9, late + .5, pop)], slides=[(n, .3, late, pop), (n, .08, 0, ring)]))
    f = r["KINDS"]["Fish"]
    return dict(spine=["Head", "Body", "Spine1", "Spine2", "Tail", "TailTip"], wave=.95, turn=(4, 7, 34), lobes=(.55, .8), seconds=1.6, beats=BEATS, bob=.12, roll=3,
        fins=[dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Head", moves=[(X, 7, 0, nod), (Z, 1.5, 2)])]),
              hinge("Jaw", "Face", Y, [(X, -20, 0, laugh)]),
              *pair(limb, "Whisker", "Face", X, [(Z, 7, 7, .4), (Y, 6, 6, 1.3), (X, 4, 5, .2)], bones=3, lag=.9),
              r["ripple"]("DorsalFin", "Spine1", Z, (5, 11, 19), lag=.9), *r["paddles"]("Fin", "Body", row=20, twist=22),
              *pair(limb, "Pelvic", "Body", -Z, [(X, 9, 7, .5), (Y, -7, -5, 1.2)], bones=2), *coins])


m = StudModel("Jackpot", [("Red", "D3222B", True), ("RedDeep", "A5161F", True), ("Gold", "FFD21F", True), ("Amber", "F2A20C", True), ("Cream", "FFEBCB", True),
    ("Mouth", "8E1420", False), ("Tongue", "FD787A", False), ("Ink", "2A1C28", False), ("Swirl", "F28C0F", False), ("Petal", "FFE07A", False), ("Hole", "7E0F18", False), ("Coin", "FFD21F", False), ("CoinDeep", "F5B80F", False)], OUT)
NAMES = {"r": "Red", "R": "RedDeep", "c": "Cream", "g": "Gold", "a": "Amber", "m": "Mouth"}
c = .8; NOSE, BOTTOM = 3.7, -2.05; BOTH = (Matrix.Identity(4), MIRROR); T = Matrix.Translation
def box(part, at, size, name, f=Matrix.Identity(4)): m.grid(part, {(0, 0, 0): name}, size, f @ T([a - b / 2 for a, b in zip(at, size)]))
for part, at in (("Head", (0, .5, -.1)), ("Jaw", (0, 2.5, -1.1)), ("Torso", (0, 0, 0)), ("Tail", (0, -3.0, .2)), ("DorsalFin", (0, -.4, 1.7))): m.part(part, at)

# ---- body. The mouth is a hole in the front of the face, and the lower lip is the jaw
place = lambda n: at_middle(c, NOSE - n * c, BOTTOM)
head = slices([("03300", "rrccc"), ("35530", "rrcmc"), ("35553", "rrccc"), ("35553", "rrccc")], NAMES)
head.update({(i, -j, 3): "Cream" for i in (-2, 2) for j in (2, 3)})
torso = slices([("35553", "rRRRc"), ("35553", "rRRRc"), ("35553", "rRRRc"), ("13330", "rRRcc")], NAMES)
m.grid("Head", head, (c,) * 3, place(0)); m.grid("Torso", torso, (c,) * 3, place(4))
m.grid("Jaw", slices([("3", "c"), ("3", "c")], NAMES), (c,) * 3, place(0)); box("Jaw", (0, 3.0, -1.2), (1.1, 1, .4), "Tongue")

# ---- face: laughing eyes that wrap around the corners, swirls on the cheeks, a gold flower on the forehead
for g in BOTH:
    box("Head", (1.68, 2.58, .92), (.84, .84, .2), "Ink", g); box("Head", (1.36, 2.88, .72), (.2, .24, .6), "Ink", g); box("Head", (1.98, 2.26, .72), (.24, .2, .6), "Ink", g)
    box("Head", (2.0, 1.2, -.5), (.14, .62, .62), "Swirl", g)
box("Head", (0, 0, 0), (.62, .62, .16), "Petal", T((0, 2.1, 1.95)) @ Matrix.Rotation(math.pi / 4, 4, "Z"))

# ---- fins: gold fans with a red border
q = 1.; m.grid("Tail", drawn([".rr", "ggr", "agr", "ggr", ".rr"], NAMES), (q, q, q), Matrix.Translation((-q / 2, -2.45, 2.7)))
q = 1.05; m.grid("DorsalFin", drawn(["rrr", "gag"], NAMES), (q, q, q), at_middle(q, .9, 1.8 + 2 * q))
q = .78; at = (1.8, .7, -1.1); both_sides(m, "Fin", at, drawn_flat(["ggr", "agr", ".r."], NAMES), (q, q, .4), frame(at, (.78, -.46, -.42), (0, .4, .92)) @ T((-.1, -q / 2, -.2)))
at = (.9, .5, -1.9); both_sides(m, "Pelvic", at, drawn_flat(["gr"], NAMES), (.75, .9, .4), frame(at, (.42, -.4, -.8), (0, 1, -.2)) @ T((-.15, -.45, -.2)))

# ---- whiskers: they start at the corners of the mouth, bend out and hang down
for side, g in (("Right", BOTH[0]), ("Left", MIRROR)):
    line = [Vector(p) for p in ((1.1, 3.4, .05), (2.1, 4.1, .2), (2.45, 4.5, -1.1), (3.2, 5.0, -2))]; m.part(side + "Whisker", g @ line[0])
    for a, b in zip(line, line[1:]): d = b - a; box(side + "Whisker", (d.length / 2, 0, 0), (d.length + .2, .3, .3), "Cream", g @ frame(a, d, (0, 1, .3)))

# ---- coins: big gold squares with a square hole, lying on each other like scales
COINS = []
def add_coin(name, q, n, half, bone, order, lean=14):
    n = Vector(n).normalized(); t = Vector((0, 1, 0)); t = (t - n * t.dot(n)).normalized(); k = math.radians(lean); t, n = t * math.cos(k) - n * math.sin(k), n * math.cos(k) + t * math.sin(k)      # front edge in, back edge out
    mid = Vector(q) + n * .12; f = Matrix((t.cross(n), t, n)).transposed().to_4x4(); f.translation = mid
    foot = mid + t * half * .92 - n * .1; m.part(name, foot); box(name, (0, 0, 0), (2 * half, 2 * half, .3), "CoinDeep" if len(COINS) // 2 in (1, 2) else "Coin", f); box(name, (0, 0, 0), (half * .62, half * .62, .42), "Hole", f)
    COINS.append((name, bone, t, n, foot, order))
SPOTS = [((1.7, -.25, 1.3), (.75, 0, .66), .82, "Body", 0), ((2.05, -.2, -.35), (1, 0, -.1), .8, "Body", .2), ((1.65, -1.55, 1.2), (.75, -.1, .66), .74, "Spine1", .45), ((1.98, -1.5, -.3), (1, -.1, -.1), .7, "Spine1", .6), ((1.25, -2.65, .55), (.9, -.2, .3), .62, "Spine2", .95)]
for i, (q, n, half, bone, order) in enumerate(SPOTS):
    for side, k in (("Right", 1), ("Left", -1)): add_coin(f"{side}Coin{i + 1}", (q[0] * k, *q[1:]), (n[0] * k, *n[1:]), half, bone, order)
