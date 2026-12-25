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
              *pair(limb, "Pelvic", "Body", -Z, [(X, 9, 7, .5), (Y, -7, -5, 1.2)], bones=2), *pair(limb, "RearPelvic", "Spine2", -Z, [(X, 8, 6, 1.5), (Y, -7, -5, 2.1)], bones=2), *coins])


m = StudModel("Jackpot", [("Red", "D3222B", True), ("RedDeep", "A5161F", True), ("Gold", "FFD21F", True), ("Amber", "F2A20C", True), ("Cream", "FFEBCB", True),
    ("Mouth", "8E1420", False), ("Tongue", "FD787A", False), ("Ink", "2A1C28", False), ("Swirl", "F28C0F", False), ("Petal", "FFE07A", False), ("Hole", "7E0F18", False), ("Coin", "FFD21F", False), ("CoinDeep", "F5B80F", False)], OUT)
NAMES = {"r": "Red", "R": "RedDeep", "c": "Cream", "g": "Gold", "a": "Amber", "m": "Mouth"}
c = .8; NOSE, BOTTOM, TAIL = 3.9, -2.0, -3.3; BOTH = (("Right", Matrix.Identity(4)), ("Left", MIRROR)); T = Matrix.Translation; TURN = lambda a, axis: Matrix.Rotation(math.radians(a), 4, axis)
def box(part, at, size, name, f=Matrix.Identity(4)): m.grid(part, {(0, 0, 0): name}, size, f @ T([a - b / 2 for a, b in zip(at, size)]))
for part, at in (("Head", (0, .5, -.1)), ("Jaw", (0, 2.5, -1.2)), ("Torso", (0, 0, 0)), ("Tail", (0, TAIL, .2)), ("DorsalFin", (0, -.4, 1.7))): m.part(part, at)

# ---- body: plump and round, red on top and cream below, then a narrow tail stem. The mouth is a dark hole in the face, and the lower lip is the jaw
place = lambda n: at_middle(c, NOSE - n * c, BOTTOM)
head = slices([("05550", "rcccc"), ("05770", "rrccc"), ("35775", "rrccc"), ("35775", "rrccc")], NAMES)
head[0, -1, 3] = "Red"      # the red forehead dips down between the eyes
for i in (-1, 0, 1): head.pop((i, -1, 1)); head[i, -2, 1] = "Mouth"
head.update({(i, -2, 3): "Cream" for i in (-2, 2)})
torso = slices([("35775", "rRRRc"), ("13553", "rRRRc"), ("01100", "rRRRc")], NAMES)
m.grid("Head", head, (c,) * 3, place(0)); m.grid("Torso", torso, (c,) * 3, place(4))
m.grid("Torso", {(0, j, 0): "Red" for j in (0, 1)}, (1.0, 1.2, 1.25), T((-.5, TAIL - .3, -.45)))
JAW = BOTTOM + .45; m.grid("Jaw", slices([("3", "c"), ("3", "c")], NAMES), (c, c, c * .85), T((-c / 2, NOSE - .02, JAW - c * .85))); box("Jaw", (0, NOSE - .85, JAW), (1.6, 1.2, .5), "Tongue")

# ---- face: big laughing eyes on the front, a swirl on each side, a gold flower on the forehead
for _, g in BOTH:
    e = .25; m.grid("Head", {(i, 0, -r): "Ink" for r, row in enumerate([".xxx.", "x...x", "x...x"]) for i, ch in enumerate(row) if ch == "x"}, (e, .16, e), g @ T((1.2 - 2.5 * e, NOSE - .04, .72)))
    box("Head", (3.5 * c + .02, 2.5, -.4), (.16, .95, .95), "Swirl", g); box("Head", (3.5 * c + .06, 2.62, -.36), (.16, .5, .42), "Cream", g)
box("Head", (0, NOSE, -.24), (3.1, .14, .52), "Mouth")      # a wide top lip, so the mouth laughs
for turn, size in ((0, (1.7, .26, .3)), (90, (1.6, .26, .34)), (45, (.72, .72, .4))): box("Head", (0, 0, 0), size, "Petal", T((0, NOSE - 1.2, 1.62)) @ TURN(-45, "X") @ TURN(turn, "Z"))      # it rests on the two steps of the forehead

# ---- fins: folded fans. Every rib is its own row of blocks, gold with a red end
def fan(part, at, along, up, ribs, wide, thick, g=Matrix.Identity(4), start=0.):
    """ribs: (degrees, length, blocks), in the plane of along and up."""
    for k, (turn, long, n) in enumerate(ribs):
        m.grid(part, {(i, 0, 0): "Red" if i == n - 1 else ("Gold", "Amber")[k % 2] for i in range(n)}, (long / n, wide, thick * (1 if k % 2 else 1.35)), g @ frame(at, along, up) @ TURN(turn, "Z") @ T((start, -wide / 2, -thick * (1 if k % 2 else 1.35) / 2)))
fan("Tail", (0, TAIL + .1, .2), (0, -1, 0), (0, 0, 1), [(-50, 3.5, 3), (-30, 3.4, 3), (-10, 3.0, 3), (10, 3.0, 3), (30, 3.4, 3), (50, 3.5, 3)], 1.12, .42)
fan("DorsalFin", (0, .8, 1.35), (0, -.25, 1), (0, 1, .25), [(-48, 2.55, 3), (-17, 2.75, 3), (14, 2.6, 3), (44, 2.2, 3)], 1.14, .4, start=.2)
for side, g in BOTH:
    at = Vector((2.45, 1.6, -1.15)); m.part(side + "Fin", g @ at); fan(side + "Fin", at, (.75, -.55, -.42), (.1, .55, .9), [(-34, 2.3, 3), (0, 2.55, 3), (34, 2.3, 3)], 1.0, .34, g)
    at = Vector((.95, 2.0, -1.75)); m.part(side + "Pelvic", g @ at); fan(side + "Pelvic", at, (.45, -.3, -.9), (0, 1, -.3), [(0, 1.6, 2)], 1.1, .32, g)
    at = Vector((.8, -.2, -1.5)); m.part(side + "RearPelvic", g @ at); fan(side + "RearPelvic", at, (.45, -.6, -.75), (0, .8, -.6), [(0, 1.7, 2)], 1.1, .32, g)

# ---- whiskers: they start at the corners of the mouth, bend out and hang down in an S
for side, g in BOTH:
    line = [Vector(p) for p in ((1.7, 3.8, -.25), (2.7, 4.3, -.1), (3.25, 4.5, -.85), (3.15, 4.6, -1.7), (3.8, 4.8, -2.3))]; m.part(side + "Whisker", g @ line[0])
    for k, (a, b) in enumerate(zip(line, line[1:])): d = b - a; w = .34 - .03 * k; box(side + "Whisker", (d.length / 2, 0, 0), (d.length + w * .8, w, w), "Cream", g @ frame(a, d, (0, 1, .3)))

# ---- coins: round and gold with a square hole, lying on each other in rows like scales
COINS = []
def add_coin(name, q, n, half, bone, order, shade, lean=13):
    n = Vector(n).normalized(); t = Vector((0, 1, 0)); t = (t - n * t.dot(n)).normalized(); k = math.radians(lean); t, n = t * math.cos(k) - n * math.sin(k), n * math.cos(k) + t * math.sin(k)      # front edge in, back edge out
    mid = Vector(q) + n * .12; f = Matrix((t.cross(n), t, n)).transposed().to_4x4(); f.translation = mid
    foot = mid + t * half * .92 - n * .1; m.part(name, foot)
    box(name, (0, 0, 0), (2 * half, 1.24 * half, .3), shade, f); box(name, (0, 0, 0), (1.24 * half, 2 * half, .3), shade, f)      # two crossed blocks look round
    box(name, (0, 0, 0), (half * .6, half * .6, .42), "Hole", f); COINS.append((name, bone, t, n, foot, order))
UP, OUTW, LOW = (.65, 0, .76), (1, 0, .05), (.95, 0, -.3)      # three rows, each one like roof tiles
SPOTS = [((1.65, 1.2, 1.6), UP, .74, "Body", 0), ((1.62, .25, 1.6), UP, .7, "Body", .3), ((1.35, -.65, 1.4), (.6, -.25, .75), .62, "Spine1", .6),
         ((2.86, 1.05, .32), OUTW, .74, "Body", .12), ((2.75, .1, .32), (1, -.12, .05), .7, "Body", .42), ((2.12, -.85, .25), (1, -.35, .05), .62, "Spine1", .72),
         ((2.78, .6, -.95), LOW, .66, "Body", .5), ((2.35, -.3, -.92), (.95, -.25, -.3), .6, "Body", .8)]
for i, (q, n, half, bone, order) in enumerate(SPOTS):
    for side, k in (("Right", 1), ("Left", -1)): add_coin(f"{side}Coin{i + 1}", (q[0] * k, *q[1:]), (n[0] * k, *n[1:]), half, bone, order, "CoinDeep" if i in (3, 4, 5) else "Coin")
