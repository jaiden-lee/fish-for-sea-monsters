"""Widow Kraken, a charcoal squid-kraken with a red hourglass and barbed arms. Sheet 05-The-Abyss-800m/43-45.png, row 3."""
# Arms, from the top pair down: (out, forward, up) in studs, for the right side: root, bend and tip. They fan out, so each one shows from the front and the side.
ARMS = [[(1.4, 2.5, -1.7), (4.4, 6.1, -.4), (6.1, 9.9, -1.4)], [(1.1, 2.6, -2.0), (3.8, 6.5, -2.4), (4.7, 10.5, -3.6)],
        [(.75, 2.6, -2.1), (2.6, 6.0, -3.6), (3.1, 9.7, -5.2)], [(.5, 2.3, -2.2), (1.2, 4.9, -5.0), (1.2, 8.5, -6.9)]]
def KIND(r):
    """It hangs level and drifts backward. The mantle sways softly, and long waves run down every arm, each a little after the one above it."""
    X, Y, Z = r["X"], r["Y"], r["Z"]; arms = []
    for i, path in enumerate(ARMS):
        for side, k, late in (("Right", 1, 0), ("Left", -1, .4)):
            arms.append(r["limb"](f"{side}Arm{i + 1}", "Head", Y, [(X, 3, 2.2, 0), (Z, (2.5, 2.5, 2, .8)[i] * k, (1.8, 1.8, 1.2, .5)[i] * k, 1.4)], bones=5, lag=.85, delay=i * .4 + late))
    return dict(spine=["Head", "Body", "Tail", "TailTip"], axis=X, wave=.45, turn=(1.5, 2, 9), lobes=None, seconds=3.0, bob=.22, roll=2, fins=arms)


m = StudModel("WidowKraken", [("Charcoal", "3A3350", True), ("CharcoalDeep", "2B263D", True), ("Purple", "4D3F72", True), ("PurpleLight", "66559A", True), ("Red", "FF1E48", True), ("Coral", "FF5A6E", True),
    ("Pink", "E8489F", True), ("Ink", "15101F", False), ("Glow", "FF1E48", False), ("White", "FFE9EC", False)], OUT)
c = 1.17; FRONT, LOW = 4.5, -2.4; T = Matrix.Translation; NAMES = {"c": "Charcoal", "d": "CharcoalDeep", "p": "Purple", "l": "PurpleLight", "r": "Red", "k": "Pink"}
m.part("Head", (0, .4, -.3)); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, -4.5, 0))

# a hood with a beak, a thin dark neck, then the mantle with two pink stripes and a pointed tip
body = slices([("00110", "l"), ("03333", "lllcd"), ("15553", "llpcd"), ("03330", "d"), ("03553", "c"), ("05553", "c"), ("05553", "c"), ("05553", "c"), ("03553", "c"), ("03330", "k"), ("00330", "c"), ("00330", "k")], NAMES)
body.update({b: "Red" for b in ((0, -2, 3), (1, -3, 3), (-1, -3, 3), (0, -1, 2))})
for i in (2, -2): body.update({(i, j, k): "Red" for j, k in ((-6, 3), (-7, 3), (-8, 3), (-7, 2), (-6, 1), (-7, 1), (-8, 1))})      # the hourglass, on both flanks
m.grid("Torso", body, (c, c, c), at_middle(c, FRONT, LOW)); m.grid("Tail", {(0, 0, 0): "Charcoal"}, (c, c, c), T((-c / 2, FRONT - 13 * c, LOW + 1.5 * c)))


def lump(part, name, at, size, turn=0):
    """One block with its middle at `at`, and its mirror image. turn: degrees it leans in, seen from the front."""
    size = Vector((size,) * 3)
    for g in (Matrix.Identity(4), MIRROR): m.grid(part, {(0, 0, 0): name}, size, g @ T(at) @ Matrix.Rotation(math.radians(turn), 4, "Y") @ T(-size / 2))


def bar(a, b, w, colors):
    """A straight square bar from a to b, one block per color."""
    a, b = Vector(a), Vector(b); d = b - a; f = frame(a, d, (0, 0, 1))
    return {(i, 0, 0): name for i, name in enumerate(colors)}, (d.length / len(colors), w, w), f @ T((0, -w / 2, -w / 2))


lump("Head", "Ink", (1.6, 2.6, -.6), 1.5); lump("Head", "Glow", (1.95, 2.95, -.6), 1.0); lump("Head", "White", (2.25, 3.25, -.45), .45)

# arms: dark, thinner toward a red tip, with a red barb on the bend. Every other arm is lighter, so they stay apart
for n, (root, bend, tip) in enumerate([Vector(p) for p in arm] for arm in ARMS):
    a = "Purple" if n % 2 else "PurpleLight"; b = "Charcoal" if n % 2 else "Purple"; name = f"Arm{n + 1}"
    thick = bar(root, bend + (bend - root).normalized() * .3, 1.05, [a, b, a, a]); both_sides(m, name, root, *thick)
    thin = bar(bend, tip, .8, ["Coral", a, "Red"]); barb = {(0, 0, 0): "Red"}, (.65,) * 3, thick[2] @ T(((bend - root).length - 1.0, .85, .2))
    for cells, size, f in (thin, barb): m.grid("Right" + name, cells, size, f); m.grid("Left" + name, cells, size, MIRROR @ f)
