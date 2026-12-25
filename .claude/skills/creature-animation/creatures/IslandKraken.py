"""Island Kraken, a slate octopus that carries a mossy island with rocks and pine trees. Sheet 08-Unknown-5000m/67-69.png, row 3."""
# The arms, front to back, for the right side: tentacle number, direction in degrees (0 is right, 90 is forward), then its partner on the left.
ARMS = ((1, 61, 4), (2, 21, 3), (8, -19, 5), (7, -59, 6))


def KIND(r):
    """A slow, heavy Kraken. Every arm lifts and sways in line with the way it points, and one long wave runs around the ring,
    so neighbors always move almost together and never cross."""
    Z, fins = r["Z"], []
    for n, a, other in ARMS:
        for i, turn in ((n, a), (other, 180 - a)):
            d = Vector((math.cos(math.radians(turn)), math.sin(math.radians(turn)), 0)); late = math.radians(turn)
            fins.append(r["limb"](f"Tentacle{i}", "Body", d, [(d.cross(Z), 3, 3, late), (Z, 3, 1.5, late + 1.5)], bones=4, lag=.75))
    return dict(spine=["Head", "Body"], wave=.5, turn=(2, 1.5, 1.5), lobes=None, seconds=3.8, bob=.3, roll=1.5, fins=fins)


m = StudModel("IslandKraken", [("Slate", "6B7092", True), ("SlateDeep", "50546F", True), ("SlateLight", "868BAC", True), ("Moss", "86B81C", True), ("MossDeep", "648F1C", True), ("MossLight", "A5D42C", True),
    ("Rock", "786862", True), ("RockLight", "9C8C86", True), ("Snow", "DDD2CC", True), ("Pine", "257A4B", True), ("PineDeep", "185A3B", True), ("Cream", "FEEAC8", False), ("Dark", "3B1D14", False), ("Eye", "FFDC22", False)], OUT)
NAMES = {"s": "Slate", "d": "SlateDeep", "l": "SlateLight", "m": "Moss", "r": "Rock", "w": "Snow", "g": "MossLight", "c": "Cream"}

# ---- the head with the island on its back, all in one. Layers from the snowy peak down
c = 3.6; NOSE, LOW = 9.6, 3.6
body = slices([("0005531", "wrllssd"), ("0005553", "wrggssd"), ("0005555", "wrmmsdd"), ("0037755", "wrrmrdd"), ("1137753", "wrrmrrd"), ("0037750", "wrrmrrd"), ("0005530", "wrmmrrd")], NAMES)
for row in (3, 5): del body[-3, -1 - row, 2], body[3, -1 - row, 2]                 # moss hangs down in drips
for row in (2, 4, 6):
    for i in (-3, -2, 2, 3):
        if (i, -1 - row, 2) in body and (row != 4 or abs(i) == 3): body[i, -1 - row, 2] = "MossDeep"
for k in (0, 1, 2): body[0, 0, k] = "SlateLight" if k else "Slate"                 # the long stone beak
for i in (-2, 2): body[i, -1, 2] = "Dark"
m.part("Head", (0, 1, 11)); m.grid("Head", body, (c, c, c), at_middle(c, NOSE, LOW))
def lone(part, place, size, color, turn=None, both=True):
    """One block with its middle at `place`, on both sides."""
    f = Matrix.Translation(place) @ (turn or Matrix.Identity(4)) @ Matrix.Translation([-v / 2 for v in size])
    for g in (f, MIRROR @ f) if both else (f,): m.grid(part, {(0, 0, 0): color}, size, g)
turn = lambda degrees, axis: Matrix.Rotation(math.radians(degrees), 4, axis)
lone("Head", (2.05 * c, NOSE - 1.4, LOW + 2.45 * c), (4, 3.4, 1.9), "Eye", turn(-20, "Y"))
lone("Head", (1.7 * c, NOSE - 1.2, LOW + 3.25 * c), (8, 4.4, 2.6), "SlateLight", turn(-20, "Y"))

# ---- pine trees and boulders
for x, y, z, t in ((6.6, 2.6, 4, 1), (9.6, -8.4, 4, 1.25), (6.4, -13.8, 4, .9)):
    z = LOW + z * c
    lone("Head", (x, y, z + 1.4 * t), (3.4 * t, 3.4 * t, 3 * t), "PineDeep"); lone("Head", (x, y, z + 3.9 * t), (2 * t, 2 * t, 2.4 * t), "Pine")

# ---- eight long arms. Each is drawn flat, then tilted so its curl shows from the side and from the top
e = 4.4; arm = drawn_flat(["....l", "....s", "smsds"], NAMES)
for n, a, other in ARMS:
    r, lean, k, mid = {1: (6, .45, 1, 0), 2: (5, .5, 1, 0), 8: (5, .5, -1, -3), 7: (5, .5, -1, -6)}[n]
    a = math.radians(a); d = Vector((math.cos(a), math.sin(a), 0)); at = Vector((d.x * r, d.y * r + mid, 5)); way = Vector((-d.y, d.x, 0)) * k
    f = frame(at, d + Vector((0, 0, -.12)), Vector((0, 0, 1)) + way * lean) @ Matrix.Translation((-1.4, e / 2, -e / 2))
    for name, g, x in ((n, f, 1), (other, MIRROR @ f, -1)):
        m.part(f"Tentacle{name}", (at.x * x, at.y, at.z)); m.grid(f"Tentacle{name}", arm, (e, e, e), g)
        m.grid(f"Tentacle{name}", {(0, 0, 0): "Cream"}, (1, 7.4, 2.8), g @ Matrix.Translation((4 * e - .6, .6, e / 2 - 1.4)))      # suckers inside the curl

# ---- the whole model a little smaller, to stay within 45 studs
SMALL = .705
for name, (pivot, grids) in m.parts.items():
    m.parts[name] = (pivot * SMALL, [(cells, scale * SMALL, Matrix.Translation(f.translation * SMALL) @ f.to_3x3().to_4x4()) for cells, scale, f in grids])
