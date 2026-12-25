"""Shroud, a blue ghostly cuttlefish with a flowing skirt and curled arms. Sheet 04-Midnight-Zone-400m/31-33.png, row 3."""
# The body glides. A wave runs through the skirt from front to back, and the arms sway one after the other.
KIND = lambda r: dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=2.4, bob=.1, roll=1.5,
    fins=[r["ripple"]("RightSkirt", "Body", Vector((.7, 0, -.7)), (14, 18, 21, 22, 22), lag=1.25, delay=0), r["ripple"]("LeftSkirt", "Body", Vector((-.7, 0, -.7)), (14, 18, 21, 22, 22), lag=1.25, delay=0),
          *(f for i in range(3) for f in r["pair"](r["limb"], f"Arm{i + 1}", "Head", (0, 1, 0), [(X_AXIS, 4, 3.5, 0), (Z_UP, 4, 2.5, 1.3)], bones=4, lag=.8, delay=i * 1.1))])
X_AXIS = Vector((1, 0, 0))
m = StudModel("Shroud", [("Blue", "3B55CC", True), ("BlueDeep", "2B41A6", True), ("BlueLight", "5480E8", True), ("Teal", "1FA3CC", True), ("TealLight", "25C9DE", True), ("Edge", "2DF5EC", True), ("Pale", "7DFBFB", True),
    ("Lilac", "9A74EE", True), ("LilacDeep", "6C50CC", True), ("LilacLight", "BC92F6", True), ("Ink", "0C1B38", False), ("Cyan", "3BE8F5", False), ("White", "F4FFFF", False)], OUT)
c = 1.05; NOSE = 5.0; LOW = -.75; N = {"b": "Blue", "d": "BlueDeep", "l": "BlueLight"}
box = lambda part, color, size, at: m.grid(part, {(0, 0, 0): color}, size, Matrix.Translation(Vector(at) - Vector(size) / 2))
m.part("Head", (0, 2.33, .29)); m.part("Torso", (0, 0, .58))

# a long mantle that narrows to a point, with one light stripe that runs along each shoulder to the tip
body = slices([("0555", "l"), ("0555", "l"), ("1555", "bbbd"), ("3555", "bbbd"), ("3555", "bbbd"), ("3555", "bbbd"), ("1355", "bbbd"), ("0353", "bbbd"), ("0333", "bbbd"), ("0130", "bbbd"), ("0010", "b")], N)
for i in (-2, 2): body.update({(i, j, k): "Ink" for j in (-1, -2) for k in (0, 1)}); body.update({(i, j, 2): "Pale" for j in (-3, -4, -5, -6)}); body.update({(i // 2, j, 2): "Pale" for j in (-7, -8, -9)}); body[i // 2, -10, 1] = "Pale"
m.grid("Torso", body, (c, c, c), at_middle(c, NOSE, LOW))
for x in (1, -1): box("Head", "Cyan", (1.0, 1.0, 1.5), (x * (2.5 * c - .44), NOSE - .44, LOW + c)); box("Head", "White", (.5, .5, .7), (x * (2.5 * c - .14), NOSE - .14, LOW + 1.25 * c))

# the skirt: two sloping sheets that meet behind the tip, so it runs all the way around. Its edge is wavy
s = 1.1; t = .46; skirt = {}
for i, (lo, hi) in enumerate([(2, 3), (2, 4), (2, 4), (2, 3), (2, 4), (1, 4), (0, 2), (0, 1), (0, 0)]):
    for j in range(lo, hi + 1): skirt[i, j, 0] = "Edge" if j == hi else "TealLight" if j == hi - 1 else "Teal"
both_sides(m, "Skirt", (1.9, -1.45, .1), skirt, (s, s, t), frame((0, 2.8, 1.12), (0, -1, 0), (.85, 0, -.53)) @ Matrix.Translation((0, 0, -t / 2)))

# six arms that reach forward and curl up at the tips: (start, degrees out, degrees down)
b = .82; long = .92
for n, (base, yaw, down) in enumerate((((1.9, 4.4, -.5), 52, 6), ((.6, 4.7, -.55), 9, 14), ((1.3, 4.5, -.6), 29, 24))):
    cells = {(0, y, z): "LilacDeep" if q < 2 else "Lilac" if q < 5 else "LilacLight" for q, (y, z) in enumerate([(0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (4, 1), (4, 2), (3, 2)])}
    both_sides(m, f"Arm{n + 1}", base, cells, (b, long, b), Matrix.Translation(base) @ Matrix.Rotation(math.radians(-yaw), 4, "Z") @ Matrix.Rotation(math.radians(-down), 4, "X") @ Matrix.Translation((-b / 2, -.3, -b / 2)))
