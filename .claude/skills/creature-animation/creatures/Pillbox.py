"""Pillbox, a lilac giant isopod with overlapping armor plates and glowing spots. Sheet 05-The-Abyss-800m/37-39.png, row 1."""
LEGS = [4.5, 3.0, 1.5, 0, -1.5, -3.0, -4.5]                       # studs along the body, front leg first


def KIND(r):
    """The plated back rolls slowly up and down. The legs step in a wave that runs from the back leg to the front leg, and each foot lifts while it reaches forward."""
    X, Y, Z = r["X"], r["Y"], r["Z"]; legs = []
    for side, k, late in (("Right", 1, 0), ("Left", -1, math.pi)):
        for i, y in enumerate(LEGS):
            n = f"{side}Leg{i + 1}"; p = (6 - i) * .9 + late; lift = lambda x: r["feather"](x + 2.9)      # 0 on the ground, 1 halfway through the reach
            legs.append(dict(part=n, shape="limb", facing=-Z, wave=math.sin, bones=[
                dict(name=n + "1", parent="Body" if y > .9 else "Spine1" if y > -1.8 else "Spine2", moves=[(X, 17, p), (Y, -13 * k, p, lift)]),
                dict(name=n + "2", parent=n + "1", moves=[(X, 9, p + .6), (Y, 12 * k, p + .3, lift)])]))
    return dict(spine=["Head", "Body", "Spine1", "Spine2", "Tail", "TailTip"], axis=X, wave=.8, turn=(2, 3, 9), lobes=None, seconds=1.5, bob=.08, roll=1.5,
        fins=[*legs, *r["pair"](r["limb"], "Feeler", "Head", Y, [(X, 4, 4, 1.0), (Z, 4, 3.5, 0)], bones=3, lag=.9)])


m = StudModel("Pillbox", [("Lilac", "C98CEC", True), ("LilacDeep", "B276D6", True), ("Rim", "F0CDFB", True), ("Shade", "8E55B0", True), ("Plum", "7C4096", True), ("PlumDeep", "5E2E78", True), ("Leg", "D9A6F2", True),
    ("Glow", "1FF3FA", True), ("GlowPale", "A9FEFE", True), ("Pink", "FEA4BC", True), ("Ink", "0B1030", False), ("Cyan", "18F0FA", False), ("Ice", "C9FFFF", False), ("Halo", "0C6C96", False)], OUT)
c = .3; s = (c, c, c)
# Studs. The side view of the sheet is 35 pixels per stud, with y = 0 at pixel 385 and the ground at pixel 380.
line = lambda pts, v: next((a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:]) if a[0] >= v >= b[0]), pts[0][1] if v > pts[0][0] else pts[-1][1])
smooth_step = lambda t: min(1, max(0, t)) ** 2 * (3 - 2 * min(1, max(0, t)))
# the plates: (back edge as a block number on the middle of the back, top, half width, bottom, how far it slants). Each keeps one shape along its length, so it stays clean.
PLATES = [(13, 5.7, 2.7, 0, 4), (7, 6.75, 3.15, 2.4, 4), (1, 7.2, 3.45, 2.4, 4), (-4, 7.2, 3.45, 2.4, 4), (-9, 6.6, 3.15, 2.4, 4), (-13, 5.7, 2.85, 2.4, 3), (-17, 4.8, 2.4, 2.4, 2), (-20, 3.9, 1.95, 2.1, 1)]
VISOR = [(6.3, 3.9, 1.1, 3.6), (5.8, 4.5, 1.7, 3.9), (4.9, 5.2, 2.3, 4.2), (4.2, 5.5, 2.6, 3.9), (3.6, 5.7, 2.7, 3.3), (2.6, 5.7, 2.75, 2.7)]
def plate(z, j):
    """Which plate a block is on and how far it is from the back edge. Plates slant back toward the feet."""
    return next(((n, j + slant(n, z) - q[0]) for n, q in enumerate(PLATES) if j + slant(n, z) >= q[0]), (None, 0))
def slant(n, z): return round(PLATES[n][4] * smooth_step((PLATES[n][1] - .3 - z) / (PLATES[n][1] - 3.6)))
def in_shell(x, y, z):
    n, p = plate(z, math.floor(y / c))
    if n is None or y > 6.3: return False
    if n == 0: top, w, low = (line([(q[0], q[k]) for q in VISOR], y) for k in (1, 2, 3))
    else: _, top, w, low, _ = PLATES[n]; d = c * (0 if p == 0 else 1 if n > 1 or p < 4 else 2); top, w = top - d, w - d
    return low < z and (abs(x) / w) ** 2.3 + (max(0, z - 2.4) / (top - 2.4)) ** 2.3 <= 1
def paint(x, y, z):
    n, p = plate(z, math.floor(y / c)); low = line([(q[0], q[3]) for q in VISOR], y) if n == 0 else PLATES[n][3]; size = PLATES[n - 1][0] - PLATES[n][0] if n else 99
    if n and p == 0 and z > low + c:                                     # behind the thin pale edge a plate is in shadow
        top, w = PLATES[n][1] - c * 1.2, PLATES[n][2] - c * 1.2
        if (abs(x) / w) ** 2.3 + (max(0, z - 2.4) / (top - 2.4)) ** 2.3 <= 1: return "LilacDeep"
    return "Rim" if p == 0 or p == 1 and n == 0 or z < low + c else "Shade" if n and p == size - 1 else "Lilac"
shell = solid(in_shell, (-3.6, -7, 2.1), (3.6, 6.4, 7.4), c, paint)
soft = hull([(5.95, 2.4, 3.7, .75), (5.6, 2.1, 4.0, 1.15), (4.9, 1.8, 4.3, 1.7), (3.8, 1.6, 4, 2.0), (2, 1.5, 4, 2.2), (-2, 1.5, 4, 2.2), (-4.4, 1.8, 3.3, 1.8), (-6.0, 2.1, 2.8, 1.2)], c,
    lambda x, y, z: "Pink" if z < 1.8 and abs(x) < .9 and y < 4 else "PlumDeep" if y < 3.6 else "Plum" if z < 3.1 else "Shade", power=2.6)
# tail fan: a pointed middle lobe over two shorter side lobes
def fan(x, y, z):
    d = -5.4 - y; ax = abs(x); top = 3.7 - .6 * d
    if not (0 < d < 2.4 and 1.5 < z): return None
    if ax < 1.25 * (1 - (d / 2.4) ** 3) + .1 and top - 1.3 < z < top: return "Rim" if d > 1.8 or ax > 1.25 * (1 - (d / 2.4) ** 3) - .2 else "Lilac"
    if ax < 2.3 * (1 - (d / 1.9) ** 3) and top - 1.3 < z < top - c: return "LilacDeep"
tail_fan = solid(lambda *p: fan(*p) is not None, (-2.6, -8, 1.2), (2.6, -5.2, 5), c, fan)
body = {**tail_fan, **soft, **shell}
# glowing spots: one row on the back and one on each side
for n in range(1, len(PLATES) - 1):
    size = PLATES[n - 1][0] - PLATES[n][0]; rows = (1, 2) if size < 5 else (2, 3)
    for i in (-2, -1, 0, 1):
        for p in rows: j = PLATES[n][0] + p; k = max((b[2] for b in body if b[0] == i and b[1] == j)); body[i, j, k] = "Glow"
    k0 = round((PLATES[n][1] - 2.4) * .52 / c + 8); lean = slant(n, (k0 + 1.5) * c)
    for p in rows:
        for k in range(k0, k0 + 3): j = PLATES[n][0] + p - lean; i = max(b[0] for b in body if b[1] == j and b[2] == k); body[i, j, k] = body[-1 - i, j, k] = "Glow"
HEAD, TAIL = 3.6, -4.6
head = {b: v for b, v in body.items() if (b[1] + .5) * c > HEAD}; tail = {b: v for b, v in body.items() if (b[1] + .5) * c < TAIL}; torso = {b: v for b, v in body.items() if b not in head and b not in tail}
m.part("Head", (0, HEAD, 3.6)); m.part("Torso", (0, 0, 3.6)); m.part("Tail", (0, TAIL, 3.6))
EYE_GLOW = [". . I I I I I . .", ". I I I I I I I .", "I I H C C H I I I", "I H C W W C H I I", "I H C W W C H I I", "I H C W W C H I I", "I I H C C H I I I", ". I I I I I I I .", ". . I I I I I . ."]
eyes(m, "Head", head, c, at=(1.5, 5.1, 3.3), out=(.66, .75, .05), size=1.6, pattern=EYE_GLOW, colors={"H": "Halo", "C": "Cyan", "W": "Ice"}, skin="Ink")
m.grid("Head", head, s); m.grid("Torso", torso, s); m.grid("Tail", tail, s)

# legs: a pale thigh, a dark knee and a claw. Rows from the ground up: (first and last block out, blocks along the body)
ROWS = [((10, 10), 1, "Leg"), ((10, 10), 2, "Leg"), ((9, 10), 2, "Leg"), ((9, 10), 2, "Leg"), ((9, 10), 2, "Shade"), ((8, 10), 3, "Leg"), ((7, 10), 3, "Leg"), ((6, 9), 3, "Leg"), ((5, 8), 3, "LilacDeep")]
for n, y in enumerate(LEGS):
    j = round(y / c); near = (4, 2, 0, 0, 0, 1, 2)[n]; lean = (1, 1, 0, 0, 0, -1, -1)[n]                 # the end legs stand closer in
    cells = {(i - near, j - 1 + q + (lean if k < 4 else 0), k): color for k, ((a, b), wide, color) in enumerate(ROWS) for i in range(a, b + 1) for q in range(wide)}
    x = 2.0 - near * c
    m.part(f"RightLeg{n + 1}", (x, j * c, 2.4)); m.grid(f"RightLeg{n + 1}", cells, s); m.part(f"LeftLeg{n + 1}", (-x, j * c, 2.4)); m.grid(f"LeftLeg{n + 1}", mirrored(cells), s)

# feelers: two blocks thick, with dark joints and glowing tips
def feeler(path):
    cells = {}; points = [Vector(p) for p in path]
    for p, q in zip(points, points[1:]):
        for t in range(25):
            at = [round(v / c) for v in p.lerp(q, t / 24)]
            for b in range(8): cells[at[0] - (b & 1), at[1] - (b >> 1 & 1), at[2] - (b >> 2)] = 1
    return {b: "Glow" if b[1] > 28 or b[2] < 4 else "Shade" if b[1] in (21, 25) else "Lilac" for b in cells}
arm = feeler([(.75, 5.4, 2.4), (.95, 6.4, 2.7), (1.4, 7.6, 2.6), (1.8, 8.5, 2.0), (2.1, 9.3, .9)])
m.part("RightFeeler", (.8, 5.5, 2.4)); m.grid("RightFeeler", arm, s); m.part("LeftFeeler", (-.8, 5.5, 2.4)); m.grid("LeftFeeler", mirrored(arm), s)
