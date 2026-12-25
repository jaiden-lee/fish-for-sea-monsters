"""Locksmith, a grumpy hermit crab that wears a safe and carries gold keys. Sheet 09-Secret-and-Forgotten/73-75-Secret.png, row 3."""
LEGS = [[(1.9, -.1, 2.2), (3.8, .9, 2.5), (5.0, 1.6, 1.75), (5.45, 1.9, 0)], [(2.0, -2.2, 2.2), (4.1, -2.3, 2.5), (5.3, -2.4, 1.75), (5.8, -2.4, 0)],
        [(1.8, -4.2, 2.2), (3.7, -5.0, 2.5), (4.8, -5.7, 1.75), (5.25, -6.0, 0)]]                   # hip, knee, ankle, toe, right side
DOOR = (3.75, -3.6, 5.6); R_DOOR = 2.5                      # the middle of the right door, and its radius
KEY = Vector((-.3, .86, -.42)).normalized()                  # the way the right key points


def KIND(r):
    """Somebody cracks the safe. The dials turn one way, then back, then click to the number. The keys twist, both doors swing open,
    the treasure pops forward, and the doors slam shut so the handle rattles. The legs shuffle all the time."""
    X, Y, Z, hinge, limb, pair, feather = (r[k] for k in ("X", "Y", "Z", "hinge", "limb", "pair", "feather")); B = 5; path = lambda *stops: r["path"](B, *stops)
    # beats: 0 to 2.2 the dial, 2.1 to 2.6 the keys, 2.6 to 4.2 open
    dial = path((.1, 0), (.85, -.62), (1.1, -.62), (1.75, .3), (1.95, .3), (2.2, .125), (4.45, .125), (4.95, 0))
    keys = path((1.75, 0), (2.0, -.16), (2.42, 1), (2.52, .94), (4.0, .94), (4.45, -.05), (4.7, 0))
    door = path((2.42, 0), (2.52, .05), (2.64, .03), (3.14, 1.06), (3.36, .97), (3.55, 1), (3.95, 1), (4.03, 1.03), (4.38, 0), (4.5, .06), (4.62, 0))
    gold = path((2.6, 0), (3.2, 1.1), (3.42, 1), (3.9, 1), (4.2, 0))
    proud = path((2.3, 0), (2.5, -.35), (3.1, 1), (3.95, 1), (4.38, -.5), (4.7, 0))        # crouch, stand tall, get knocked down by the slam
    clank = path((4.36, 0), (4.46, 1), (4.6, -.7), (4.76, .4), (4.92, -.18), (5.08, 0))
    lift = lambda x: feather(x + math.pi + .15) ** 1.4; deg = math.degrees; step = .62; fins = []
    for side, k, late in (("Right", 1, 0), ("Left", -1, math.pi)):
        for i, (hip, knee, ankle, toe) in enumerate(LEGS):
            d = Vector(((toe[0] - hip[0]) * k, toe[1] - hip[1], 0)); far = d.length; d.normalize(); up = d.cross(Z); p = i * math.tau / 3 + late; n = f"{side}%s{i + 1}"
            swing, reach = deg(step * Z.cross(d).y / far), deg(step * d.y / 2.3)
            fins += [hinge(n % "Leg", "Body", d, [(Z, swing, p), (up, reach * .5, p), (up, 7, p, lift)]), hinge(n % "Shin", n % "Leg", -Z, [(up, reach, p), (up, 9, p + .4, lift)])]
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, beats=B, seconds=1.55, bob=.03, roll=0,
        fins=[hinge("Shell", "Body", -Y, [(Y, 1.8, .5), (X, 1.0, 1.7), (X, -3.2, 0, proud)], slides=[(Z, .05, .9, lambda x: math.sin(2 * x)), (Z, .22, 0, proud)]),
              dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Body", moves=[(Z, 3.5, .3), (X, 2.2, 1.4), (X, 6, .1, proud)], slides=[(Y, .12, .9, math.sin)])]),
              *fins,
              *pair(hinge, "Door", "Shell", X, [(Z, -76, 0, door)]), *pair(hinge, "Dial", "RightDoor", X, [(X, 360, 0, dial)]),
              *(hinge(n + "Treasure", "Shell", X * k, [(X, 3, .5)], slides=[(X * k, .75, 0, gold)]) for n, k in (("Right", 1), ("Left", -1))),
              hinge("Handle", "Shell", Z, [(Y, 9, 0, clank)]),
              *pair(hinge, "Claw", "Body", Y, [(X, 4.5, .4), (Z, 4, 1.5), (X, 7, 0, proud)]), 
              *(hinge(n + "Key", n + "Claw", Y, [(Vector((KEY.x * k, KEY.y, KEY.z)), 95 * k, 0, keys), (Vector((KEY.x * k, KEY.y, KEY.z)), 5 * k, 1.1), (X, 3, 1.2)]) for n, k in (("Right", 1), ("Left", -1))),
              *pair(limb, "Whisker", "Face", Z, [(X, 7, 6, .4), (Y, 5, 5, 1.7), (X, -9, 0, 0)], bones=3, lag=.85)])


m = StudModel("Locksmith", [("Brown", "744F36", True), ("BrownDeep", "50362A", True), ("BrownLight", "8E6545", True), ("Rim", "D79C4E", True), ("Swirl", "FFC636", False),
    ("Gold", "F6B92C", True), ("GoldDeep", "D08E1E", True), ("GoldLight", "FFDC58", True), ("Dial", "2C2B3B", False), ("Digit", "FFF3DA", False), ("Red", "CB5340", True), ("RedDeep", "8F382F", True),
    ("Tip", "E8C091", True), ("Ink", "171722", False), ("Cyan", "2FF3F3", False), ("Ice", "C9FFFF", False)], OUT)
c = .45; s = (c, c, c)
FLIP = lambda k, f: f if k > 0 else MIRROR @ f


def bar(p, q, sizes, color, c=c):
    """A straight square bar of blocks. sizes: how many blocks thick, from start to end."""
    cells = {}; p, q = Vector(p) / c, Vector(q) / c; count = 60
    for t in range(count + 1):
        w = sizes[min(len(sizes) - 1, int(t / count * len(sizes)))]; at = p.lerp(q, t / count); lo = [round(v - w / 2) for v in at]
        for i in range(w):
            for j in range(w):
                for k in range(w): cells.setdefault((lo[0] + i, lo[1] + j, lo[2] + k), color(t / count) if callable(color) else color)
    return cells


def draw(part, cells, e, thick, f):
    """A flat drawing in plain colors, made of as few blocks as possible. cells: {(across, up): color}."""
    left = dict(cells)
    while left:
        i, j = min(left, key=lambda b: (b[1], b[0])); color = left[i, j]; w = h = 1
        while left.get((i + w, j)) == color: w += 1
        while w > 0 and all(left.get((i + q, j + h)) == color for q in range(w)): h += 1
        tall = 1
        while left.get((i, j + tall)) == color: tall += 1
        if tall > w * h: w, h = 1, tall
        for a in range(w):
            for b in range(h): del left[i + a, j + b]
        m.grid(part, {(0, 0, 0): color}, (w * e, h * e, thick), f @ Matrix.Translation((i * e, j * e, 0)))


# ---- the safe: a rounded box with an arched opening in front, a gold porthole on each side and room for treasure behind it
MID, RAD = (0, -2.75, 5.45), (4.05, 4.15, 3.35)
def egg(x, y, z, grow=0): return (abs(x) / (RAD[0] + grow)) ** 2.45 + sum((abs(p - o) / (a + grow)) ** 2.5 for p, o, a in zip((y, z), MID[1:], RAD[1:]))
def front(z): return 1.35 - max(0, 6.3 - z) * .62             # the opening leans forward at the top
def arch(x, z): return ((abs(x) / 2.8) ** 2.4 + (max(0, z - 3) / 3.35) ** 2.4) ** (1 / 2.4)
def around_door(y, z): return math.hypot(y - DOOR[1], z - DOOR[2])
def is_lip(x, y, z): return y > front(z) - 1.0 and z > 2.9 and (1 <= arch(x, z) < 1.27 or arch(x, z) >= 1 and z < 5.2)
def in_shell(x, y, z):
    x = abs(x); d = around_door(y, z)
    if d < 2.0 and x > 2.4: return False
    if d < 2.62 and 2.9 < x < DOOR[0]: return True
    if is_lip(x, y, z): return y < front(z) + .42 and egg(x, y, z, .5) < 1
    return y < front(z) and egg(x, y, z) < 1 and not (y > front(z) - .95 and arch(x, z) < 1)
def shell_skin(x, y, z):
    x = abs(x); d = around_door(y, z)
    if d < 2.62 and x > 2.1 and (x > 3.15 or d < 2.1): return "GoldDeep"
    if is_lip(x, y, z): return "BrownLight" if y < front(z) - .55 else "Rim"
    if z < 3.2 or y > front(z) - 1.8 and arch(x, z) < 1: return "BrownDeep"
    if abs(y + 6.1) < .21 or abs(y + .1) < .21 and z > 5: return "BrownDeep"                 # seams between the panels
    return "BrownLight" if z > 8.2 else "Brown"
shell = solid(in_shell, (-4.6, -7.4, 2), (4.6, 2.2, 9.2), c, shell_skin)
m.part("Shell", (0, -2.2, 3.4)); m.grid("Shell", shell, s)
SCROLLS = [["..XXXX..", ".XX..XX.", "XX....XX", "XX.XX.XX", "XX..X.XX", ".XXXX...", ".....XXX"], ["XXX.....", "...XXXX.", ".X..X.XX", "XX.XX.XX", "XX....XX", ".XX..XX.", "..XXXX.."]]
def scroll(part, pattern, e, f, thick=.3):
    """A gold swirl on a flat plate that is sunk into the body. f: where its middle goes, with Z pointing out."""
    draw(part, {(i, len(pattern) - 1 - q): "Swirl" for q, row in enumerate(pattern) for i, ch in enumerate(row) if ch == "X"}, e, thick, f @ Matrix.Translation((-len(pattern[0]) * e / 2, -len(pattern) * e / 2, -thick)))
def facing(at, out, up):
    n = Vector(out).normalized(); u = Vector(up); u = (u - n * u.dot(n)).normalized(); f = Matrix((u.cross(n), u, n)).transposed().to_4x4(); f.translation = Vector(at); return f
def skin_at(cells, at, out, wide, size=c):
    """How far `cells` reach in the direction `out`, around `at`."""
    at, n = Vector(at), Vector(out).normalized(); near = [d.dot(n) for b in cells for d in [Vector((b[0] + .5, b[1] + .5, b[2] + .5)) * size - at] if (d - n * d.dot(n)).length < wide]
    return at + n * (max(near) + size / 2)
for k in (1, -1):
    for pattern, at, out, up, e in ((SCROLLS[0], (2.3, .05, 7.95), (.5, .55, .7), (.1, -1, .5), .22), (SCROLLS[0], (2.15, -4.6, 8), (0, 0, 1), (.2, 1, 0), .2), (SCROLLS[1], (1.75, -6, 6.2), (0, -1, 0), (0, 0, 1), .27)):
        scroll("Shell", pattern, e, FLIP(k, facing(skin_at(shell, at, out, .7) + Vector(out) * .08, out, up)), .5)
    m.grid("Shell", {(0, 0, q): "GoldDeep" if q in (1, 2) else "Gold" for q in range(4)}, (.62, .62, .78), FLIP(k, Matrix.Translation((2.95, -6.9, DOOR[2] - 1.56))))
    for z in (-1.75, .75): m.grid("Shell", {(i, j, q): "GoldLight" if i + q == 2 else "Gold" for i in range(2) for j in range(2) for q in range(2)}, (.48, .55, .5), FLIP(k, Matrix.Translation((2.8, -7.15, DOOR[2] + z))))

# handle
m.part("Handle", (0, -2.8, 8.6)); grip = {}
for j in range(-4, 4):
    for i in (-1, 0):
        for k in range(4):
            if k == 3 and -4 < j < 3 or k == 2 and not -2 <= j <= 1 or k < 2 and not -3 < j < 2: grip[i, j, k] = "GoldLight" if k == 3 else "Gold"
for j in (-5, -4, -3, 2, 3, 4):
    for i in (-2, -1, 0, 1): grip[i, j, 0] = "GoldDeep"
m.grid("Handle", grip, s, Matrix.Translation((0, -2.8, 8.6)))

# ---- doors, dials and treasure. Each side has its own frame, so the numbers read the right way round
FONT = {"0": "XXX X.X X.X X.X XXX", "1": ".X. XX. .X. .X. XXX", "2": "XXX ..X XXX X.. XXX", "3": "XXX ..X XXX ..X XXX", "5": "XXX X.. XXX ..X XXX", "6": "XXX X.. XXX X.X XXX", "7": "XXX ..X ..X ..X ..X", "9": "XXX X.X XXX ..X XXX"}
def disk(radius, e, color, k=0, inner=0):
    n = math.ceil(radius / e); return {(i, j, k): color(((i + .5) * e), ((j + .5) * e)) if callable(color) else color for i in range(-n, n) for j in range(-n, n) if inner <= math.hypot((i + .5) * e, (j + .5) * e) < radius}
for name, k in (("Right", 1), ("Left", -1)):
    F = Matrix(((0, 0, k), (k, 0, 0), (0, 1, 0))).to_4x4(); F.translation = (DOOR[0] * k, DOOR[1], DOOR[2]); at = lambda *p: F @ Matrix.Translation(p)
    e = .33
    m.part(name + "Door", (DOOR[0] * k, DOOR[1] - R_DOOR + .1, DOOR[2]))
    m.grid(name + "Door", disk(2.62, .375, lambda u, v: "GoldLight" if math.hypot(u, v) > 2.3 and v > .3 else "Gold", 0, 2.02), (.375, .375, .42), at(0, 0, .02))
    m.grid(name + "Door", disk(2.05, .52, lambda u, v: "GoldLight" if math.hypot(u, v) < .7 else "GoldDeep" if min(abs(u), abs(v)) < .52 else "Brown"), (.52, .52, .34), at(0, 0, -.25))      # the inside, with its bolts
    m.grid(name + "Door", {(i, j, 0): "Red" for i in (-1, 0) for j in range(2)}, (.2, .26, .2), at(0, 2.08, .36))                         # the mark that points at the number
    m.part(name + "Dial", (DOOR[0] * k, DOOR[1], DOOR[2]))
    draw(name + "Dial", {b[:2]: "Dial" for b in disk(2.12, .2, "Dial")}, .2, .22, at(0, 0, .06))
    q = .125
    for n, text in enumerate(("0", "10", "20", "30", "50", "60", "70", "90")):
        a = math.tau * n / 8; mid = Vector((math.sin(a) * 1.4, math.cos(a) * 1.55)); w = 4 * len(text) - 1; cells = {}
        for t, ch in enumerate(text):
            for row, line in enumerate(FONT[ch].split()): cells.update({(t * 4 + i, 4 - row): "Digit" for i, x in enumerate(line) if x == "X"})
        draw(name + "Dial", cells, q, .07, at(mid.x - w * q / 2, mid.y - 2.5 * q, .26))
        m.grid(name + "Dial", {(0, 0, 0): "Gold"}, (.12, .36, .07), at(0, 0, .26) @ Matrix.Rotation(-a, 4, "Z") @ Matrix.Translation((-.05, .72, 0)))
    m.grid(name + "Dial", disk(.76, .37, "Gold"), (.37, .37, .34), at(0, 0, .27)); m.grid(name + "Dial", disk(.4, .24, "GoldLight"), (.24, .24, .28), at(0, 0, .59))
    m.grid(name + "Dial", {(0, 0, 0): "GoldDeep"}, (.2, .55, .09), at(-.1, .1, .84))
    # treasure: a stepped heap of coins with gems
    m.part(name + "Treasure", (2.5 * k, DOOR[1], DOOR[2])); heap = {}
    for h, top in enumerate((9, .75, -.1)):
        heap.update({b: v for b, v in disk(1.9, .47, lambda u, v: ("Gold", "GoldLight")[(math.floor(u / .47) + math.floor(v / .47) * 2 + h) % 3 == 0] if h else "GoldDeep", h).items() if (b[1] + .5) * .47 < top - .25 * abs((b[0] + .5) * .47)})
    m.grid(name + "Treasure", heap, (.47, .47, .3), at(0, 0, -1.38))
    for u, v, w, size in ((-.75, .25, .72, .2), (.6, .4, .72, .2), (-.1, -.55, 1.08, .24), (-1.05, -.6, 1.08, .19), (.9, -.75, 1.08, .2), (.1, 1.2, .36, .2)):
        coin = {(i, j): "Swirl" for i in range(-2, 2) for j in range(-2, 2) if (i, j) not in ((-2, -2), (-2, 1), (1, -2), (1, 1))}
        draw(name + "Treasure", coin, size, .18, at(u, v, w * .83 - 1.38)); m.grid(name + "Treasure", {(0, 0, 0): "GoldDeep"}, (size * 2, size * 2, .06), at(u - size, v - size, w * .83 - 1.21))
    for u, v, w, color in ((.4, -1.35, 1.08, "Cyan"), (-.6, -1.35, 1.08, "Red"), (1.0, 1.0, .36, "Cyan"), (-.9, 1.05, .36, "Red")):
        m.grid(name + "Treasure", {(0, 0, 0): color}, (.46, .46, .32), at(u, v, w * .83 - 1.38) @ Matrix.Rotation(math.pi / 4, 4, "Z") @ Matrix.Translation((-.23, -.23, 0)))

# ---- body and head
under = hull([(1.3, 1.7, 2.9, 1.5), (.8, 1.45, 2.9, 2.0), (-1.5, 1.25, 2.9, 2.4), (-4, 1.4, 2.9, 2.4), (-5.6, 1.9, 2.9, 1.7)], .5, lambda x, y, z: "RedDeep" if y > -.6 or z > 2.1 else "BrownDeep", power=2.8)
m.part("Torso", (0, -2, 3)); m.grid("Torso", under, (.5, .5, .5))
head = hull([(3.0, 3.6, 4.6, .6), (2.65, 3.2, 5.3, 1.15), (2.2, 2.8, 5.75, 1.6), (1.4, 2.6, 6.0, 1.8), (.4, 2.6, 6.0, 1.8), (-.9, 2.5, 4.6, 1.8)], c, lambda x, y, z: "Brown" if z > 5.35 else "Ink" if z > 4.5 and y > 1.6 else "RedDeep", power=2.7)
m.part("Head", (0, .9, 4.4))
ANGRY = ["K K K . . . . . .", "K K K K K . . . .", "K C C K K K K . .", "K C W C C K K K K", "K C W W C C C K K", "K K C C C C K K K", ". K K C C K K K .", ". . K K K K K . ."]
class Plain:                              # the eye plates in as few blocks as possible
    def grid(self, part, plate, scale, f): draw(part, {b[:2]: v for b, v in plate.items() if b[2] == 0}, scale[0], .35, f @ Matrix.Translation((0, 0, scale[2] - .35)))
eyes(Plain(), "Head", head, c, at=(1.02, 2.5, 4.85), out=(.5, .86, .04), size=1.35, pattern=ANGRY, colors={"K": "Ink", "C": "Cyan", "W": "Ice"}, skin="Ink")
m.grid("Head", head, s)
muzzle = hull([(3.85, 2.95, 3.9, .5), (3.4, 2.4, 4.3, .92), (2.8, 2.1, 4.5, 1.15), (2.0, 2.1, 4.4, 1.15)], c, lambda x, y, z: "RedDeep" if z < 2.6 or abs(x) > .8 else "Red", power=2.2)
m.grid("Head", {b: v for b, v in muzzle.items() if b not in head}, s)
brow = {(i, j, k): "BrownLight" if k else "Brown" for i in range(6) for j in range(3) for k in range(2 if i > 0 else 1)}
f = frame((.02, 2.2, 5.18), (1, -.22, .36), (0, 1, .12))
for g in (f, MIRROR @ f): m.grid("Head", {(i, j, k): v for (i, j, k), v in brow.items()}, (.33, .33, .25), g)

# feelers with a round club at the end
b = .36
feeler = bar((.6, 1.9, 5.7), (.75, 2.15, 6.8), (1,), "Red", b); feeler.update(bar((.75, 2.15, 6.8), (1.05, 3.1, 7.6), (1,), "Red", b)); feeler.update(bar((1.1, 3.4, 7.75), (1.2, 4.0, 7.75), (2,), "Red", b))
m.part("RightWhisker", (.6, 1.9, 5.8)); m.grid("RightWhisker", feeler, (b, b, b)); m.part("LeftWhisker", (-.6, 1.9, 5.8)); m.grid("LeftWhisker", mirrored(feeler), (b, b, b))

# ---- legs: thick banded segments with a long pale point
l = .42
for n, (hip, knee, ankle, toe) in enumerate(LEGS):
    shin = {}; di, dj = 1, 1 if toe[1] > ankle[1] else 0         # level layers: a cuff, then a pale claw that ends in its outer corner
    i, j = round(ankle[0] / l - 1.5), round(ankle[1] / l - 1.5)
    for k, wide, a, b, color in ((4, 3, 0, 0, "Red"), (3, 3, 0, 0, "RedDeep"), (2, 2, 1, dj, "Tip"), (1, 2, 1, dj, "Tip"), (0, 1, 2, 2 * dj, "Tip")):
        shin.update({(i + a + u, j + b + v, k): color for u in range(wide) for v in range(wide)})
    leg = bar(knee, ankle, (3,), "Red", l); leg.update(bar(Vector(hip).lerp(Vector(knee), .3), knee, (2, 2, 3), lambda t: "RedDeep" if t < .66 else "Red", l))
    for name, cells, pivot in (("Leg", {q: v for q, v in leg.items() if q not in shin and q[2] > 3}, hip), ("Shin", shin, ankle)):
        m.part(f"Right{name}{n + 1}", pivot); m.grid(f"Right{name}{n + 1}", cells, (l, l, l)); m.part(f"Left{name}{n + 1}", (-pivot[0], *pivot[1:])); m.grid(f"Left{name}{n + 1}", mirrored(cells), (l, l, l))

# ---- claws: a brown barrel with a gold swirl that ends in a key
A, WRIST = Vector((1.8, 1.5, 3.2)), Vector((3.05, 3.8, 3.05)); axis = (WRIST - A).normalized()
barrel = {}; e = .42
for i, (rad, color) in enumerate([(.75, "RedDeep"), (.75, "RedDeep"), (1.3, "BrownDeep"), (1.33, "Brown"), (1.33, "Brown"), (1.33, "Brown"), (.95, "BrownDeep")]):
    barrel.update({(i, j, k): color for j in range(-3, 3) for k in range(-3, 3) if (abs(j + .5) ** 3.2 + abs(k + .5) ** 3.2) ** .3125 * e < rad})
arm = frame(A, axis, (0, 0, 1))
def key_shape(a, b):
    ring = math.hypot(a - 1.35, b); hole = math.hypot(a - 1.15, abs(b) - .42) < .42 or math.hypot(a - 1.75, b) < .4 or abs(b) < .3 and 1 < a < 1.75
    if ring < 1.5 and not hole: return "GoldLight" if ring > 1.15 and b > .2 else "Gold"
    if 2.6 < a < 5 and abs(b) < .45: return "GoldLight" if b > 0 else "Gold"
    if (3.2 < a < 3.75 or 4.25 < a < 5) and -1.3 < b < 0: return "Gold" if b > -.95 else "GoldDeep"
g = .31; key = {(i, j, k): v for i in range(0, 17) for j in range(-6, 6) for v in [key_shape((i + .5) * g, (j + .5) * g)] if v for k in (-1, 0)}
key = {**key, **{(i, j, k): v for (i, j, q), v in key.items() if i > 9 and j in (-1, 0) for k in (-2, 1)}}
grip_at = frame(WRIST - KEY * .15, KEY, (-.5, 0, .87))
for name, k in (("Right", 1), ("Left", -1)):
    flip = lambda p: (p[0] * k, p[1], p[2])
    m.part(name + "Claw", flip(A)); m.grid(name + "Claw", barrel, (e, e, e), FLIP(k, arm))
    for turn in (0, -90): scroll(name + "Claw", SCROLLS[0 if turn else 1], .19, FLIP(k, arm @ Matrix.Rotation(math.radians(turn), 4, "X") @ Matrix.Translation((1.9, 0, 1.34))), .12)
    m.part(name + "Key", flip(WRIST - KEY * .15)); m.grid(name + "Key", key, (g, g, g), FLIP(k, grip_at))
