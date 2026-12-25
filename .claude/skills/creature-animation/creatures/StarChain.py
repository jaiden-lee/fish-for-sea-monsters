"""Star Chain, seven glowing jellyfish bells in a row, with a big angry one in front. Sheet 07-The-Void-3000m/58-60.png, row 3."""
BELLS = 6; FRONT, PITCH = -5.4, 4.4       # small bells, where the chain starts behind the big bell, and studs from one bell to the next


def KIND(r):
    """Every bell is stiff and turns at the glowing link in front of it, each one a bit later than the one before, so the chain makes a long S.
    The purple frill under the big bell pulses, and all the tendrils trail."""
    X, Y, Z, beat = r["X"], r["Y"], r["Z"], .85
    fins = [r["hinge"]("Head", "Body", Y, [(Z, 6, 0), (X, 3, .9)])]; fins[0]["bones"][0]["name"] = "Crown"
    fins += r["ring"]("Frill", "Crown", -Z, Y, 12, 6, [(13, .3, r["pulse"])])
    for i in range(BELLS):
        fins.append(r["hinge"](f"Bell{i + 1}", f"Bell{i}" if i else "Crown", -Y, [(Z, (13, 17, 19, 20, 21, 22)[i], beat * (i + 1)), (X, (6, 7, 8, 8, 9, 9)[i], beat * (i + 1) + 1.3)]))
        for side, k in (("Right", 1), ("Left", -1)):
            fins.append(r["limb"](f"{side}Tendrils{i + 1}", f"Bell{i + 1}", -Z, [(X, 5, 7, .4), (Y, 5 * k, 5 * k, 1.5)], bones=2, lag=.9, delay=beat * (i + 1) + .8 + .4 * (k < 0)))
    for i in range(3):
        for side, k in (("Right", 1), ("Left", -1)):
            fins.append(r["limb"](f"{side}Arm{i + 1}", "Crown", -Z, [(X, 5, 6, .4), (Y, 4 * k, 4 * k, 1.6)], bones=3, lag=.9, delay=.9 * i + .4 * (k < 0)))
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=3.4, bob=.35, roll=1.5, fins=fins)


m = StudModel("StarChain", [("Cyan", "5FE3FF", True), ("CyanDeep", "3FC4F5", True), ("Sky", "3E9BF7", True), ("Blue", "2F6CEB", True), ("Royal", "2850CC", True), ("Indigo", "4B47C4", True), ("Purple", "8C62E6", True), ("PurpleDeep", "6E48C6", True),
    ("Navy", "232A73", True), ("Ink", "161A4A", False), ("Gold", "FFC414", True), ("GoldPlain", "FFC414", False), ("Shine", "FFF4B8", False), ("Star", "FFE36A", False), ("White", "FFFFFF", False)], OUT)
c = .5; s = (c, c, c)


def box(part, lo, hi, color): m.grid(part, {(0, 0, 0): color}, tuple(hi[k] - lo[k] for k in range(3)), Matrix.Translation(lo))      # one block of any size
def between(path, z):                     # x and y of a path at height z
    return next((p[0] + (q[0] - p[0]) * (p[2] - z) / (p[2] - q[2]), p[1] + (q[1] - p[1]) * (p[2] - z) / (p[2] - q[2])) for p, q in zip(path, path[1:]) if p[2] >= z >= q[2] - 1e-6)
def strand(part, path, wide, colors, layers):
    """A hanging tendril: one flat step per layer, each reaching to the next, so it is light and never breaks. path: points from top to tip."""
    top, low = path[0][2], path[-1][2]; h = (top - low) / layers
    for i in range(layers):
        z = top - h * i; (x0, y0), (x1, y1) = between(path, z), between(path, max(low, z - h)); w = wide * (1 - .35 * i / layers) / 2; mx, my = (x1 - x0) * .25, (y1 - y0) * .25
        box(part, (min(x0 + mx, x1 - mx) - w, min(y0 + my, y1 - my) - w, z - h - .06), (max(x0 + mx, x1 - mx) + w, max(y0 + my, y1 - my) + w, z), colors[i * len(colors) // layers])
def gem(part, at, high, turn):            # a flat glowing diamond that hangs from `at`, turned so both the side and the front show it
    f = frame(at, (turn, 1, 0), (0, 0, 1)); u = high / (5 if high > 1.3 else 3); wide = high * .14; k = .16 + high * .05
    for n, w in enumerate((1, 3, 5, 3, 1) if high > 1.3 else (1.4, 4, 1.4)):
        m.grid(part, {(0, 0, 0): "GoldPlain"}, (w * wide, u * 1.01, k), f @ Matrix.Translation((-w * wide / 2, -(n + .8) * u, -k / 2)))
    if high > 1.3:
        for w, a, b in ((1.2, .75, 4.25), (3, 1.7, 3.3)): m.grid(part, {(0, 0, 0): "White"}, (w * wide, (b - a) * u, k + .12), f @ Matrix.Translation((-w * wide / 2, .2 * u - b * u, -k / 2 - .06)))
    else: m.grid(part, {(0, 0, 0): "White"}, (1.8 * wide, u * 1.3, k + .12), f @ Matrix.Translation((-.9 * wide, -1.35 * u, -k / 2 - .06)))


# ---- the big bell: a hood that leans forward to a point between the eyes
LONG, WIDE, TALL = 4.9, 4.7, 5.7
def reach(x, y):                          # 0 in the middle, 1 at the rim, with eight soft scallops and a beak in front
    a = math.atan2(x, y); edge = 1 + .05 * math.cos(8 * a) + .2 * max(0, math.cos(a)) ** 14; return math.hypot(x / WIDE, y / LONG) / edge
def rim(x, y):                            # how low the edge hangs: a beak in front, a raised brow over each eye, then a wavy skirt
    return min(-1.7 + .85 * abs(x), .5) if y > 1.5 and abs(x) < 2.6 else .1 if y > 1.5 else -.1 - .35 * math.cos(8 * math.atan2(x, y))
STARS = [((1, 0, .4), (4.2, -.4, 2.4), 2.0, "Blue"), ((0, 1, .6), (0, 4.1, 2.6), 1.9, "Blue"), ((0, 0, 1), (0, -.3, 5.6), 1.6, "Cyan")]     # the way it faces, its middle, its size, the bell's color there
def badge(part, cells, c, out, at, r, foot, shift=(0, 0, 0)):
    """A crisp four-pointed star set into a round bell, facing out. It goes on both sides if it faces sideways. shift: where the cells' own origin sits."""
    small = r < 1.5; n = Vector(out).normalized(); up = Vector((0, 0, 1)) if n.z < .9 else Vector((0, 1, 0)); up = (up - n * up.dot(n)).normalized(); f = Matrix((up.cross(n), up, n)).transposed().to_4x4(); at = Vector(at)
    hits = [d.dot(n) for q in cells for w in range(8) for d in [Vector((q[0] + (w & 1), q[1] + (w >> 1 & 1), q[2] + (w >> 2))) * c - at] if (d - n * d.dot(n)).length < r * (.4 if r > 1.5 else .85)]; f.translation = at + n * (max(hits) - .05) + Vector(shift)
    k = .06 if small else 0         # small stars are mostly gold, with a white heart
    for a, b, h, color in ((1, .1 + k, .1, "GoldPlain"), (.7, .22 + k, .12, "GoldPlain"), (.4, .4, .14, "GoldPlain"), *(((.24, .24, .19, "White"),) if small else ((.78, .07, .17, "White"), (.42, .15, .19, "White"), (.25, .25, .21, "White")))):
        for u, v in ((a, b), (b, a)) if a != b else ((a, b),):
            layers = [(color, -.05, h)] + [(foot, -1.1, 0)] * (a == (.4 if small else .7))      # a dark foot fills the steps behind it
            for name, low, high in layers:
                for q in (f, MIRROR @ f)[:1 + (abs(n.x) > .1)]: m.grid(part, {(0, 0, 0): name}, (2 * u * r, 2 * v * r, high - low), q @ Matrix.Translation((-u * r, -v * r, low)))
def hood(x, y, z):                        # clean zones: light crown, blue body, light rim that flares out
    r = reach(x, y); low = rim(x, y); edge = z < low + 2 * c
    if z < low or r > (1.07 if edge else 1) or z > TALL * max(0, 1 - r * r) ** .5 + (.6 if edge else 0): return None
    return "Cyan" if edge or z > 4.1 else "Blue"
big = solid(hood, (-5.5, -5.5, -2.5), (5.5, 6.5, 6.5), c, hood)
m.part("Head", (0, -4.0, .8))
face = ball((0, 1.3, -.7), (2.75, 2.75, 1.75), c, "Navy", power=2.6); core = ball((0, -.6, .2), (3.2, 3.4, 1.6), c, "Royal")
big = {**core, **face, **big}             # one solid body, so hidden sides cost nothing
ANGRY = ["K K . . . . . . .", "K Y K K K . . . .", "K Y Y Y Y K K . .", "K Y S W S Y Y K K", ". K Y S W W S Y K", ". . K Y Y Y Y K K", ". . . K K K K K ."]
eyes(m, "Head", big, c, at=(1.65, 3.4, -.6), out=(.62, .78, 0), size=1.6, pattern=ANGRY, colors={"K": "Ink", "Y": "GoldPlain", "S": "Star", "W": "White"}, skin="Ink")
m.grid("Head", big, s)
for q in STARS: badge("Head", big, c, *q)
# fins that sweep back: one on top of the big bell, and the tail of the last one
def horn(part, at, along, up, long, high, both=False):
    g = .6; poly = [(-.12 * long, -.5 * high), (-.1 * long, .45 * high), (.3 * long, .75 * high), (.65 * long, .7 * high), (long, .3 * high), (.6 * long, -.05 * high), (.3 * long, -.4 * high)]
    cells = {(i, j, 0): "Cyan" if (j + .5) * g > .1 * high or (i + .5) * g > .6 * long else "Sky" for i, j, _ in flat(poly, g, "Sky")}; f = frame(at, along, up) @ Matrix.Translation((0, 0, -.25))
    for q in (f, MIRROR @ f)[:1 + both]: m.grid(part, cells, (g, g, .5), q)
horn("Head", (0, -2.4, 4.5), (0, -1, .1), (0, 0, 1), 4.4, 1.7)

# the purple frill under the rim
def frill(x, y, z):
    a = math.atan2(x, y); r = math.hypot(x / WIDE, y / LONG); w = math.cos(8 * a + math.pi)
    if y > 1.9 or not .74 - .1 * z < r < .95 - .1 * z - (.12 if z > -.3 else 0) or not -1.7 - .45 * w < z < .45: return None
    return "Purple" if w > -.2 or z < -1.2 else "PurpleDeep"
m.part("Frill", (0, 0, .4)); m.grid("Frill", {b: v for b, v in solid(frill, (-5.5, -5.6, -2.5), (5.5, 2.2, .6), c, frill).items() if b not in big}, s)

# ---- long arms with a golden diamond at the tip. Each part holds one or two: (points from top to tip, diamond height)
ARMS = {1: [([(1.0, 2.4, -1.2), (1.9, 3.7, -2.7), (2.6, 5.0, -3.8), (3.5, 6.0, -5.2)], 2.0), ([(1.9, 1.3, -1.2), (3.6, 2.1, -2.8), (4.6, 3.0, -4.1), (6.1, 3.5, -5.5)], 2.1)],
        2: [([(.7, .6, -1.2), (.9, 1.2, -3.2), (.7, 2.2, -5.0), (1.2, 2.6, -7.0)], 2.2), ([(2.4, -.5, -.9), (4.3, -.4, -2.2), (5.3, .2, -3.2), (6.6, 0, -4.4)], 1.9)],
        3: [([(1.0, -1.9, -1.0), (1.7, -1.7, -3.0), (1.6, -.9, -4.6), (2.5, -1.2, -6.3)], 2.0), ([(1.9, -2.6, -.9), (3.2, -3.3, -2.4), (3.6, -4.1, -3.4), (4.8, -4.4, -4.7)], 1.7)]}
for n, ropes in ARMS.items():
    for side, k in (("Right", 1), ("Left", -1)):
        part = f"{side}Arm{n}"; m.part(part, (k * (ropes[0][0][0][0] + ropes[1][0][0][0]) / 2, (ropes[0][0][0][1] + ropes[1][0][0][1]) / 2, -1.0))
        for path, high in ropes:
            path = [(p[0] * k, p[1], p[2]) for p in path]; strand(part, path, 1.0, ["Royal", "Blue", "Blue", "Sky", "Sky", "CyanDeep", "Cyan"], 7)
            if high: gem(part, path[-1], high, -k)

# ---- the chain: small round domes, wider than long, with a clear gap that only the golden link crosses
b = .5; SIDE, HALF, HIGH = 2.4, 1.75, 2.8
def small(x, y, z):
    k = round(z / b - .5); r = math.hypot(x / SIDE, y / HALF)
    if k < 0: return None
    if k == 0: return "Royal" if r < 1.06 else None
    return None if r * r + (z / HIGH) ** 2 > 1.04 else "Cyan" if z > 1.5 else "Blue"
dome = solid(small, (-3, -2.5, 0), (3, 2.5, 3), b, small)
for n in range(BELLS):
    y0 = FRONT - PITCH * n; mid = y0 - 2.2; part = f"Bell{n + 1}"; m.part(part, (0, y0, .7)); m.grid(part, dome, (b, b, b), Matrix.Translation((0, mid, 0)))
    badge(part, dome, b, (1, 0, .7), (1.95, 0, 1.6), .95, "Blue", (0, mid, 0)); badge(part, dome, b, (0, 0, 1), (0, 0, 2.8), .95, "Cyan", (0, mid, 0))
    box(part, (-.17, y0 - 1.0, .53), (.17, y0 + (1.6 if n == 0 else 1.0), .87), "GoldPlain")
    for h, w, color in ((.62, .24, "GoldPlain"), (.44, .44, "GoldPlain")): box(part, (-h, y0 - w, .7 - w), (h, y0 + w, .7 + w), color); box(part, (-w, y0 - w, .7 - h), (w, y0 + w, .7 + h), color)
    if n == BELLS - 1: horn(part, (0, mid - 1.6, .5), (0, -1, -.1), (1, 0, 0), 2.0, 1.3)       # the last bell ends in a small tail
    for side, k in (("Right", 1), ("Left", -1)):          # two bunches, close to the middle of the bell, so the space between bells stays open
        name = f"{side}Tendrils{n + 1}"; m.part(name, (.95 * k, mid, .1))
        for x, y, x1, y1, long in ((1.5, .45, 2.0, .8, 2.6), (.85, -.4, 1.05, -.45, 3.3)):
            strand(name, [(x * k, mid + y, .15), (x1 * k, mid + y + .25, .15 - long * .35), (x * k, mid + (y + y1) / 2 - .25, .15 - long * .7), (x1 * k, mid + y1, .15 - long)], .55, ["Royal", "Blue", "Cyan"], 3)
        gem(name, (1.05 * k, mid - .45, -3.1), 1.3, -k)

K = .855                                   # the whole creature a little smaller, to fit the Void
for name, (pivot, grids) in list(m.parts.items()): m.parts[name] = (pivot * K, [(cells, scale, Matrix.Scale(K, 4) @ f) for cells, scale, f in grids])
