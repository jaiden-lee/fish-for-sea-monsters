"""Starjaw, a cosmic nautilus with an eagle's face and a black hole turning in its shell. Sheet 09-Secret-and-Forgotten/79-81-Secret.png, row 1."""
BEATS = 4
FEATHERS = [(1.5, 312, 176, (.34, -.74, .58), (.62, .35, .7), 8.6, 3.7), (2.8, 317, 196, (.70, -.70, .22), (.85, .45, .3), 7.8, 3.6),      # half width, side pixels, direction, the way its face looks, length, width
            (3.1, 321, 221, (.78, -.60, -.14), (.9, .45, 0), 7.0, 3.4), (2.6, 318, 247, (.66, -.46, -.58), (.9, .4, -.3), 6.0, 3.0)]
ARMS = [(29, 1.08, (-22, -4, -26, -84, -158, -238)), (63, 1.0, (-48, -34, -14, -66, -146, -232)), (100, .98, (-26, -12, -30, -90, -166, -246)), (136, .9, (-46, -30, -16, -70, -150, -236))]      # degrees from straight ahead, size, and where each piece points: 0 is out, -90 is down
LEAN = .62                                                                                # how far the arms' curls tip over, so they show from above too
STARS = [80, 178, 272]                                                                    # degrees around the black hole, from the front over the top
HOLE_R, STAR_R = 7.4, 8.75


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


# ---- shell: a big round shell with gold bands across it
MID = (Y(462), Z(243)); w, c = 2.7, 2.4; FACE = 2.5 * w
def star_depth(r):
    """How far out a star floats while it slides over the shell and down the hole."""
    return on([(0, 4.9), (1.0, 6.1), (2.4, FACE + 1.5), (HOLE_R, FACE + 1.2), (STAR_R, 1.5 * w + .1)], r)
def shell_color(j, k):
    r, a = math.hypot(j + .5, k + .5), math.degrees(math.atan2(k + .5, j + .5)) % 360
    if r > 2.6 and any(abs((a + 7 * (r - 3.5) - b + 180) % 360 - 180) < 8 for b in (52, 101, 146, 191, 236, 290)): return "Gold"
    return "PurpleDeep" if r < 3.2 or (j + k) % 5 == 0 else "Purple"
shell = {(i, j, k): shell_color(j, k) for i in range(-2, 3) for j in range(-4, 4) for k in range(-4, 4) if math.hypot(j + .5, k + .5) < (4.2 if abs(i) < 2 else 3.3)}
m.part("Shell", (0, Y(372), Z(255))); m.grid("Shell", shell, (w, c, c), Matrix.Translation((-w / 2, *MID)))
m.grid("Shell", {(0, 0, 0): "Star"}, (3., 3., .8), Matrix.Translation((0, MID[0] - 3.1, MID[1] + 4 * c)) @ Matrix.Rotation(math.radians(45), 4, "Z") @ Matrix.Translation((-1.5, -1.5, -.4)))

# ---- the black hole: curved arms of light that spiral into the dark, and a wide dark disc that rises over them when it feeds
SIDE = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # draws in (y, z), facing right
for side, g in (("Right", I4), ("Left", MIRROR)):
    place = g @ Matrix.Translation((0, *MID)) @ SIDE; o = (0, *MID)
    def disc(part, wide, low, top, color, turn=0): m.grid(part, {(0, 0, 0): color}, (wide, wide, top - low), place @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation((-wide / 2, -wide / 2, low)))
    m.part(side + "Hole", o); disc(side + "Hole", 11.4, FACE - .3, FACE + .3, "Magenta", 10); disc(side + "Hole", 11.4, FACE - .3, FACE + .36, "Magenta", 55)
    for n in range(6):
        def at(r, a): a = math.radians(a + 60 * n); return Vector((r * math.cos(a), r * math.sin(a), FACE + .5 + .05 * (n % 3)))
        inner, outer = (("Star", "Orange"), ("Orange", "Pink"))[n % 2]; p, q, e = at(2.7, -12), at(4.7, 38), at(7.5, 66)
        for u, v, wide, color, tall in ((p, q, 2., inner, .8), (q - (e - q) * .14, e, 1.6, outer, .7)):
            cells, scale, f = bar(u, v, wide, 1, color, tall); m.grid(side + "Hole", cells, scale, place @ f)
    m.part(side + "Core", o); disc(side + "Core", 5., FACE, FACE + 1.05, "Ink", 20); disc(side + "Core", 5., FACE, FACE + 1.1, "Ink", 65)
    for i, a in enumerate(STARS):
        at = g @ Vector((star_depth(STAR_R), MID[0] + STAR_R * math.cos(math.radians(a)), MID[1] + STAR_R * math.sin(math.radians(a)))); m.part(f"{side}Star{i + 1}", at)
        m.grid(f"{side}Star{i + 1}", {(0, 0, 0): "Star"}, (.9, 2.1, 2.1), Matrix.Translation(at) @ Matrix.Rotation(math.radians(45), 4, "X") @ Matrix.Translation((-.45, -1.05, -1.05)))

# ---- neck, then the eagle: a feathered skull and a hooked beak in one grid
m.part("Head", (0, Y(330), Z(270))); m.grid("Head", {(0, 0, 0): "PurpleDeep"}, (6., 5.4, 6.2), Matrix.Translation((-3, -3.6, -5.2)))
q = {n: n for n in ("Beak", "BeakDeep", "Feather", "FeatherDeep", "Ink")}; e = 2.1; b = 1.35
skull = slices([("0333", ["Feather", "Feather", "FeatherDeep", "Ink"]), ("3333", ["Feather", "Feather", "FeatherDeep", "FeatherDeep"]), ("3330", ["FeatherDeep"] * 4)], q)
for i in (-1, 1): skull[i, -1, 0] = "FeatherDeep"
m.part("Face", (0, Y(345), Z(235))); m.grid("Face", skull, (e, e, e), at_middle(e, 3.7, -2.3))
beak = slices([("001110", ["Beak"] * 5 + ["BeakDeep"]), ("013311", ["Beak"] * 4 + ["BeakDeep"] * 2), ("133300", ["Beak"] * 3 + ["BeakDeep"] * 3), ("333300", ["Beak"] * 3 + ["BeakDeep"] * 3), ("333300", ["Beak"] * 3 + ["BeakDeep"] * 3)], q)
m.grid("Face", beak, (1.2, b, b), at_middle(1.2, 9.2, -2.7))
for g in (I4, MIRROR):
    f = g @ frame((2.5, 3.6, 2.55), (.86, -.5, .42), (-.35, .1, 1))                                      # x runs outward along the slant, -z looks out
    m.grid("Face", {(0, 0, 0): "Ink"}, (3.9, 2.3, .9), f @ Matrix.Translation((-1.9, -1.4, -.3)))
    m.grid("Face", {(0, 0, 0): "Cyan"}, (2.9, 1.35, .9), f @ Matrix.Translation((-1.3, -.85, -.5)))
    m.grid("Face", {(0, 0, 0): "Feather"}, (5.2, 1.3, 2.4), f @ Matrix.Translation((-2.3, .55, -1.2)))      # angry brows
m.grid("Face", {(0, 0, 0): "Star"}, (2.1, 2.1, .7), frame((0, 2.1, 6.9), (1, .6, -.8), (-1, .6, -.8)) @ Matrix.Translation((-1.05, -1.05, -.35)))
m.part("Jaw", (0, Y(303), Z(250))); m.grid("Jaw", *bar((0, 2.2, -1.5), (0, 6.2, -2.3), 1.9, 2, ("BeakDeep", "Beak"), 1.1))

# ---- feathers: a wide block and a narrow tip
def feather(at, d, n, long, wide):
    at, d = Vector(at), Vector(d).normalized(); mid = at + d * long * .62; side = Vector(n).cross(d)
    return [bar(at, mid, wide, 1, "FeatherDeep", .9, side), bar(mid - d * .15, at + d * long * 1.06, wide * .5, 1, "Feather", .7, side)]
for i, (x, px, py, d, n, long, wide) in enumerate(FEATHERS):
    at = (x, Y(px), Z(py))
    for part, g in ((f"RightFeather{i + 1}", I4), (f"LeftFeather{i + 1}", MIRROR)):
        m.part(part, g @ Vector(at))
        for cells, scale, f in feather(at, d, n, long, wide * .85): m.grid(part, cells, scale, g @ f)
m.part("Crest", (0, Y(312), Z(176)))
for part in feather((0, Y(312), Z(176)), (0, -.8, .6), (0, .6, .8), 7.8, 4.2): m.grid("Crest", *part)

# ---- arms: each one curls in its own plane, purple outside and cream inside, and gets thinner all the way
LONG, WIDE = (5.2, 4.7, 4.1, 3.6, 2.9, 2.2), (3.3, 3.0, 2.7, 2.35, 1.95, 1.5)
for i, (turn, size, way_of) in enumerate(ARMS):
    a = math.radians(turn); d = (math.sin(a), math.cos(a), 0); at = (2.2 * math.sin(a) + .4, Y(330) + 2.2 * math.cos(a), Z((290, 300, 296, 304)[i])); f = frame(at, d, (math.cos(a) * LEAN, -math.sin(a) * LEAN, 1)); p = Vector((0, 0, 0))
    for part, g in ((f"RightArm{i + 1}", I4), (f"LeftArm{i + 1}", MIRROR)): m.part(part, g @ Vector(at))
    for n, (long, wide, h) in enumerate(zip(LONG, WIDE, way_of)):
        long, wide = long * size, wide * size; way = Vector((math.cos(math.radians(h)), math.sin(math.radians(h)), 0)); b = p + way * long; u, v = p - way * wide * .3, b + way * wide * .25; p = b
        top = ("Violet", "Purple")[n % 2]; cells = {(0, 0, 0): "Cream", (0, 1, 0): top} if 0 < n < 5 else {(0, 0, 0): top}
        f2 = frame(u, v - u, (-way.y, way.x, 0)) @ Matrix.Translation((0, -wide / 2, -wide / 2)); scale = ((v - u).length, wide / (2 if 0 < n < 5 else 1), wide)
        for part, g in ((f"RightArm{i + 1}", I4), (f"LeftArm{i + 1}", MIRROR)): m.grid(part, cells, scale, g @ f @ f2)
