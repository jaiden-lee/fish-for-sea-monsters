"""Bellows, a giant lava clam with fangs and a glowing belly. Sheet 06-Volcanic-Trench-1500m/46-48.png, row 2."""


def KIND(r):
    """Clam, but the lid closes less, so the long teeth pass between each other. The lava inside heaves a little."""
    X, Y, Z, hinge = r["X"], r["Y"], r["Z"], r["hinge"]
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=2.4, bob=.2, roll=2,
        fins=[hinge("TopShell", "Body", Y, [(X, CLOSE, 0, r["clap"])]), hinge("Pearl", "Body", Z, [(X, 2, .6), (Y, 2, 1.8)])])


CLOSE = 9                                # degrees
m = StudModel("Bellows", [("Rock", "4B3850", True), ("RockDeep", "382A3C", True), ("Lip", "644A6B", True), ("Lava", "FF4F0C", True), ("LavaLight", "FF8412", True),
    ("Yellow", "FFC41C", True), ("Maw", "8C1A08", True), ("Tooth", "FDDBA5", False), ("ToothLight", "FFF0D2", False)], OUT)
c = 2.1; FRONT, HINGE, OPEN = 10.6, -10.7, 9             # OPEN: how far each half is tilted, in degrees
NAMES = {"r": "Rock", "d": "RockDeep", "p": "Lip", "m": "Maw"}
m.part("Torso", (0, 0, 0)); m.part("TopShell", (0, HINGE, 0)); m.part("Pearl", (0, 0, -2.6))
def tilt(side): return Matrix.Translation((0, HINGE, 0)) @ Matrix.Rotation(math.radians(side * OPEN), 4, "X") @ Matrix.Translation((0, -HINGE, 0))


def shell(rows, cracks):
    """One half, facing up: a lip all around, a dark red roof inside, and lava cracks painted on the blocks you see from above."""
    cells = slices(rows, NAMES); top = {}
    for i, j, k in cells: top[i, j] = max(k, top.get((i, j), 0))
    for (i, j), k in top.items():
        edge = any((i + a, j + b) not in top for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if not edge: cells[i, j, 0] = "Maw"
        if (abs(i), -j) in cracks: cells[i, j, k] = cracks[abs(i), -j]
    return cells
O, L = "LavaLight", "Lava"      # on the lid and the bowl a crack zigzags along each side, and one runs along the middle
lid = shell([("0003", "rrrp"), ("0035", "rrrp"), ("0157", "drrp"), ("1357", "drrp"), ("0357", "rrrp"), ("1357", "drrp"), ("0355", "rrrp"), ("0135", "rrrp"), ("0033", "rrrp"), ("0011", "rrpp")],
    {(0, 2): O, (0, 3): O, (0, 8): O, (0, 9): O, (2, 3): L, (2, 4): L, (1, 5): L, (1, 6): L, (2, 7): L})
bowl = shell([("003", "rrp"), ("035", "rrp"), ("057", "rrp"), ("157", "drp"), ("157", "drp"), ("157", "drp"), ("055", "rrp"), ("035", "rrp"), ("013", "rrp"), ("001", "rpp")],
    {(0, 2): L, (0, 3): L, (2, 3): L, (2, 4): L, (1, 5): L, (1, 6): L, (2, 7): L, (0, 8): L, (0, 9): L})
m.grid("TopShell", lid, (c, c, 1.85), tilt(1) @ at_middle(c, FRONT, .05))
m.grid("Torso", {(i, j, -1 - k): v for (i, j, k), v in bowl.items()}, (c, c, 1.85), tilt(-1) @ at_middle(c, FRONT, -.05))
m.grid("Torso", {(0, 0, 0): "Lip"}, (1.7, 1.7, 1.7), Matrix.Translation((-.85, HINGE - .5, -.85)))      # the hinge

# lava inside: a bright double lump on a glowing bed
lava = {(i, j, 0): "Lava" for i in (-1, 0, 1) for j in range(-7, -3)}; lava.update({(i, j, 1): "LavaLight" if j == -6 else "Yellow" for i in (-1, 1) for j in (-5, -6)}); lava.update({(i, -4, 0): "LavaLight" for i in (-1, 0, 1)})
m.grid("Pearl", lava, (c * 1.25, c, c * .7), tilt(-1) @ Matrix.Translation((-c * .625, FRONT, -.2)))

# teeth: a big block and a small tip. The lower ones sit between the upper ones
def tooth(part, side, x, y, w, long):
    for k in (1, -1) if x else (1,):
        for size, a, b in ((w, -.15, .55), (w * .52, .55, 1)):
            a, b = a * long, b * long; m.grid(part, {(0, 0, 0): "Tooth" if side > 0 else "ToothLight"}, (size, size, b - a), tilt(side) @ Matrix.Translation((k * x * c - size / 2, FRONT - y * c - size / 2, -b if side > 0 else a)))
for x, y, w, long in ((0, .5, 1.6, 2.6), (1.12, .9, 1.45, 2.4), (2.15, 1.7, 1.35, 2.1), (3.02, 3.1, 1.25, 1.8)): tooth("TopShell", 1, x, y, w, long)
for x, y, w, long in ((.58, .5, 1.5, 2.4), (1.7, 1.4, 1.4, 2.2), (2.8, 2.5, 1.3, 1.9)): tooth("Torso", -1, x, y, w, long)
