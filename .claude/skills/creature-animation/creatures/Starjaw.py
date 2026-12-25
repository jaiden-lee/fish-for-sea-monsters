"""Starjaw, a cosmic nautilus with an eagle's face and a black hole turning in its shell. Sheet 09-Secret-and-Forgotten/79-81-Secret.png, row 1."""
BEATS = 4; TILT = 38
FEATHERS = [(1.6, 312, 178, (.36, -.72, .60), (.62, .35, .7), 7.0, 3.9), (2.8, 318, 194, (.72, -.72, .28), (.85, .4, .3), 7.0, 3.7),      # half width, side pixels, direction, the way its face looks, length, width
            (3.1, 322, 214, (.80, -.72, -.05), (.9, .5, 0), 6.8, 3.6), (2.8, 318, 236, (.68, -.62, -.44), (.9, .4, -.35), 6.2, 3.3)]
ARMS = [(24, 1.16, -42, 24), (56, 1.08, -54, 26), (104, 1.0, -62, 32), (134, .92, -62, 36)]      # degrees from straight ahead, size, heading at the root, how much it bends back up
LEAN = .62                                                                                # how far the arms' curls tip over, so they show from above too
STARS = [75, 125, 175, 225, 275]                                                          # degrees around the black hole, from the front over the top
HOLE_R, STAR_R = 6.5, 7.95


def tilt_axis(a, k):
    """What a star turns around to lie flat once it leaves the slope of the shell."""
    return Vector((0, -math.sin(math.radians(a)) * k, math.cos(math.radians(a)) * k))


def KIND(r):
    """The shell drifts, the arms wave and the black holes never stop turning. Once per loop it feeds: the arms curl in, the stars spiral down the
    holes, which open wider, then it screeches with its feathers up while the arms and the stars burst back out."""
    X, Y, Z, path, hinge, smooth = r["X"], r["Y"], r["Z"], r["path"], r["hinge"], r["smooth"]; now = lambda x: x / math.tau % BEATS
    def turning(x): t = now(x); return t * 2 / BEATS + smooth((t - 1.0) / 1.9)                   # two calm turns, and one more while it feeds
    turning.steady = True
    curls = [path(BEATS, (.7, 0), (1.1, -.12), (2.05, 1), (2.2, 1), (2.6, -v), (2.95, -.75 * v), (3.8, 0)) for v in (.42, .62, .62, .3)]      # the last number is how high each pair flies up
    burst = path(BEATS, (2.1, 0), (2.6, 1), (3.0, .75), (3.9, 0))
    flare = path(BEATS, (.8, 0), (1.5, -.35), (2.0, -.3), (2.35, 1), (2.95, .9), (3.6, 0)); shiver = lambda x: math.sin(3 * x)
    beak = path(BEATS, (.0, 0), (.4, .16), (.8, 0), (1.95, -.1), (2.35, 1), (2.9, .85), (3.4, 0)); core = path(BEATS, (1.0, 0), (1.7, 1), (2.4, 1), (2.8, 0))
    fins = [hinge("Shell", "Body", -Y, [(X, 2.2, .9), (Z, 1.6, .3), (X, 5, 0, path(BEATS, (1, 0), (2.1, -1), (2.5, 1), (3.5, 0)))])]
    for side, k in (("Right", 1), ("Left", -1)):
        fins += [hinge(side + "Hole", "Shell", X * k, [(X, -360, 0, turning)]), hinge(side + "Core", "Shell", X * k, [], [(X * k, .95, 0, core)])]
        for i, a in enumerate(STARS):
            def at(x, i=i, a=a):
                """Where this star is: its distance from the middle, and its angle."""
                t = now(x); go = 1.05 + .13 * i; back = 2.32 + .05 * i
                if t < back: s = min(1, max(0, (t - go) / .85)); return STAR_R * (1 - s ** 2.1) if s < 1 else 0, math.radians(a - 200 * s ** 1.6)
                s = min(1, (t - back) / .75); q = 1 - (1 - s) ** 3; return STAR_R * (q + .1 * math.sin(math.pi * s) * s), math.radians(a + 130 * (1 - q))
            home = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)))) * STAR_R
            fins.append(hinge(f"{side}Star{i + 1}", "Shell", X * k, [(tilt_axis(a, k), -TILT, 0, lambda x, at=at: min(1, max(0, (STAR_R - at(x)[0]) / 1.8))), (X, 7, i * 1.3)], [(Y, 1, 0, lambda x, at=at, home=home: at(x)[0] * math.cos(at(x)[1]) - home.x),
                (Z, 1, 0, lambda x, at=at, home=home: at(x)[0] * math.sin(at(x)[1]) - home.y), (X * k, 1, 0, lambda x, at=at: star_depth(at(x)[0]) - star_depth(STAR_R))]))
    fins += [hinge("Face", "Body", Y, [(X, 3, 1.1), (Z, 3.5, .4), (Y, 1.5, 1.8), (X, 17, 0, path(BEATS, (.9, 0), (1.95, -.8), (2.4, 1), (2.95, .8), (3.7, 0)))]),
             hinge("Jaw", "Face", Y, [(X, -36, 0, beak)]), hinge("Crest", "Face", Z, [(X, -3, .8), (X, -32, 0, flare), (X, -1.5, 0, lambda x: shiver(x) * max(0, flare(x)))])]
    for i, (_, _, _, d, n, _, _) in enumerate(FEATHERS):
        for side, k in (("Right", 1), ("Left", -1)):
            d2, n2 = Vector((d[0] * k, d[1], d[2])), Vector((n[0] * k, n[1], n[2])); lift = d2.cross(n2).normalized()      # turns the tip toward the way the face looks
            fins.append(hinge(f"{side}Feather{i + 1}", "Face", d2, [(lift, 3, .9 + .35 * i), (lift, 36, .12 * i, flare), (lift, 2, .8 * i, lambda x: shiver(x) * max(0, flare(x)))]))
    for i, (turn, *_) in enumerate(ARMS):
        for side, k, late in (("Right", 1, 0), ("Left", -1, .6)):
            a = math.radians(turn); d = Vector((math.sin(a) * k, math.cos(a), 0)); down = Vector((math.cos(a) * k * LEAN, -math.sin(a) * LEAN, 1)).normalized().cross(d)
            f = r["limb"](f"{side}Arm{i + 1}", "Body", d, [(down, 5, 2, 0), (Z, 4 * k, 1.8 * k, 1.4)], bones=5, lag=.7, delay=.4 + i * .8 + late)
            for j, b in enumerate(f["bones"]): b["moves"].append((down, (21, 17, 15, 12, 10)[j], .14 * j + .1 * i, curls[i])); b["moves"].append((Z, (-9, -4, 0, 6)[i] * k * (j < 3), .14 * j, burst))
            fins.append(f)
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=2, beats=BEATS, bob=.4, roll=2, fins=fins)


m = StudModel("Starjaw", [("Purple", "4A2091", True), ("PurpleDeep", "331268", True), ("Violet", "6B2FBF", True), ("Feather", "B250F5", True), ("FeatherDeep", "8A35D6", True), ("Gold", "FFBE45", True), ("Star", "FFE585", False), ("Beak", "FBF0EA", True),
    ("BeakDeep", "D8C6D6", True), ("Cream", "FADDAE", True), ("Ink", "10061F", False), ("Cyan", "3DEBF5", False), ("Pink", "FF5DB4", False), ("Orange", "FFA04D", False), ("Magenta", "B02CE6", False), ("Plum", "5E178F", False)], OUT)
c = 1.0; s = (c, c, c); S = 13
Y = lambda px: (335 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (250 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
def on(table, v): return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])
def carve(poly, wide, c, color, power=3.5):
    """A shape cut out along its side view. wide: (y) -> half width. Its top and bottom edges are rounded off."""
    ys, zs = [p[0] for p in poly], [p[1] for p in poly]; w = max(wide(y) for y in ys) + 1
    def span(y):
        hits = [a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0]) for a, b in zip(poly, poly[1:] + poly[:1]) if (a[0] > y) != (b[0] > y)]
        return (min(hits), max(hits)) if hits else (0, 0)
    def inside(x, y, z):
        if not in_polygon((y, z), poly): return False
        a, b = span(y); h = max(.01, (b - a) / 2); return abs(x) <= wide(y) * max(0, 1 - abs((z - a) / h - 1) ** power) ** (1 / power) + .02
    return solid(inside, (-w, min(ys), min(zs)), (w, max(ys), max(zs)), c, color)
def plates(part, test, w, q, f, both=True):
    """A flat drawing made of as few boxes as possible. test: (u, v) -> (color, top, bottom), or None. f puts it in place, facing its own z."""
    n = math.ceil(w / q); every = {(i, j): t for i in range(-n, n) for j in range(-n, n) for t in [test((i + .5) * q, (j + .5) * q)] if t}; left = dict(every)
    while left:                                            # the box that covers the most comes first. It may run on underneath higher blocks
        best = (0,); fits = lambda b, t: b in every and (every[b] == t or every[b][1] > t[1] + .01)
        for (i, j), t in left.items():
            wide = 99; b = got = 0
            while wide and fits((i, j + b), t):
                a = 0
                while a < wide and fits((i + a, j + b), t): a += 1
                wide = a; b += 1; got = sum(left.get((i + x, j + y)) == t for x in range(a) for y in range(b)); best = max(best, (got, -wide * b, -i, -j, wide, b))
        _, _, i, j, a, b = best; i, j = -i, -j; t = left[i, j]
        for b2 in [(i + x, j + y) for x in range(a) for y in range(b)]:
            if left.get(b2) == t: del left[b2]
        for g in ((Matrix.Identity(4), MIRROR) if both else (Matrix.Identity(4),)): m.grid(part, {(0, 0, 0): t[0]}, (a * q, b * q, t[1] - t[2]), g @ f @ Matrix.Translation((i * q, j * q, t[2])))
def twinkle(n):
    """A four-pointed star, 7 squares wide. n: the size of one square."""
    return lambda u, v: abs(u) < n / 2 and abs(v) < 3.5 * n or abs(v) < n / 2 and abs(u) < 3.5 * n or abs(u) < 1.5 * n and abs(v) < 1.5 * n

# ---- shell: gold bands wind from the black hole over the back
MID = (Y(462), Z(243)); RAD = (9.0, 9.3, 9.8); BEND = 2.15; BANDS = [40, 90, 140, 190, 240, 290]
def side_x(r, a=1.57):
    """How far out the side of the shell is, r studs from the middle of the black hole."""
    return RAD[0] * max(0, 1 - (r / on([(0, RAD[1]), (1, RAD[2])], abs(math.sin(a)))) ** BEND) ** (1 / BEND)
def star_depth(r):
    """How far out a star floats while it slides over the shell and down the hole."""
    return on([(0, 2.4), (1.2, 4.4), (2.6, 6.4), (4.5, 6.8), (HOLE_R, 7.1), (STAR_R, side_x(STAR_R) + .1)], r)
def shell_skin(x, y, z):
    a, b = y - MID[0], z - MID[1]; r = math.hypot(a, b); q = math.degrees(math.atan2(b, a)) - 20 * (abs(x) / RAD[0]) ** 1.5
    if r > HOLE_R + .3 and any(abs((q - t + 180) % 360 - 180) * math.pi / 180 * r < .78 for t in BANDS): return "Gold"
    if r < HOLE_R + .7 and abs(x) > 5: return "Violet"
    if (int(abs(x) / c) * 7 + math.floor(y / c) * 13 + math.floor(z / c) * 5) % 17 == 0 and r > HOLE_R + 1: return "Star"            # small stars, scattered
    return "PurpleDeep" if z < -5.2 or (r < HOLE_R + 1.5 and abs(x) > 5) else "Purple"
def in_shell(x, y, z):
    a, b = y - MID[0], z - MID[1]
    return (abs(x) / RAD[0]) ** BEND + (math.hypot(a / RAD[1], b / RAD[2])) ** BEND <= 1 and not (math.hypot(a, b) < HOLE_R and abs(x) > 5)
m.part("Shell", (0, Y(372), Z(255)))
m.grid("Shell", solid(in_shell, (-9, MID[0] - 9, MID[1] - 10), (9, MID[0] + 9, MID[1] + 10), c, shell_skin), s)
def lying(a, r):                                           # flat on the shell, a degrees around the black hole
    y, z = MID[0] + r * math.cos(a), MID[1] + r * math.sin(a); x = side_x(r, a); n = Vector(((x / RAD[0]) ** (BEND - 1) / RAD[0], (r / RAD[1]) ** (BEND - 1) * math.cos(a) / RAD[1], (r / RAD[2]) ** (BEND - 1) * math.sin(a) / RAD[2])).normalized()
    up = Z_UP - n * n.z; up = up.normalized() if up.length > .1 else Vector((0, 1, 0)); f = Matrix((up.cross(n), up, n)).transposed().to_4x4(); f.translation = Vector((x, y, z)); return f
# ---- the black hole: spiral arms that step down into the dark
def swirl(y, z):
    r = math.hypot(y, z)
    if r > HOLE_R + .7 or r < 2.3: return None
    t = (5 * math.atan2(z, y) / math.tau + 1.6 * math.log(r)) % 1; low = 5.5 if r < 3.3 else 5.9 if r < 4.5 else 6.3
    heat = ["Star", "Orange", "Pink", "Magenta", "Plum"]; h = 0 if r < 3.7 else 1 if r < 4.7 else 2 if r < 5.8 else 3
    core = .36 - .02 * r; glow = core + .27
    if t < core: return heat[h], low + .5, 4.4
    if t < glow: return heat[h + 1], low + .25, 4.4
    return "Magenta" if r < 3.2 else "Plum", low, 4.4
SIDE = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # draws in (y, z), facing right
for side, g in (("Right", Matrix.Identity(4)), ("Left", MIRROR)):
    place = g @ Matrix.Translation((0, *MID)) @ SIDE; o = (0, *MID)
    m.part(side + "Hole", o); plates(side + "Hole", swirl, 7.8, .65, place, False)
    m.part(side + "Core", o); plates(side + "Core", lambda u, v: ("Ink", 5.3, 4.5) if math.hypot(u, v) < 3.4 else None, 4, .65, place, False)
    for i, a in enumerate(STARS):
        f = lying(math.radians(a), STAR_R); size = .58 if i % 2 else .48
        m.part(f"{side}Star{i + 1}", (g @ f).translation); plates(f"{side}Star{i + 1}", lambda u, v: ("Star", .85, -.6) if twinkle(size)(u, v) else None, 4 * size, size / 2, g @ f, False)

# ---- neck
neck = hull([(Y(a), Z(b), Z(t), w) for a, t, b, w in [(290, 270, 306, 2.4), (305, 266, 322, 3.4), (332, 262, 330, 3.8), (336, 205, 330, 2.6), (365, 190, 332, 3.2), (400, 172, 330, 5.0)]], c, lambda x, y, z: "PurpleDeep", power=2.4)
m.part("Head", (0, Y(330), Z(270))); m.grid("Head", neck, s)

# ---- eagle face
e = .8; es = (e, e, e)
SKULL = P((262, 206), (272, 194), (292, 180), (316, 171), (340, 172), (356, 196), (356, 244), (338, 266), (312, 264), (298, 246), (268, 228))
face = carve(SKULL, lambda y: on([(Y(356), 3.6), (Y(330), 4.0), (Y(305), 3.7), (Y(285), 2.9), (Y(262), 1.7)], y), e, lambda x, y, z: "Feather" if z > Z(205) - .25 * abs(x) else "FeatherDeep", power=2.6)
BEAK = P((282, 196), (262, 197), (242, 203), (225, 217), (215, 240), (219, 262), (227, 276), (233, 262), (238, 250), (250, 243), (272, 241), (304, 248), (308, 226), (290, 216))
beak = carve(BEAK, lambda y: on([(Y(308), 3.5), (Y(290), 2.9), (Y(270), 2.4), (Y(245), 1.8), (Y(230), 1.1), (Y(215), .7)], y), e, lambda x, y, z: "BeakDeep" if z < Z(236) and y > Y(300) and y < Y(238) or z < Z(262) else "Beak", power=2.4)
m.part("Face", (0, Y(345), Z(235))); m.part("Jaw", (0, Y(303), Z(250)))
beak = {b: v for b, v in beak.items() if abs(b[0] + .5) * e < on([(Z(285), .5), (Z(262), 1.0), (Z(240), 2.0), (Z(225), 4)], (b[2] + .5) * e) or (b[1] + .5) * e < Y(262)}      # the hook narrows to a point
for b in beak: face.pop(b, None)
whole = {**face, **beak}
EYEBALL = ["D D D D . . . . . . . .", "D C C D D D D . . . . .", "D C W C C C D D D . . .", "D C C C C C C C C D D .", ". D C C C C C C C C D D", ". D D D C C C C D D D .", ". . . D D D D D D . . ."]
eyes(m, "Face", whole, e, at=(3.0, Y(294), Z(211)), out=(.8, .6, .06), size=2.2, pattern=EYEBALL, colors={"D": "Ink", "C": "Cyan", "W": "Beak"}, skin="Ink")
m.grid("Face", whole, es)
m.grid("Face", carve(P((262, 240), (304, 246), (330, 262), (326, 280), (300, 276)), lambda y: 2.0, e, "Ink", power=3), es)      # the dark inside the mouth
for q in (Matrix.Identity(4), MIRROR):                    # angry brows
    m.grid("Face", {(i, j, k): "Feather" if j else "FeatherDeep" for i in range(6) for j in (0, 1) for k in (-1, 0)}, (.74, .5, .7), q @ frame((2.0, 4.8, 3.2), (.6, -.8, .33), (0, 0, 1)))
jaw = carve(P((309, 246), (309, 264), (292, 279), (272, 284), (256, 278), (266, 271), (282, 262), (292, 250)), lambda y: on([(Y(309), 2.6), (Y(280), 2.0), (Y(248), .7)], y), e, lambda x, y, z: "BeakDeep" if z < Z(274) else "Beak", power=2.6)
m.grid("Jaw", jaw, es); m.grid("Jaw", solid(lambda x, y, z: True, (-.7, Y(296), Z(269)), (.7, Y(264), Z(262)), e, "Pink"), es)
f = frame((0, Y(308), Z(172)), (1, 0, 0), (0, -.86, .5)); plates("Face", lambda u, v: ("Star", .7, -.8) if twinkle(.56)(u, v) else None, 2.24, .28, f, False)

# ---- feathers: pointed plates in two shades
def feather(long, wide):
    q = .8; tone = lambda a, b: "Feather" if b > -.1 and a > 1.2 or a > long * .82 else "FeatherDeep"
    return flat([(0, -.34 * wide), (.42 * long, -.5 * wide), (long, 0), (.42 * long, .5 * wide), (0, .34 * wide)], q, tone, thick=2), (q, q, .5)
for i, (x, px, py, d, n, long, wide) in enumerate(FEATHERS):
    at = (x, Y(px), Z(py)); cells, size = feather(long, wide); d = Vector(d).normalized(); both_sides(m, f"Feather{i + 1}", at, cells, size, frame(at, d, Vector(n).cross(d)))
m.part("Crest", (0, Y(312), Z(176))); cells, size = feather(7.8, 5.6); m.grid("Crest", {b: "Feather" if abs(b[1] + .5) < 2.4 else "FeatherDeep" for b in cells}, size, frame((0, Y(312), Z(174)), (0, -.8, .6), (1, 0, 0)))

# ---- arms: each one is drawn in its own upright plane, so its curl is clean
def arm(size, start, bend):
    q = .8; pts = []; p = Vector((0, 0)); h = start; run = [(4.0, bend + 24), (3.4, 36), (3.6, -58), (3.6, -84), (3.5, -92), (3.4, -104), (1.2, -50)]; total = sum(l for l, _ in run); done = 0
    for l, turn in run:
        for k in range(12): h += turn / 12; p = p + Vector((math.cos(math.radians(h)), math.sin(math.radians(h)))) * l * size / 12; done += l / 12; pts.append((p.copy(), math.radians(h), done / total))
    cells = {}; n = 30
    for i in range(-3, n):
        for j in range(-n, n):
            at = Vector(((i + .5) * q, (j + .5) * q)); near, h, t = min(pts, key=lambda k: (k[0] - at).length); w = (3.2 - 2.35 * t ** .8) * (.5 + .5 * size) / 2; off = at - near
            if off.length > w: continue
            under = off.x * math.sin(h) - off.y * math.cos(h); deep = max(1, round(w * (1 - (off.length / w) ** 3) ** .4 / q))
            for k in range(-deep, deep): cells[i, j, k] = "Cream" if under > w * .12 else "Star" if (i, k) in ((3, 0), (6, -2), (9, 0)) and off.length > w - q else "Violet"
    return cells, (q, q, q)
for i, (turn, size, start, bend) in enumerate(ARMS):
    a = math.radians(turn); d = (math.sin(a), math.cos(a), 0); at = (2.4 * math.sin(a) + .5, Y(330) + 2.2 * math.cos(a), Z((296, 306, 308, 306)[i])); cells, q = arm(size, start, bend)
    both_sides(m, f"Arm{i + 1}", at, cells, q, frame(at, d, (math.cos(a) * LEAN, -math.sin(a) * LEAN, 1)))
