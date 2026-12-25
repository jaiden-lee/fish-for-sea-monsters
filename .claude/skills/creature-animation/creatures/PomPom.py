"""Pom Pom, a plump red starfish with orange bumps, lying flat with a smile on the dome. Sheet 01-Coral-Reef-0m/04-06.png, row 3."""
KIND = "Star"
m = StudModel("PomPom", [("Red", "E8323A", True), ("Orange", "F98A12", True), ("Amber", "FEB010", True), ("Peach", "FECC9A", True),
    ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Tongue", "FF6F8E", False)], OUT)
c = .2; s = (c, c, c); R = 3.8
DIRS = [(-math.sin(math.tau * k / 5), math.cos(math.tau * k / 5)) for k in range(5)]      # Arm1 points forward, then counterclockwise
def on_arm(x, y):                                                         # the nearest arm, how far along it, how far to its side
    k = max(range(5), key=lambda k: x * DIRS[k][0] + y * DIRS[k][1]); a, b = DIRS[k]; return k, x * a + y * b, x * b - y * a
def height(x, y):                                                         # top of the arms: round in cross-section, and rising toward the middle
    k, d, p = on_arm(x, y); end = R - .72; t = min(d, end) / end; w = 1.46 - .7 * t; r = math.hypot(p, max(0, d - end)) / w
    tall = 1.1 + .75 * (1 - t) ** 1.3
    if k == 0 and d > 1.1: tall = min(tall, 1.15)                         # the front arm stays low, so the smile shows
    return tall * (1 - r ** 3) ** .5 if r < 1 else 0
BIG, MID, SMALL = [".XX.", "XXXX", "XXXX", ".XX."], ["XXX"] * 3, ["XX", "XX"]
bumps = {}                                                                # blocks that rise by one, in small stepped discs
def bump(x, y, shape):
    n = len(shape); i0, j0 = round(x / c - n / 2), round(y / c - n / 2)
    bumps.update({(i0 + a, j0 + b): 1 for a in range(n) for b in range(n) if shape[b][a] == "X"})
for k, (a, b) in enumerate(DIRS):
    for d, shape in ((1.65, BIG), (2.65, MID), (3.35, SMALL)) if k else ((2.1, MID), (2.8, SMALL), (3.4, SMALL)): bump(a * d, b * d, shape)
bump(0, 0, [".XXXX."] + ["XXXXXX"] * 4 + [".XXXX."])
def dome(x, y): q = (abs(x) / 1.65) ** 2.4 + (abs(y) / 1.6) ** 2.4; return 2.65 * (1 - q) ** (1 / 2.4) if q < 1 else 0
star, face = {}, {}; n = math.ceil(R / c) + 1; at = lambda i, j: ((i + .5) * c, (j + .5) * c)
tops = {(i, j): max(height(*at(i, j)), dome(*at(i, j))) for i in range(-n, n) for j in range(-n, n)}; tops = {b: t for b, t in tops.items() if t >= .4}
for _ in range(2): tops = {b: t for b, t in tops.items() if sum((b[0] + a, b[1] + e) in tops for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1))) > 1}
for (i, j), top in tops.items():
    x, y = at(i, j); spot = (i, j) in bumps; levels = max(3, round(top / c)) + spot
    inner = all((i + a, j + e) in tops for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    for k in range(0 if inner else 1, levels):                            # the underside steps in by one block
        name = "Peach" if k < 2 else "Red"
        if spot and k >= levels - 2: name = "Amber" if k == levels - 1 else "Orange"
        (face if dome(x, y) and y > -.3 and (k + .5) * c > height(x, y) - .3 else star)[i, j, k] = name
for q in (1.5, 2.5, 3.5):                                                 # small bumps on the dome's sides, between the arms
    x, y = -math.sin(math.tau * q / 5) * 1.15, math.cos(math.tau * q / 5) * 1.15
    for b, v in ball((x, y, dome(x, y) - .05), .27, c, "Amber").items():
        if b not in face: star[b] = v
m.part("Head", (0, 0, 1.6)); m.part("Torso", (0, 0, 1.0))
eyes(m, "Head", face, c, at=(.82, 1.3, 2.08), out=(.32, .92, .22), size=.95)
mouth(m, "Head", face, c, z=1.6, pattern=["X......X", "XXXXXXXX", ".XXTTXX.", "..XXXX.."], colors={"T": "Tongue"})
START = 1.15                                                              # where the arms begin to move
arms = [{} for _ in DIRS]; torso = {}
for (i, j, k), v in star.items():
    a, d, _ = on_arm((i + .5) * c, (j + .5) * c); (arms[a] if d > START else torso)[i, j, k] = v
m.grid("Head", face, s); m.grid("Torso", torso, s)
for k, (a, b) in enumerate(DIRS): m.part(f"Arm{k + 1}", (a * START, b * START, .7)); m.grid(f"Arm{k + 1}", arms[k], s)
