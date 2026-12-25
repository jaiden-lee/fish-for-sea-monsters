"""Starjaw, a cosmic nautilus with an eagle's face and a black hole turning in its shell. Sheet 09-Secret-and-Forgotten/79-81-Secret.png, row 1."""
BEATS = 4
FEATHERS = [(1.6, 312, 178, (.36, -.72, .60), (.62, .35, .7), 7.0, 3.9), (3.1, 320, 204, (.78, -.72, .12), (.9, .45, .15), 7.0, 3.8),      # half width, side pixels, direction, the way its face looks, length, width
            (2.8, 318, 234, (.68, -.62, -.40), (.9, .4, -.3), 6.4, 3.5)]
ARMS = [(24, 1.16, -42, 24), (56, 1.08, -54, 26), (104, 1.0, -62, 32), (134, .92, -62, 36)]      # degrees from straight ahead, size, heading at the root, how much it bends back up
LEAN = .62                                                                                # how far the arms' curls tip over, so they show from above too
STARS = [80, 178, 272]                                                                    # degrees around the black hole, from the front over the top
HOLE_R, STAR_R = 6.5, 7.95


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
            fins.append(hinge(f"{side}Star{i + 1}", "Shell", X * k, [(X, 7, i * 1.3)], [(Y, 1, 0, lambda x, at=at, home=home: at(x)[0] * math.cos(at(x)[1]) - home.x),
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
    ("BeakDeep", "D8C6D6", True), ("Cream", "FADDAE", True), ("Ink", "10061F", False), ("Cyan", "3DEBF5", False), ("Pink", "FF5DB4", False), ("Orange", "FFA04D", False), ("Magenta", "7A1FB4", False)], OUT)
S = 13; I4 = Matrix.Identity(4)
Y = lambda px: (335 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (250 - py) / S
def on(table, v): return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])


def bar(a, b, wide, n, color, deep=None, side=None):
    """A row of n blocks from a to b, with its frame. color: one name, or one per block. side: the way its width goes. deep: its thickness."""
    a, b = Vector(a), Vector(b); d = b - a; deep = deep or wide; side = Vector(side) if side else d.cross(Vector((0, 0, 1)) if abs(d.normalized().z) < .8 else Vector((0, 1, 0)))
    return {(i, 0, 0): color if isinstance(color, str) else color[i] for i in range(n)}, (d.length / n, wide, deep), frame(a, d, side) @ Matrix.Translation((0, -wide / 2, -deep / 2))


# ---- shell: a big drum with gold bands around it
MID = (Y(462), Z(243)); w, c = 4.8, 3.75; FACE = 1.5 * w
def star_depth(r):
    """How far out a star floats while it slides over the shell and down the hole."""
    return on([(0, 5.4), (1.0, 6.6), (2.4, FACE + 1.5), (HOLE_R, FACE + 1.2), (STAR_R, FACE + .1)], r)
RIM = [(-1, 2), (0, 2), (1, 2), (2, 1), (2, 0), (2, -1), (1, -2), (0, -2), (-1, -2), (-2, -1), (-2, 0), (-2, 1)]
shell = {(i, j, k): "Gold" if (j, k) in RIM and RIM.index((j, k)) % 3 == 0 else "PurpleDeep" if k < 0 else "Purple" for i in (-1, 0, 1) for j in range(-2, 3) for k in range(-2, 3) if abs(j) + abs(k) < 4}
m.part("Shell", (0, Y(372), Z(255))); m.grid("Shell", shell, (w, c, c), Matrix.Translation((-w / 2, MID[0] - c / 2, MID[1] - c / 2)))

# ---- the black hole: bright bars that spiral into the dark, and a wide dark disc that rises over them when it feeds
SIDE = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # draws in (y, z), facing right
for side, g in (("Right", I4), ("Left", MIRROR)):
    place = g @ Matrix.Translation((0, *MID)) @ SIDE; o = (0, *MID)
    def disc(part, wide, low, top, color, turn=0): m.grid(part, {(0, 0, 0): color}, (wide, wide, top - low), place @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation((-wide / 2, -wide / 2, low)))
    m.part(side + "Hole", o); disc(side + "Hole", 10.4, FACE - .3, FACE + .4, "Magenta", 32)
    for n in range(4):
        a, b = math.radians(90 * n), math.radians(90 * n + 62); cells, scale, f = bar((2.1 * math.cos(a), 2.1 * math.sin(a), FACE + .45), (6.9 * math.cos(b), 6.9 * math.sin(b), FACE + .45), 1.7, 1 if n % 2 else 2, "Orange" if n % 2 else ("Star", "Pink"), .7 + .04 * n)
        m.grid(side + "Hole", cells, scale, place @ f)
    m.part(side + "Core", o); disc(side + "Core", 4.8, FACE, FACE + 1., "Ink", 20); disc(side + "Core", 7.4, FACE - .4, FACE + .25, "Ink", 65)
    for i, a in enumerate(STARS):
        at = g @ Vector((FACE + .1, MID[0] + STAR_R * math.cos(math.radians(a)), MID[1] + STAR_R * math.sin(math.radians(a)))); m.part(f"{side}Star{i + 1}", at)
        m.grid(f"{side}Star{i + 1}", {(0, 0, 0): "Star"}, (.9, 2.1, 2.1), Matrix.Translation(at) @ Matrix.Rotation(math.radians(45), 4, "X") @ Matrix.Translation((-.45, -1.05, -1.05)))

# ---- neck, then the eagle: a feathered skull and a hooked beak in one grid
m.part("Head", (0, Y(330), Z(270))); m.grid("Head", {(0, 0, 0): "PurpleDeep"}, (6., 5.4, 6.2), Matrix.Translation((-3, -3.6, -5.2)))
e = 2.3; q = {n: n for n in ("Beak", "BeakDeep", "Feather", "FeatherDeep", "Ink")}
face = slices([("0011", ["Beak", "Beak", "Beak", "BeakDeep"]), ("0110", ["Beak", "Beak", "BeakDeep", "Beak"]), ("3330", ["Feather", "FeatherDeep", "FeatherDeep", "Ink"]), ("3330", ["Feather", "FeatherDeep", "FeatherDeep", "Ink"])], q)
for i in (-1, 1): face[i, -3, 2] = "Ink"
m.part("Face", (0, Y(345), Z(235))); m.grid("Face", face, (e, e, e), at_middle(e, 9.2, -3.1))
for g in (I4, MIRROR):
    m.grid("Face", {(0, 0, 0): "Cyan"}, (1.7, 1.9, .95), g @ frame((1.75, 2.95, 2.15), (1, 0, .3), (0, 1, 0)))
    m.grid("Face", {(0, 0, 0): "Feather"}, (3.6, 2.2, .85), g @ frame((.7, 3.1, 2.95), (1, -.12, .42), (.12, 1, 0)))                                      # angry brows
m.grid("Face", {(0, 0, 0): "Star"}, (1.5, .5, 1.5), Matrix.Translation((0, 4.45, 5.1)) @ Matrix.Rotation(math.radians(45), 4, "Y") @ Matrix.Translation((-.75, 0, -.75)))
m.part("Jaw", (0, Y(303), Z(250))); m.grid("Jaw", *bar((0, 2.4, -1.3), (0, 6.7, -1.9), 1.9, 2, ("BeakDeep", "Beak"), 1.1))

# ---- feathers: a wide block and a narrow tip
def feather(at, d, n, long, wide):
    at, d = Vector(at), Vector(d).normalized(); mid = at + d * long * .62; side = Vector(n).cross(d)
    return [bar(at, mid, wide, 1, "FeatherDeep", .9, side), bar(mid - d * .15, at + d * long, wide * .55, 1, "Feather", .7, side)]
for i, (x, px, py, d, n, long, wide) in enumerate(FEATHERS):
    at = (x, Y(px), Z(py))
    for part, g in ((f"RightFeather{i + 1}", I4), (f"LeftFeather{i + 1}", MIRROR)):
        m.part(part, g @ Vector(at))
        for cells, scale, f in feather(at, d, n, long, wide * .85): m.grid(part, cells, scale, g @ f)
m.part("Crest", (0, Y(312), Z(176)))
for part in feather((0, Y(312), Z(176)), (0, -.8, .6), (0, .6, .8), 7.8, 4.2): m.grid("Crest", *part)

# ---- arms: each one curls in its own upright plane, and ends in a cream tip
for i, (turn, size, start, bend) in enumerate(ARMS):
    a = math.radians(turn); d = (math.sin(a), math.cos(a), 0); at = (2.4 * math.sin(a) + .5, Y(330) + 2.2 * math.cos(a), Z((296, 306, 308, 306)[i])); f = frame(at, d, (math.cos(a) * LEAN, -math.sin(a) * LEAN, 1))
    p = Vector((0, 0, 0)); h = start + bend * .5
    for part, g in ((f"RightArm{i + 1}", I4), (f"LeftArm{i + 1}", MIRROR)): m.part(part, g @ Vector(at))
    joints = ((7.6, 3.1, 0, "Violet"), (5.6, 2.6, bend + 14, "Purple"), (4.6, 2.1, -78, "Violet"), (3.6, 1.6, -98, "Cream")) if i < 2 else ((8.6, 3., 6, "Violet"), (6.2, 2.4, bend + 4, "Purple"), (4.4, 1.8, -100, "Cream"))      # length, width, turn, color
    for long, wide, bent, color in joints:
        h += bent; way = Vector((math.cos(math.radians(h)), math.sin(math.radians(h)), 0)); b = p + way * long * size; cells, scale, f2 = bar(p - way * wide * .35 * size, b + way * wide * .3 * size, wide * size, 1, color, side=(-way.y, way.x, 0)); p = b
        for part, g in ((f"RightArm{i + 1}", I4), (f"LeftArm{i + 1}", MIRROR)): m.grid(part, cells, scale, g @ f @ f2)
