"""Velvet, a vampire squid with a webbed cloak and two ear fins. Sheet 04-Midnight-Zone-400m/28-30.png, row 3."""
def clap(x): return .5 - .5 * math.cos(x + .5 * (1 - math.cos(x)))        # 0 open as modeled, 1 closed: it closes a little faster than it opens


def KIND(r):
    """Vampire squid. Cloak: one part with 8 arms and the web between them, origin where the arms meet. RightEar and LeftEar: long fins, origin at the root."""
    X, Y, Z = r["X"], r["Y"], r["Z"]
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=2.6, bob=.12, roll=2, rise=(.35, 1.2, clap),
        fins=[*r["ring"]("Cloak", "Body", AXIS, Z, 38, 8, [(9, 0, clap), (7, .6, clap), (12, 1.3, clap)]),
              *r["pair"](r["limb"], "Ear", "Body", X, [(Y, 15, 7, .3), (Z, 7, 4, 1.3)], bones=3, lag=.75)])


m = StudModel("Velvet", [("Crimson", "D61550", True), ("CrimsonDeep", "A90F45", True), ("Rose", "F23A74", True), ("Plum", "6E1650", True), ("PlumDeep", "4F0D3B", True), ("Aqua", "4FE3FB", True),
    ("Blue", "1A46E0", False), ("White", "FFFFFF", False)], OUT)
c = 1.2; NOSE = 5.5; LOW = -1.7; N = {"c": "Crimson", "d": "CrimsonDeep", "r": "Rose", "a": "Aqua"}
box = lambda part, color, size, at: m.grid(part, {(0, 0, 0): color}, size, Matrix.Translation(Vector(at) - Vector(size) / 2))
m.part("Head", (0, 1.4, 0)); m.part("Torso", (0, 0, 0))
body = slices([("030", "c"), ("333", "rcd"), ("333", "rcd"), ("333", "rcd"), ("333", "ccd"), ("333", "ccd"), ("030", "c")], N)
for j in (-2, -4, -6): body[0, j, 2] = "Aqua"
m.grid("Torso", body, (c, c, c), at_middle(c, NOSE, LOW))
for x in (1, -1):                        # big round eyes that bulge out of the sides
    box("Head", "Blue", (1.5, 1.9, 1.9), (x * 2.05, 3.55, .2)); box("Head", "White", (.6, .6, .6), (x * 2.56, 4.27, .75))

# cloak: half an umbrella that opens back and down. Straight arms, with a flat web between each two
AT = Vector((0, .55, .07)); TILT = math.radians(-43); AXIS = Vector((0, -math.cos(TILT), math.sin(TILT))); UP = (Z_UP - AXIS * AXIS.z).normalized(); X_OUT = Vector((1, 0, 0))
def reach(turn): turn = min(turn, 360 - turn); return 9.2 - 2.4 * max(0, turn / 90 - 1)
def arm_way(turn): q = math.radians(turn); a = 1 / math.hypot(math.cos(q) / 52, math.sin(q) / 37); a = math.radians(a); return (UP * math.cos(q) + X_OUT * math.sin(q)) * math.sin(a) + AXIS * math.cos(a)
m.part("Cloak", AT); w = .8
for n in range(8):
    turn = 45 * n; way = arm_way(turn); step = reach(turn) / 5
    m.grid("Cloak", {(q, 0, 0): "Crimson" if q < 2 else "Rose" for q in range(5)}, (step, w, w), frame(AT, way, AXIS) @ Matrix.Translation((.3, -w / 2, -w / 2)))
    a, b = arm_way(turn), arm_way(turn + 45); mid = (a + b).normalized(); long = reach(turn + 22.5) * .8 / 4; wide = 1.0
    web = {(1, 0, 0): "PlumDeep", **{(q, i, 0): "Aqua" if (q, i) == (3, 0) else "Plum" for q in (2, 3) for i in (-1, 0, 1)}}
    f = Matrix((mid, (b - a).normalized(), mid.cross((b - a).normalized()))).transposed().to_4x4(); f.translation = AT
    m.grid("Cloak", web, (long, wide, .36), f @ Matrix.Translation((.2, -wide / 2, -.18)))

# ears: leaves with a bright rim and glowing dashes
e = .98; root = (1.3, 1.17, 1.4); along = Vector((.52, -.62, .6)).normalized(); face = Vector((.57, .64, .26))
both_sides(m, "Ear", root, drawn_flat(["..rrr.", "ddadar", ".rrrr."], N), (e, e, .5), frame(root, along, face.cross(along)) @ Matrix.Translation((-.3, -e / 2, -.25)))
