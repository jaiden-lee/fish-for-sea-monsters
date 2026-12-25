"""Chariot, a hippocamp: a green horse with a gold mane, webbed front legs and a koi tail. Sheet 03-Sunken-City-150m/25-27.png, row 2."""


def KIND(r):
    """A sea horse with legs. The neck and head nod, the mane trails the head, the front legs paddle in turn and the tail sweeps like a fish."""
    X, Y, Z, limb = r["X"], r["Y"], r["Z"], r["limb"]
    leg = lambda n, side, late: limb(n, "Body", (0, 0, -1), [(X, 17, 5, late), (Y, -5 * side, -3 * side, late + 1.4), (Z, 6 * side, 2 * side, late + 1)], bones=3, lag=.75)
    lock = lambda n, late: limb(n, "Face", (0, -1, 0), [(X, 5, 3, late), (Z, 6, 4, late + .6)], bones=4, lag=.8)
    return dict(spine=["Head", "Body", "Spine1", "Spine2", "Tail", "TailTip"], wave=.95, turn=(1, 9, 36), lobes=(.5, .75), seconds=1.7, bob=.14, roll=2,
        fins=[limb("Neck", "Body", Z, [(X, 2, 1.5, .4), (Z, 1.5, 1, 1.2)], bones=2, lag=.4),
              dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Neck2", moves=[(X, 4, 1.3), (Z, 2.5, 2)])]),
              lock("ManeTop", 1.6), lock("RightMane", 1.9), lock("LeftMane", 2.2), lock("RightManeLow", 2.3), lock("LeftManeLow", 2.6),
              leg("RightForeleg", 1, 0), leg("LeftForeleg", -1, math.pi)])


m = StudModel("Chariot", [("Green", "3A9789", True), ("GreenDeep", "2F8276", True), ("Cream", "FBE4B6", True), ("CreamDeep", "EDCF98", True), ("Coral", "FE6F4F", True), ("CoralDeep", "EC5B3C", True),
    ("Gold", "FEC833", True), ("GoldDeep", "EEAA1E", True), ("Gem", "12CFCB", False), ("GemLight", "8FF5EC", False), ("White", "FFFFFF", False), ("Ink", "14183A", False),
    ("Mouth", "6B2A2C", False), ("Tongue", "FF7A6B", False), ("Lid", "FBE4B6", False), ("Cheek", "FF9680", True)], OUT)
c = .26; s = (c, c, c); S = 41
Y = lambda px: (425 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (580 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
arc = lambda x, z: math.floor(abs(x) / c) - math.floor(z / c)            # counts blocks from the middle of the back down the side


def line(part, cells, lines, width, color):
    """Draws lines on both sides of `cells`, in (y, z), with thin half-size plates that follow the steps."""
    top = {}; e = c / 2; out = {}
    for i, j, k in cells: top[j, k] = max(top.get((j, k), -99), i)
    for (j, k), i in top.items():
        for a in (2 * j, 2 * j + 1):
            for b in (2 * k, 2 * k + 1):
                p = Vector(((a + .5) * e, (b + .5) * e))
                for l in lines:
                    for p0, p1 in zip(l, l[1:]):
                        p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; w = p - p0 - d * min(1, max(0, (p - p0).dot(d) / d.length_squared))
                        if w.length < width / 2: out[(i + 1) * 3, a, b] = color
    m.grid(part, {**out, **mirrored(out)}, (c / 3, e, e))


# body and koi tail. Rows are (y, bottom, top, half width)
def skin(x, y, z):
    if y > 1.35:
        front = y > 2.9 and abs(x) < 1.0 or z < -.95
        if front: return "CreamDeep" if (math.floor(z / c) + math.floor(abs(x) / c) // 2) % 3 == 0 else "Cream"
        return "GreenDeep" if (arc(x, z) + math.floor(y / c)) % 4 == 0 and (arc(x, z)) % 2 == 0 else "Green"
    if y > 1.1: return "Cream"
    if z < -.85 + .3 * max(0, -y): return "CreamDeep" if math.floor(y / c) % 4 == 0 else "Cream"
    q = next((a, b) for a, b in zip(ROWS, ROWS[1:]) if b[0] <= y <= a[0] or b is ROWS[-1]); t = (y - q[0][0]) / (q[1][0] - q[0][0]); low, high, wide = (a + (b - a) * t for a, b in zip(q[0][1:], q[1][1:]))
    v = math.atan2(abs(x) / wide, (z - (low + high) / 2) / (high - low) * 2) / math.pi * 4 + .5; u = y / 1.04 + .5 * (int(v) % 2)       # rows of scales, each a coral spot in a cream rim
    return "Coral" if ((u % 1 - .5) / .42) ** 2 + ((v % 1 - .5) / .4) ** 2 < 1 else "Cream"
ROWS = [(4.0, -.6, .7, .7), (3.6, -1.0, .95, 1.0), (3.0, -1.25, 1.0, 1.25), (2.2, -1.45, .85, 1.35), (1.2, -1.62, .68, 1.28), (.4, -1.62, .62, 1.15), (-.5, -1.2, .58, .92), (-1.3, -.6, .55, .64), (-1.9, -.12, .62, .42), (-2.2, .05, .62, .36)]
torso = hull(ROWS, c, skin, power=2.3)
m.part("Torso", (0, 0, .2)); m.grid("Torso", torso, s)
line("Torso", torso, [[(2.6, -.05), (2.3, .45), (1.7, .45), (1.25, .1), (1.0, -.45), (.35, -.45), (.2, .05), (.6, .1)]], .3, "Gold")
line("Torso", torso, [[(1.95, -.2), (1.8, -.2)]], .5, "Cream")

# neck
NECK = [(.5, 2.8, 1.08, 1.05), (1.1, 2.85, .95, .9), (1.9, 2.95, .85, .8)]          # height, middle, half length, half width
def neck_at(z):
    for a, b in zip(NECK, NECK[1:]):
        if a[0] <= z <= b[0]: t = (z - a[0]) / (b[0] - a[0]); return [p + (q - p) * t for p, q in zip(a, b)]
def in_neck(x, y, z): n = neck_at(z); return n and (abs(x) / n[3]) ** 2.4 + (abs(y - n[1]) / n[2]) ** 2.4 <= 1
def neck_skin(x, y, z):
    if y > 3.05: return "CreamDeep" if (math.floor(z / c) + math.floor(abs(x) / c) // 2) % 3 == 0 else "Cream"
    return "GreenDeep" if (math.floor(y / c) + math.floor(z / c)) % 4 == 0 and math.floor(z / c) % 2 == 0 else "Green"
m.part("Neck", (0, 2.75, .55)); m.grid("Neck", solid(in_neck, (-1.2, 1.5, .5), (1.2, 4.2, 1.9), c, neck_skin), s)

# head
m.part("Head", (0, 2.75, 1.75))
def face(x, y, z):
    if (y - 2.85) ** 2 + (z - 1.66) ** 2 < .2 and abs(x) > .6: return "Cheek"
    if y > 4.25 or z < 1.95 and y > 2.7 or abs(x) < .4 and y > 3.2 and z < 3.1: return "Cream"
    return "Green"
head = hull([(5.35, 1.35, 2.25, .74), (5.05, 1.2, 2.4, .88), (4.5, 1.2, 2.45, .78), (4.05, 1.15, 2.85, .9), (3.5, 1.15, 3.25, 1.05), (2.9, 1.2, 3.4, 1.08), (2.2, 1.6, 3.2, .85)], c, face, power=2.7)
eyes(m, "Head", head, c, at=(.95, 3.6, 2.35), out=(.88, .47, .05), size=1.2, skin="Lid")
mouth(m, "Head", head, c, z=1.52, pattern=["X........X", "XXXXXXXXXX", ".XRTTTTRX.", "..XRTTRX.."], colors={"R": "Mouth", "T": "Tongue"}, size=.11)
sticker(m, "Head", head, c, (.52, 5.2, 2.08), (0, 1, 0), ["X.", "XX"], {"X": "Mouth"}, .11)
m.grid("Head", head, s)

# crown: a gold kite on the forehead with a gem on it
e = .17; crown = frame((0, 3.98, 3.12), (-1, 0, 0), (0, -.72, .7))
m.grid("Head", flat([(0, -.95), (.32, -.5), (.95, .05), (.5, .4), (0, 1.35), (-.5, .4), (-.95, .05), (-.32, -.5)], e, lambda a, b: "GoldDeep" if abs(a) > .6 or b < -.6 or b > .95 else "Gold", thick=3), (e, e, .17), crown)
m.grid("Head", flat([(0, -.45), (.4, .1), (0, .65), (-.4, .1)], e, lambda a, b: "GemLight" if b > .1 and a > 0 else "Gem", thick=2), (e, e, .14), crown @ Matrix.Translation((0, 0, .2)))
# ears
ear = flat([(-.2, -.25), (-.2, .25), (.4, .42), (.9, .3), (1.3, 0), (.9, -.3), (.4, -.42)], e, lambda a, b: "Green" if abs(b) < .2 - .08 * (a > .7) and .1 < a < 1.0 else "Cream", thick=1)
back = flat([(-.2, -.25), (-.2, .25), (.4, .42), (.9, .3), (1.3, 0), (.9, -.3), (.4, -.42)], e, "Cream", thick=1)
ear = {**{(i, j, k - 1): v for (i, j, k), v in back.items()}, **ear}; f = frame((.78, 2.95, 3.05), (.62, -.3, .85), (.5, -.55, -.5))
for q in (f, MIRROR @ f): m.grid("Head", ear, (e, e, .16), q)

# mane: one lock over the top and two on each side, each with a curl at its end
def hair(pts):
    """Strands that follow the lock: a dark one below, a thin dark one in the middle."""
    Q = [(Vector(p[:3]), p[3]) for p in pts]
    def color(x, y, z):
        q = Vector((x, y, z)); best = None
        for (a, ra), (b, rb) in zip(Q, Q[1:]):
            d = b - a; t = min(1, max(0, (q - a).dot(d) / d.length_squared)); n = q - a - d * t
            if best is None or n.length < best[0]: side = d.cross(X_AXIS).normalized(); best = n.length, n.dot(side if side.z > 0 else -side) / (ra + (rb - ra) * t)
        return "GoldDeep" if best[1] < -.45 or 0 < best[1] < .22 else "Gold"
    return color
X_AXIS = Vector((1, 0, 0))
def lock(name, pts, side=True):
    cells = tube(pts, c, hair(pts))
    if not side: m.part(name, pts[0][:3]); m.grid(name, cells, s); return
    m.part("Right" + name, pts[0][:3]); m.grid("Right" + name, cells, s); m.part("Left" + name, (-pts[0][0], *pts[0][1:3])); m.grid("Left" + name, mirrored(cells), s)
lock("ManeTop", [(0, 2.9, 3.35, .6), (0, 2.2, 3.7, .72), (0, 1.4, 3.72, .62), (0, .6, 3.4, .46), (0, 0, 3.35, .33), (0, -.42, 3.75, .27), (0, -.3, 4.3, .25), (0, .2, 4.4, .2)], False)
lock("Mane", [(.6, 2.2, 2.9, .5), (.95, 1.5, 2.75, .56), (1.15, .7, 2.2, .52), (1.4, -.1, 1.8, .42), (1.6, -.8, 1.8, .32), (1.7, -1.25, 2.2, .27), (1.7, -1.1, 2.75, .24), (1.65, -.6, 2.8, .2)])
lock("ManeLow", [(.8, 2.1, 2.3, .42), (1.15, 1.75, 1.75, .46), (1.5, 1.4, 1.2, .42), (2.0, 1.15, .95, .32), (2.45, .95, 1.2, .26), (2.45, .85, 1.7, .23), (2.05, .85, 1.85, .2)])

# front legs: a gold cuff and a webbed hand that faces forward
b = .2; root = Vector((1.05, 2.45, -.35)); elbow = Vector((1.6, 2.75, -.75)); cuff = Vector((1.8, 3.25, -1.15)); down = (cuff - elbow).normalized()
arm = tube([(*root, .52), (*elbow, .44), (*cuff, .3)], b, lambda x, y, z: "GreenDeep" if math.floor(z / b) % 3 == 0 else "Green")
ring = tube([(*(cuff - down * .06), .44), (*(cuff + down * .06), .44)], b, lambda x, y, z: "GoldDeep" if z < cuff.z - .1 else "Gold")
WEB = [(-.1, -.25), (-.1, .25), (.7, .7), (1.4, 1.4), (1.6, .7), (2.1, .1), (1.75, -.55), (1.6, -1.35), (.75, -.8)]
def web(a, h):
    p = Vector((a, h)); near = min((p - Vector(u) - (Vector(v) - Vector(u)) * min(1, max(0, (p - Vector(u)).dot(Vector(v) - Vector(u)) / (Vector(v) - Vector(u)).length_squared))).length for u, v in zip(WEB, WEB[1:] + WEB[:1]))
    if near < .17 or a < .25: return "Green"
    return "CreamDeep" if abs(h - a * .06) < .1 or abs(abs(h) - a * .5) < .08 else "Cream"
hand = flat(WEB, .2, web, thick=2); f = frame(cuff + down * .25, (.42, .3, -.9), (.75, -.6, .25))
arm = {q: v for q, v in arm.items() if q not in ring}
for side, name in ((1, "Right"), (-1, "Left")):
    m.part(name + "Foreleg", (root.x * side, root.y, root.z)); put = (lambda k: k) if side > 0 else mirrored
    m.grid(name + "Foreleg", put({**arm, **ring}), (b, b, b)); m.grid(name + "Foreleg", hand, (.2, .2, .14), f if side > 0 else MIRROR @ f)

# koi tail fin
CREAM = [P((526, 556), (524, 512), (545, 474), (600, 452), (616, 458), (584, 500), (574, 535), (552, 552)), P((535, 568), (577, 553), (600, 588), (634, 628), (590, 636), (566, 626), (560, 600))]
LEAF = [P((505, 565), (524, 532), (548, 520), (544, 542), (524, 562)), P((505, 566), (538, 566), (566, 586), (542, 588), (515, 575))]
def koi(y, z):
    if any(in_polygon((y, z), q) for q in LEAF): return "CoralDeep"
    return "Cream" if any(in_polygon((y, z), q) for q in CREAM) else "Coral"
fin = upright(P((492, 582), (494, 548), (504, 525), (512, 500), (540, 474), (580, 460), (626, 452), (614, 498), (590, 534), (566, 552), (590, 553), (610, 575), (622, 600), (638, 632), (590, 638), (556, 626), (530, 605)), c, koi)
m.part("Tail", (0, Y(500), Z(565))); m.grid("Tail", fin, s)
