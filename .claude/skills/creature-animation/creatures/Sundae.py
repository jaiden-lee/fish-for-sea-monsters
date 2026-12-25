"""Sundae, a baby turtle with a honeycomb shell in sunset colors. Sheet 01-Coral-Reef-0m/07-09.png, row 3."""
KIND = "Turtle"
m = StudModel("Sundae", [("Mint", "91F3CA", True), ("MintDeep", "5FD6AE", True), ("Cream", "FEEDC5", True), ("Sand", "E8C98A", True), ("Orange", "FEA04C", True), ("Coral", "FE7F72", True), ("Red", "FC5F4C", True), ("Pink", "FA4C70", True),
    ("Yellow", "FEDA1C", True), ("Amber", "FCB904", True), ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Tongue", "FF6F7E", False)], OUT)
c = .2; s = (c, c, c); S = 56
Y = lambda px: (345 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (890 - py) / S

# shell: a dome with hexagons on it, and a cream rim that lifts over the neck
MID, LONG, WIDE, TALL = Y(374), 2.3, 1.95, 2.35
HEX = [(1.5 * (i + .5 * (r % 2)), 1.3 * r) for r in range(-4, 5) for i in range(-4, 5)]
def shade(u, v):
    if abs(u) + abs(v) < .1 or (.5 < u < 1 and 1 < abs(v) < 1.5): return "Orange"
    return "Red" if u > 1.4 else "Pink" if u < -1.4 or (u < .2 and abs(v) > 2) else "Coral"
def honeycomb(x, y, z):
    n = Vector((x / WIDE, (y - MID) / LONG, max(0, z) / TALL)); far = math.acos(min(1, n.z / (n.length or 1))) / (math.pi / 2); a = math.atan2(n.x, n.y)
    u, v = far * math.cos(a) * 3.5, abs(far * math.sin(a) * 3.3); d = sorted((math.hypot(u - p, v - q), p, q) for p, q in HEX)
    edge = min((r * r - d[0][0] ** 2) / 2 / math.hypot(p - d[0][1], q - d[0][2]) for r, p, q in d[1:7])
    return "Cream" if edge < .13 else shade(*d[0][1:])
def ring(x, y, grow=0):                  # 1 at the shell's edge. The back is a little pointed
    t = (y - MID) / (LONG + grow); w = (WIDE + grow) * (1 - .18 * max(0, -t) ** 2); return (abs(x) / w) ** 2.2 + abs(t) ** 2.2
lift = lambda y: max(0, y - Y(292)) * 1.0
def shell(x, y, z):
    low = lift(y); q = ring(x, y)
    if low <= z < low + .4 and ring(x, y, .22) <= 1: return "Sand" if z < low + .2 and ring(x, y) > .7 else "Cream"
    return honeycomb(x, y, z) if z >= low + .4 and q + (z / TALL) ** 2.2 <= 1 else None
top = solid(lambda x, y, z: z > 0, (-2.6, -3.2, 0), (2.6, 2.6, 2.6), c, shell)

def under(x, y, z):
    if z > Z(900): return "MintDeep"
    return "Sand" if abs(x) < .1 or any(abs(y - q) < .1 for q in (1.1, .1, -.9)) and abs(x) < 9 else "Cream"
rows = [(236, 850, 910, .8), (262, 862, 921, 1.35), (330, 872, 930, 1.75), (410, 872, 928, 1.65), (462, 874, 915, 1.15), (490, 876, 902, .6)]
low = hull([(Y(a), Z(b), Z(t), w) for a, t, b, w in rows], c, under)
torso = {**low, **top}

AT = (0, Y(198), Z(853)); HR = (1.1, 1.1, .97)
PATCHES = [((.38, .75, .6), .21), ((0, .42, .9), .21), ((.62, .25, .75), .2), ((.33, -.25, .92), .22), ((.82, -.42, .5), .22), ((.9, -.55, 0), .2)]
def face(x, y, z):
    d = Vector((abs(x) / HR[0], (y - AT[1]) / HR[1], (z - AT[2]) / HR[2])).normalized()
    return "MintDeep" if any((d - Vector(p).normalized()).length < r for p, r in PATCHES) else "Mint"
head = {**tube([(0, Y(225), Z(862), .7), (0, Y(262), Z(878), .65)], c, "Mint"), **ball(AT, HR, c, face, power=2.7)}
low, high = [math.floor((Z(872) + q) / c) for q in (-.22, .22)]; tip = max(b[1] for b in head if low <= b[2] <= high)
for i in range(-3, 3):                   # a flat muzzle, so the mouth lies on the skin
    for k in range(low, high + 1):
        for j in range(tip - 3, tip + 1): head.setdefault((i, j, k), "Mint")
m.part("Head", (0, Y(235), Z(870))); m.part("Torso", (0, MID, 0))
eyes(m, "Head", head, c, at=(.95, Y(188), Z(845)), out=(.86, .5, .06), size=.95)
for plate, *_ in m.parts["Head"][1][-2:]:  # only the front of each eye is white: its thick edge looks like skin
    for b in plate: plate[b] = plate[b] if b[2] == 0 else "Mint"
mouth(m, "Head", head, c, z=Z(872), pattern=["X......X", "XXXXXXXX", ".XTTTTX.", "..XXXX.."], colors={"T": "Tongue"}, size=.11)
m.grid("Head", head, s); m.grid("Torso", torso, s)

e = .15
def scales(a, b):                        # rows of darker scales with yellow lines between them
    i, j = math.floor(a / e), math.floor(b / e) + 7; p, q = (i + 3 * (j // 5 % 2)) % 5, j % 5
    return "Amber" if p < 4 and q < 4 and not (p in (0, 3) and q in (0, 3)) else "Yellow"
front = flat([(-.3, -.45), (-.3, .4), (.4, .75), (1.1, .85), (1.8, .7), (2.4, .35), (2.85, -.1), (2.95, -.4), (2.7, -.6), (2.1, -.62), (1.4, -.65), (.6, -.65)], e, scales)
both_sides(m, "Flipper", (1.3, Y(292), Z(898)), front, (e, e, .17), frame((1.28, Y(292), Z(898)), (1.9, -1.25, -1.3), (.2, 1, 0)))
back = flat([(-.3, -.3), (-.3, .3), (.4, .5), (1, .48), (1.5, .2), (1.65, -.1), (1.4, -.4), (.8, -.5), (.3, -.45)], e, scales)
both_sides(m, "BackFlipper", (.85, Y(455), Z(904)), back, (e, e, .17), frame((.85, Y(455), Z(904)), (.75, -1, -.4), (1, .75, 0)))
m.part("Tail", (0, Y(488), Z(896))); m.grid("Tail", tube([(0, Y(478), Z(896), .42), (0, Y(532), Z(904), .2)], c, "Mint"), s)
