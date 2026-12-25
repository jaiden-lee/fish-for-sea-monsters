"""Velvet, a vampire squid with a webbed cloak and two ear fins. Sheet 04-Midnight-Zone-400m/28-30.png, row 3."""
def clap(x): return .5 - .5 * math.cos(x + .5 * (1 - math.cos(x)))        # 0 open as modeled, 1 closed: it closes a little faster than it opens


def KIND(r):
    """Vampire squid. Cloak: one part with 8 arms and the web between them, origin where the arms meet. RightEar and LeftEar: long fins, origin at the root."""
    X, Y, Z = r["X"], r["Y"], r["Z"]
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=2.6, bob=.12, roll=2, rise=(.35, 1.2, clap),
        fins=[*r["ring"]("Cloak", "Body", AXIS, Z, 38, 8, [(9, 0, clap), (7, .6, clap), (12, 1.3, clap)]),
              *r["pair"](r["limb"], "Ear", "Body", X, [(Y, 15, 7, .3), (Z, 7, 4, 1.3)], bones=3, lag=.75)])


m = StudModel("Velvet", [("Crimson", "D61550", True), ("CrimsonDeep", "A90F45", True), ("Rose", "F23A74", True), ("Plum", "6E1650", True), ("PlumDeep", "4F0D3B", True), ("Aqua", "4FE3FB", True),
    ("Blue", "1A46E0", False), ("BlueLight", "3F78FF", False), ("Navy", "14183A", False), ("White", "FFFFFF", False)], OUT)
c = .4; s = (c, c, c); S = 27.4
Y = lambda px: (300 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (868 - py) / S

# body: an egg that ends in a point over the cloak
rows = [(150, 854, 878, .6), (160, 846, 886, .75), (168, 832, 898, 1.25), (190, 818, 908, 1.7), (225, 810, 912, 1.9), (262, 812, 910, 1.8), (300, 822, 902, 1.55), (335, 836, 890, 1.1), (372, 846, 874, .5)]
def skin(x, y, z):
    j = math.floor((Y(212) - y) / c)
    if abs(x) < c and z > .3 and 0 <= j < 13 and j % 3 < 1: return "Aqua"
    return "CrimsonDeep" if z < -.75 else "Rose" if z > 1.4 and y > Y(262) else "Crimson"
body = hull([(Y(a), Z(b), Z(t), w) for a, t, b, w in rows], c, skin, power=2.2)
head = {b: v for b, v in body.items() if (b[1] + .5) * c > Y(262)}; torso = {b: v for b, v in body.items() if b not in head}
m.part("Head", (0, Y(262), 0)); m.part("Torso", (0, Y(300), 0))
GLOBE = [". . N N N . .", ". N B B B N .", "N B W W L B N", "N B W W L B N", "N B B B B B N", "N B B B B B N", "N B B B B B N", ". N B B B N .", ". . N N N . ."]
globe = ball((1.4, Y(214), Z(862)), 1.0, c, "Crimson"); head.update({**globe, **mirrored(globe)})      # eyes bulge out
eyes(m, "Head", head, c, at=(1.75, Y(212), Z(862)), out=(.84, .54, .05), size=2.0, pattern=GLOBE, colors={"N": "Navy", "B": "Blue", "L": "BlueLight", "W": "White"}, skin="Blue")
m.grid("Head", head, s); m.grid("Torso", torso, s)

# cloak: half an umbrella that opens back and down. Long arms on top, short ones under the head
AT = Vector((0, Y(285), Z(866))); TILT = math.radians(-43); AXIS = Vector((0, -math.cos(TILT), math.sin(TILT))); UP = (Z_UP - AXIS * AXIS.z).normalized(); X_OUT = Vector((1, 0, 0))
def reach(turn): return 9.4 - 2.6 * max(0, turn / 90 - 1)                 # turn: degrees around the cloak, 0 is on top
def slant(turn, u): q = math.radians(turn); return 1 / math.hypot(math.cos(q) / 52, math.sin(q) / 37) + 6 - 9 * u      # degrees from the axis. Taller than it is wide
def cloak(x, y, z):
    rel = Vector((x, y, z)) - AT; far = rel.length
    if far < .8: return None
    a, b, h = abs(x), rel.dot(UP), rel.dot(AXIS); wide = math.hypot(a, b); turn = math.degrees(math.atan2(a, b)); t = (turn / 45) % 1; near = min(t, 1 - t)
    long = reach(turn); u = far / long; open_ = slant(turn, u)
    off = far * math.radians(math.degrees(math.atan2(wide, h)) - open_); side = near * math.radians(45) * wide
    if side < .42 - .14 * u and abs(off) < .42 and u < 1: return "Rose" if off > 0 and u > .25 else "Crimson"
    if u > .96 - .22 * math.sin(math.pi * t) ** .7 or abs(off) > .27: return None
    return "PlumDeep" if u < .4 else "Plum"
m.part("Cloak", AT); m.grid("Cloak", solid(lambda *p: True, (-8, Y(570), Z(1040)), (8, Y(230), Z(780)), c, cloak), s)
for turn in (22.5, 67.5, 112.5, 157.5):  # two glowing spots on each web, lying flat on it and showing on both sides
    for far, size, n in ((.67 * reach(turn), .4, 1), (.67 * reach(turn) - 1.6, .5, 0)):
        point = lambda q: AT + ((UP * math.cos(math.radians(turn)) + X_OUT * math.sin(math.radians(turn))) * math.sin(math.radians(slant(turn, q / reach(turn)))) + AXIS * math.cos(math.radians(slant(turn, q / reach(turn))))) * q
        along = point(far + .1) - point(far); f = frame(point(far), along, AXIS.cross(along)); cells = {(i, j, k): "Aqua" for i in range(-1, n + 1) for j in range(-1, 1) for k in (-1, 0)}
        size = size if n else size / 2 * 1.2; f = f @ Matrix.Translation((-size / 2 * n, 0, 0))
        for side in (Matrix.Identity(4), MIRROR): m.grid("Cloak", cells, (size, size, .6), side @ f)

# ears: leaves with a bright rim and three glowing dashes
e = .36
LEAF = [(-.4, -.5), (-.4, .5), (.6, 1.1), (1.7, 1.6), (2.9, 1.65), (4.1, 1.25), (5.2, .5), (6.0, -.35), (5.0, -.8), (3.8, -1.2), (2.6, -1.4), (1.4, -1.25), (.4, -.8)]
def leaf(a, b):
    if any(abs(a - q) < .36 and abs(b - .1) < w for q, w in ((1.45, .6), (2.9, .6), (4.3, .4))) : return "Aqua"
    if not all(in_polygon((a + p, b + q), LEAF) for p, q in ((e, 0), (-e, 0), (0, e), (0, -e))) and a > .4: return "Rose"
    return "CrimsonDeep"
root = (1.15, Y(268), Z(828)); along = Vector((.52, -.62, .6)).normalized(); face = Vector((.57, .64, .26)); up = face.cross(along)
both_sides(m, "Ear", root, flat(LEAF, e, leaf), (e, e, .26), frame(root, along, up))
