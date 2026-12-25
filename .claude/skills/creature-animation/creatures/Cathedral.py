"""Cathedral, a giant clam with stained-glass shells, a sleepy pink face and a golden pearl. Sheet 03-Sunken-City-150m/22-24.png, row 3."""
CLOSE, OPEN = 14, 34                     # degrees. The lid is modeled OPEN degrees open, so it never reaches the pearl or the mantle
def KIND(r):
    """The Clam kind with the same bones, but the lid closes less than halfway."""
    return {**r["KINDS"]["Clam"], "seconds": 2.4, "fins": [r["hinge"]("TopShell", "Body", r["Y"], [(r["X"], CLOSE, 0, r["clap"])]), r["hinge"]("Pearl", "Body", r["Z"], [(r["Y"], 4, .8), (r["X"], 3, 0)])]}


m = StudModel("Cathedral", [("Blue", "1A50DC", True), ("Night", "123A9E", True), ("Azure", "1E86F6", True), ("Sky", "19C6FF", True), ("Gold", "FFCE12", True), ("GoldDeep", "EDA50A", True), ("Shell", "FFEBC2", True), ("ShellDeep", "E8C891", True),
    ("Plum", "7C3488", True), ("Mantle", "C966DE", True), ("MantleDeep", "AC4CC8", True), ("Pink", "FF8FC0", True), ("PinkDeep", "EF6FA8", True), ("Cheek", "FF6C86", False), ("Shine", "FFF2A6", True), ("Ink", "14183A", False)], OUT)
c = .42; s = (c, c, c); S = 34; RX, RY, LOBES = 168, 162, 10         # pixels on the sheet: half width, half length, waves around the rim
turn = lambda x, a: math.atan2(x / RX, a / RY)                        # 0 is the front
far = lambda x, a: math.hypot(x / RX, a / RY)                         # 1 at the rim
wave = lambda x, a: math.cos(LOBES * turn(x, a))
def dome(x, a, h, tall, k=0):
    if tall == TOP: tall *= .8 - .16 * a / RY if a > 0 else .8 + .2 * min(1, -a / 60)      # the lid is flatter in front
    return (max(0, far(x, a) * RX / (RX - k))) ** 2.3 + (max(0, h) / (tall - k)) ** 2.3 <= 1
def rim(x, a, h):                        # a wavy band, two blocks high
    up = lift(x, a) * c * S; return .84 < far(x, a) < 1.05 + .05 * wave(x, a) and up <= h < up + 2 * c * S
def lift(x, a): return 1 if wave(x, a) > 0 else 0
def ray(x, a, x0, a0, deg):              # pixels to a line that starts at (x0, a0). 0 degrees points forward
    dx, da = x - x0, a - a0; q = math.radians(deg); along = da * math.cos(q) + dx * math.sin(q); return abs(dx * math.cos(q) - da * math.sin(q)) if along > 0 else 999
HALF = c * S * .56; TOP = 118

# bottom shell and the purple mantle lying in it
LOW = 96
def low_skin(x, y, z):
    x, a, h = x * S, y * S, z * S
    if rim(x, a, h + 2 * c * S): return "Shell" if h > c * S * (lift(x, a) - 1) else "ShellDeep"
    if h > -c * S * .9: return "MantleDeep"
    t = math.degrees(turn(x, a)) / 36; d = far(x, a)
    if d < .5: return "Night"
    if abs(t - .5 - round(t - .5)) * math.radians(36) * d * RX < HALF: return "Gold"
    return ("Blue", "Azure")[round(t) % 2]
low = solid(lambda x, y, z: rim(x * S, y * S, (z + 2 * c) * S) or z < 0 and dome(x * S, y * S, -z * S, LOW), (-5.5, -5.3, -3), (5.5, 5.3, .8), c, low_skin)
HILLS = [(100, 48, 50, 34), (66, 92, 38, 16), (108, -14, 46, 36), (84, -80, 46, 26), (30, -100, 46, 22)]       # x, forward, radius, height
def hills(x, a): return max([hh * (1 - math.hypot(abs(x) - q, a - r) ** 2 / n / n) for q, r, n, hh in HILLS] + [0 if far(x, a) < .84 else -99])
mantle = solid(lambda x, y, z: 0 <= z * S < hills(x * S, y * S) + 6, (-5, -5, 0), (5, 5, 2), c, lambda x, y, z: "Mantle" if z > c or hills(x * S, y * S) > 16 else "MantleDeep")
low = {**mantle, **low}
m.part("Torso", (0, 0, -1)); m.grid("Torso", low, s)

# top shell: a hollow dome built flat, then tilted open around the hinge at the back
def top_skin(x, y, z):
    x, a, h = x * S, y * S, z * S; e = c * S; t = math.degrees(turn(x, a)); d = far(x, a)
    if rim(x, a, h): return "Shell" if h > e * (lift(x, a) + 1) else "ShellDeep"
    if h < e and (d <= .84 or lift(x, a)): return "Plum" if d <= .84 else None
    if all(dome(x + i * e, a + j * e, h + k * e, TOP) for i, j, k in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1))):        # the window seen from inside
        if d > .8 or h < e: return "Plum"
        if (x / 46) ** 2 + ((a - 34) / 46) ** 2 < 1: return "Night"       # behind the gold flower
        if min(ray(x, a, 0, -RY * .9, q) for q in (0, 27, -27, 54, -54)) < HALF * .95: return "Gold"
        q = min(2, int(math.degrees(math.atan2(abs(x), a + RY * .9)) / 27)); return ("Sky", "Azure", "Sky")[q] if d < .55 else ("Azure", "Blue", "Blue")[q]
    k = abs(x) + abs(a)
    if k < 64: return "Night" if k < 46 else "Gold"
    if min(ray(x, a, 0, 0, q) for q in range(0, 360, 45)) < HALF: return "Gold"
    n = math.floor((t + 360) / 45) % 8; n = min(n, 7 - n)
    return ("Blue", "Sky")[n % 2] if d > .62 else ("Azure", "Sky")[n % 2]
BACK = -RY / S; tilt = Matrix.Translation((0, BACK, 0)) @ Matrix.Rotation(math.radians(OPEN), 4, "X") @ Matrix.Translation((0, -BACK, 0))
lid = solid(lambda x, y, z: rim(x * S, y * S, z * S) or z > 0 and dome(x * S, y * S, z * S, TOP) and not dome(x * S, y * S, z * S, TOP, 25), (-5.5, -5.3, -.8), (5.5, 5.3, 3.6), c, top_skin)
m.part("TopShell", (0, BACK, 0)); m.grid("TopShell", lid, s, tilt)

# flat gold drawings on the glass
def plate(part, cells, at, out, up, pattern, size, name="Gold", tf=Matrix.Identity(4), sides=(1,)):
    r = [q.replace(" ", "") for q in pattern]; n = Vector(out).normalized(); u = Vector(up); u = (u - n * u.dot(n)).normalized(); a = u.cross(n); at = Vector(at); w, h = len(r[0]) * size, len(r) * size
    d = [Vector((q[0] + (t & 1), q[1] + (t >> 1 & 1), q[2] + (t >> 2))) * c - at for q in cells for t in range(8)]; d = [v.dot(n) for v in d if abs(v.dot(a)) < w * .42 and abs(v.dot(u)) < h * .42 and v.dot(n) < 1.2]
    f = Matrix((a, u, n)).transposed().to_4x4(); f.translation = at + n * (max(d) - .05) - a * w / 2 - u * h / 2
    for q in sides: m.grid(part, {(i, len(r) - 1 - j, 0): name for j, row in enumerate(r) for i, ch in enumerate(row) if ch == "X"}, (size, size, .12), tf @ (MIRROR @ f if q < 0 else f))
GEM = ["..X..", ".XXX.", "XXXXX", "XXXXX", "XXXXX", ".XXX.", "..X.."]
FLOWER = ["...XXX...", "...XXX...", "XX.XXX.XX", "XXXXXXXXX", "XXXXXXXXX", "XXXXXXXXX", "XX.XXX.XX", "...XXX...", "...XXX..."]
plate("TopShell", lid, (0, 0, TOP * .8 / S), (0, 0, 1), (0, 1, 0), FLOWER, .14, tf=tilt)
plate("TopShell", lid, (0, 32 / S, 1.7), (0, -.1, -1), (0, 1, 0), [".....XXX.....", "....XXXXX....", ".....XXX.....", ".XXX.XXX.XXX.", "XXXXXXXXXXXXX", "XXXXXXXXXXXXX", ".XXX.XXX.XXX.", ".....XXX.....", ".....XXX....."], .16, tf=tilt)
def on(deg, d, tall): q = math.radians(deg); x, y = math.sin(q) * d * RX / S, math.cos(q) * d * RY / S; return x, y, (1 - d ** 2.3) ** (1 / 2.3) * tall / S
for deg in (22.5, 112.5):
    x, y, z = on(deg, .86, TOP * .8); plate("TopShell", lid, (x, y, z), (x, y, 1.6), (0, 0, 1), GEM, .15, tf=tilt, sides=(1, -1))
for deg in (0, 36, 72, 108, 144, 180):
    x, y, z = on(deg, .9, LOW); plate("Torso", low, (x, y, -z), (x, y, -1.9), (0, 0, 1), GEM, .15, sides=(1, -1) if deg % 180 else (1,))

# the face: a pink dome, closed happy eyes, cheeks and the pearl
m.part("Pearl", (0, 0, -.1)); b = .32
face = solid(lambda x, y, z: z > -.2 and (abs(x) * S / 80) ** 2.4 + (abs(y) * S / 74) ** 2.4 + (max(0, z) * S / 86) ** 2.4 <= 1, (-2.6, -2.4, -.2), (2.6, 2.4, 2.7), b, lambda x, y, z: "Pink" if z > .75 else "PinkDeep")
HAPPY = ["...XXXXX...", ".XXXXXXXXX.", "XXXX...XXXX", "XX.......XX"]
sticker(m, "Pearl", face, b, at=(1.2, 1.6, 1.78), out=(.36, .9, .25), pattern=HAPPY, colors={"X": "Ink"}, size=.105)
sticker(m, "Pearl", face, b, at=(1.8, 1.35, 1.1), out=(.55, .82, .1), pattern=[".XXXX.", "XXXXXX", ".XXXX."], colors={"X": "Cheek"}, size=.11)
m.grid("Pearl", face, (b, b, b))
pearl = ball((0, 92 / S, 17 / S), 36 / S, .22, lambda x, y, z: "Shine" if (x - .3) ** 2 + (z - .95) ** 2 < .14 and y > 2.6 else "GoldDeep" if z < .15 else "Gold"); m.grid("Pearl", pearl, (.22, .22, .22))
