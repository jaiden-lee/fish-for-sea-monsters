"""Peach Snap, a pink and peach scallop holding a pearl. Sheet 01-Coral-Reef-0m/01-03.png, row 3."""
KIND = "Clam"
m = StudModel("PeachSnap", [("Pink", "FF5C9C", True), ("PinkDeep", "E8407F", True), ("PinkLight", "FF7DB2", True), ("Peach", "FFB892", True), ("PeachDeep", "F59F78", True),
    ("Lip", "FFD9B0", True), ("Rose", "D9696B", True), ("RoseDeep", "C4545F", True), ("Flesh", "FFE9C6", True), ("FleshDeep", "F5D3A2", True),
    ("Pearl", "DFD2F6", True), ("PearlBlue", "DAE4FF", True), ("PearlDeep", "BFB0E6", True), ("White", "FFFFFF", False)], OUT)
c = .22; s = (c, c, c); R = 3.0; BACK = -3.0; RIBS = 7; FAN = math.radians(64)     # disc radius, hinge position, ribs and half the fan angle

def rib(x, y, low):
    """Which rib a spot is on, and how far from its middle: 0 on the ridge, 1 in the groove. The lid's ribs fan out from the hinge, the bottom shell's from its middle."""
    a = math.atan2(x, y + .9) / math.radians(30) if low else math.atan2(x, y - BACK + .35) / FAN * RIBS / 2; n = round(a); return n, min(1, abs(a - n) * 2)
def edge(x, y, low):
    """1 at the scalloped rim, 0 in the middle of the shell."""
    n, g = rib(x, y, low); d = math.hypot(x, y); back = max(0, -y / R) ** 2; r = R * (1.08 - .2 * g * g)
    return max(d / r, abs(x) / (.45 + .78 * (y - BACK)) if y < 0 else 0)
def dome(x, y, high, low):
    e = edge(x, y, low); n, g = rib(x, y, low)
    return high * (1 - e ** 2) ** (.42 if low else .62) * (1 - .24 * g * g) if e < 1 else -1
NEAR = [(a, b, d) for a in (-1, 0, 1) for b in (-1, 0, 1) for d in (-1, 0, 1)]
def shell(low, high, outside, inside, lip, band):
    """A bowl two blocks thick, with its rim at z = 0 and its back pointing up. band: rim height in blocks on a ridge and in a groove."""
    full = set(solid(lambda x, y, z: z < dome(x, y, high, low), (-3.4, BACK - .2, 0), (3.4, 3.4, high + .2), c, "Pink")); hollow = full
    for _ in range(2): hollow = {b for b in hollow if all(b[2] + d < 0 or (b[0] + p, b[1] + q, b[2] + d) in hollow for p, q, d in NEAR)}
    cells = {}
    for i, j, k in full - hollow:
        x, y = (i + .5) * c, (j + .5) * c; n, g = rib(x, y, low); bare = any(b[2] >= 0 and b not in full for b in ((i + p, j + q, k + d) for p, q, d in NEAR if abs(p) + abs(q) + abs(d) == 1))
        cells[i, j, k] = lip if k < band[g > .6] and (bare or k == 0 and not any((i + p, j + q, 0) in hollow for p, q, _ in NEAR)) else outside(n, g, edge(x, y, low)) if bare else inside(n, g)
    return cells, hollow

m.part("Torso", (0, 0, 0)); m.part("TopShell", (0, BACK, 0)); m.part("Pearl", (0, .1, -.6))
bottom, room = shell(True, 1.85, lambda n, g, e: "PinkDeep" if g > .66 else "Pink", lambda n, g: "PeachDeep" if g > .7 else "Peach", "Lip", (2, 1))
bottom = {(i, j, -1 - k): v for (i, j, k), v in bottom.items()}
hinge_block = solid(lambda x, y, z: (abs(x) / .95) ** 6 + (abs(z) / .5) ** 6 + (abs(y - BACK + .05) / .5) ** 6 < 1, (-1, BACK - .6, -1), (1, BACK + .5, 1), c, "PinkDeep")
flesh = {}
for x, y, r in [(1.45, .55, .68), (-1.45, .55, .68), (.68, 1.5, .62), (-.68, 1.5, .62), (1.25, -.9, .62), (-1.25, -.9, .62), (0, .1, 1.1)]:
    flesh.update(ball((x, y, -.62), (r, r, .72 if r < 1 else .3), c, lambda a, b, d: "Flesh" if d > -.15 else "FleshDeep"))
flesh = {b: v for b, v in flesh.items() if b[2] >= 0 or (b[0], b[1], -1 - b[2]) in room}       # keep it inside the shell
m.grid("Torso", {**hinge_block, **flesh, **bottom}, s)

def lid(n, g, e):
    if g > .8: return "PinkDeep"
    if e > .78: return "Pink"
    return "Peach" if n % 2 else "PinkLight"
top, _ = shell(False, 2.6, lid, lambda n, g: "RoseDeep" if g > .7 else "Rose", "Peach", (3, 1))
OPEN = math.radians(32)
m.grid("TopShell", top, s, Matrix.Translation((0, BACK, .1)) @ Matrix.Rotation(OPEN, 4, "X") @ Matrix.Translation((0, -BACK, 0)))

p = .18                                   # finer blocks, so the pearl looks round
def shine(x, y, z):
    x, y, z = x / 1.15, (y - .1) / 1.15, (z - .5) / 1.15
    if y > 0 and (abs(x + .4) < .24 and abs(z - .5) < .17 or abs(x + .62) < .1 and abs(z - .18) < .09): return "White"
    return "PearlDeep" if z < -.35 else "PearlBlue" if z - x * .4 > .62 else "Pearl"
m.grid("Pearl", ball((0, .1, .5), 1.15, p, shine), (p, p, p))
