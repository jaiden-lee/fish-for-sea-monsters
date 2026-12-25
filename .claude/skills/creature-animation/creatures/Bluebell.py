"""Bluebell, an open blue mussel with a happy orange face inside. Sheet 02-Kelp-Forest-50m/10-12.png, row 1."""
def KIND(r):
    """The Clam kind with the same bones, but the lid closes about half as far, so it never covers or cuts into the big face."""
    return {**r["KINDS"]["Clam"], "fins": [r["hinge"]("TopShell", "Body", r["Y"], [(r["X"], 8.5, 0, r["clap"])]), r["hinge"]("Pearl", "Body", r["Z"], [(r["Y"], 4, .8), (r["X"], 3, 0)])]}


m = StudModel("Bluebell", [("Blue", "3D35B0", True), ("Plum", "5B34C4", True), ("Night", "2F2790", True), ("Petal", "A9BBFF", True), ("PetalDeep", "9A83F5", True), ("Inside", "7A4FA8", True),
    ("Rim", "F9DDE0", True), ("Pearl", "FDE9C5", True), ("Orange", "FF7F0E", True), ("Frill", "FFA63F", True), ("OrangeDeep", "EE6A00", True), ("Tongue", "FF6F8E", False), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .3; s = (c, c, c); S = 46
Y = lambda px: (360 - px) / S            # sheet pixels to studs, side view
LIP = 305                                # the bottom shell's edge is flat here; the top shell is tilted open
Z = lambda py: (LIP - py) / S
A = lambda y: 189 - y * S                # studs to pixels from the front tip, with y = 0 in the middle
def lerp(rows, q):
    for a, b in zip(rows, rows[1:]):
        if a[0] <= q <= b[0]: t = (q - a[0]) / (b[0] - a[0]); return a[1] + (b[1] - a[1]) * t
    return 0
# seen from above: pixels from the front tip, half width. Then the height of each shell above its edge.
WIDE = [(0, 34), (10, 54), (30, 78), (60, 100), (100, 120), (160, 138), (230, 147), (290, 145), (330, 132), (355, 110), (370, 80), (378, 40)]
TOP = [(0, 22), (30, 62), (70, 88), (130, 104), (200, 108), (260, 98), (310, 72), (350, 42), (378, 14)]
LOW = [(0, 14), (30, 42), (75, 70), (140, 84), (210, 82), (280, 66), (335, 40), (378, 10)]
def plan(x, a, k=0):
    """Inside the outline seen from above, grown by k pixels."""
    q = 189 + (a - 189) * 189 / (189 + k); return 0 <= q <= 378 and abs(x) <= lerp(WIDE, q) * (1 + k / 140)
def dome(tall, x, a, h, k=0):
    w, t = lerp(WIDE, a) - k, lerp(tall, a) - k; return k <= a <= 378 - k and w > 0 and t > 0 and (abs(x) / w) ** 2.2 + (max(0, h) / t) ** 2.2 <= 1
def petal(x, a, at, way, angles, near, far, wide):
    """Drop shapes that fan out from a point, seen from above. way: 1 toward the front, -1 toward the back."""
    dx, da = abs(x), (at - a) * way; r = math.hypot(dx, da); t = (r - near) / (far - near)
    if 0 < t < 1 and any(math.cos(math.atan2(dx, da) - math.radians(q)) > 0 and abs(r * math.sin(math.atan2(dx, da) - math.radians(q))) < wide * math.sin(math.pi * t ** 1.5) ** .7 for q in angles): return "Petal" if t > .25 else "PetalDeep"
def bands(x, a): return ("Blue", "Plum", "Night", "Plum", "Blue", "Night")[min(5, int(abs(x) / max(1, lerp(WIDE, a)) * 6))]

# bottom shell, upside down, with a pale inside
def low_skin(x, y, z):
    a, x = A(y), x * S
    if z > -c: return "Pearl" if plan(x, a, -14) else "Rim"
    return petal(x, a, 335, 1, (62,), 30, 175, 18) or bands(x, a)
m.part("Torso", (0, 0, -1))
m.grid("Torso", solid(lambda x, y, z: plan(x * S, A(y), 9) if z > -c else dome(LOW, x * S, A(y), -z * S), (-3.9, -4.5, -2.1), (3.9, 4.5, 0), c, low_skin), s)

# top shell: a hollow dome built flat, then tilted open around the hinge at the back
def top_skin(x, y, z):
    a, h, x = A(y), z * S, x * S; e = c * S
    if h < e: return "Rim"
    if all(dome(TOP, x + i * e, a + j * e, h + k * e) for i, j, k in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1))): return "Inside"
    return petal(x, a, 352, 1, (0, 33, 66), 34, 184, 20) or (a < 130 and petal(x, h, 12, -1, (0, 50), 6, 86, 16)) or bands(x, a)
BACK = -4.05; tilt = Matrix.Translation((0, BACK, 0)) @ Matrix.Rotation(math.radians(18), 4, "X") @ Matrix.Translation((0, -BACK, 0))
m.part("TopShell", (0, BACK, 0))
m.grid("TopShell", solid(lambda x, y, z: plan(x * S, A(y), 9) and not plan(x * S, A(y), -20) if z < c else dome(TOP, x * S, A(y), z * S) and not dome(TOP, x * S, A(y), z * S, 20),
    (-3.9, -4.5, 0), (3.9, 4.5, 2.7), c, top_skin), s, tilt)

# the soft body: a dome with a wavy frill
m.part("Pearl", (0, .3, -.1))
rows = [(208, 262, 66), (218, 240, 86), (240, 226, 98), (285, 217, 106), (335, 217, 106), (400, 236, 90), (450, 262, 66), (490, 285, 40)]
body = hull([(Y(a), Z(2 * LIP - t), Z(t), w / S) for a, t, w in rows], c, lambda x, y, z: "Orange" if z > 0 else None, power=2.5)
eyes(m, "Pearl", body, c, at=(1.2, Y(225), Z(252)), out=(.45, .88, .12), size=1.1)
mouth(m, "Pearl", body, c, z=Z(271), pattern=["XX......XX", "XXXXXXXXXX", "XXXXXXXXXX", ".XXTTTTXX.", "..XTTTTX.."], colors={"T": "Tongue"})
m.grid("Pearl", body, s)
def frill(x, y, z):
    a, x = A(y), x * S
    if not plan(x, a, -14) or a > 330: return False
    edge = not plan(x, a, -40); up = round(.5 - .5 * math.cos(math.atan2(abs(x), 200 - a) * 13)) * c
    return up <= z < up + c or 0 <= z < c if edge else 0 <= z < c
m.grid("Pearl", solid(frill, (-3.6, -3.6, 0), (3.6, 4.2, .9), c, lambda x, y, z: "Frill" if not plan(x * S, A(y), -28) or z > c else "OrangeDeep"), s, Matrix.Translation((0, 0, .02)))
