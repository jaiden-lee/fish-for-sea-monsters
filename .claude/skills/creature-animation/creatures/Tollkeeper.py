"""Tollkeeper, a black and gold armored horseshoe crab with many slit eyes and a long stinger. Sheet 08-Unknown-5000m/64-66.png, row 1."""
# The legs, right side, front to back: hip, knee, ankle and toe in studs, and how thick they are in blocks.
LEGS = [[(2.4, 7.6, 4.2), (4.2, 10.8, 4.2), (4.5, 11.8, 3.8), (4.1, 12.0, 0), 3], [(4.4, 5.2, 4.4), (8.0, 8.0, 5.8), (9.4, 8.9, 4.0), (9.4, 8.9, 0), 2], [(4.8, 2.6, 4.4), (9.2, 4.4, 6.0), (10.8, 4.9, 4.0), (10.8, 4.9, 0), 2],
        [(5.0, .2, 4.4), (9.6, .6, 6.0), (11.2, .7, 4.0), (11.2, .7, 0), 2], [(4.8, -2.4, 4.4), (9.2, -3.0, 6.0), (10.8, -3.5, 4.0), (10.8, -3.5, 0), 2], [(4.2, -4.8, 4.4), (7.8, -6.6, 5.8), (9.2, -7.6, 4.0), (9.2, -7.6, 0), 2]]

def KIND(r):
    """The heavy shell rocks slowly from side to side and never bends. The legs step in a wave from the back pair to the front pair, and the stinger sways late, from base to tip."""
    X, Y, Z, feather = r["X"], r["Y"], r["Z"], r["feather"]; fins = []; step = .9
    lift = lambda x: feather(x + math.pi + .15) ** 1.4                    # 0 while the foot pushes, 1 in the middle of the reach
    for side, k, late in (("Right", 1, 0), ("Left", -1, math.pi)):
        for i, (hip, knee, ankle, toe, _) in enumerate(LEGS):
            d = Vector(((toe[0] - hip[0]) * k, toe[1] - hip[1], 0)); far = d.length; d.normalize(); up = d.cross(Z); p = (len(LEGS) - 1 - i) * 1.05 + late; n = f"{side}%s{i + 1}"
            swing, reach = math.degrees(step * Z.cross(d).y / far), math.degrees(step * d.y / knee[2])      # turn the hip, or stretch the leg out: whichever moves the foot forward
            fins += [r["hinge"](n % "Leg", "Body", d, [(Z, swing, p), (up, 11, p, lift)]), r["hinge"](n % "Shin", n % "Leg", -Z, [(up, reach, p), (up, -9, p + .5, lift)])]
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=2.2, bob=.16, roll=2.6,
        fins=[*fins, r["limb"]("Stinger", "Body", -Y, [(Z, 5, 4.5, .4), (X, 2.5, 2.5, 1.6)], bones=4, lag=.75)])


m = StudModel("Tollkeeper", [("Shell", "514A6C", True), ("ShellLight", "736A96", True), ("ShellDeep", "2F2942", True), ("Black", "221D30", True), ("Leg", "625A82", True), ("Gold", "FFB91A", True), ("GoldLight", "FFD250", True), ("GoldDeep", "E08E0C", True),
    ("Lid", "15101F", False), ("Yellow", "FFD60A", False), ("Pale", "FFF27A", False), ("Orange", "FF7A00", False), ("Slit", "1A0B08", False)], OUT)
c = .9; s = (c, c, c); S = 14.5
Y = lambda px: (300 - px) / S            # sheet pixels to studs, side view. The shell sits a little higher than in the art
Z = lambda py: (394 - py) / S
def on(table, v):                         # read a value between two entries of a table
    return next((b + (d - b) * (v - a) / (f - a) for (a, b), (f, d) in zip(table, table[1:]) if a <= v <= f), table[0][1] if v < table[0][0] else table[-1][1])

# ---- the shell: a wide dome, pointed at the front. Pixels along the side view, half width in studs
TOP = [(105, 292), (120, 270), (145, 244), (180, 212), (215, 190), (255, 174), (310, 164), (350, 165), (400, 176), (440, 204), (462, 230), (478, 258)]
WIDE = [(105, .6), (120, 2.6), (140, 4.6), (165, 6.4), (200, 8.0), (240, 9.0), (290, 9.4), (340, 9.0), (390, 7.7), (430, 6.0), (462, 4.0), (478, 2.6)]
RIM = [(205, 302), (268, 302), (304, 252), (346, 278), (388, 248), (430, 278), (470, 248)]      # the golden zigzag
HOOD = [(105, 300), (122, 276), (150, 256), (200, 246), (236, 240)]                                                    # the edge of the brow over the front eyes
def zig(px): return Z(on(RIM, px))
def dome(x, y, z):
    px = 300 - y * S; top, w = Z(on(TOP, px)), on(WIDE, px); low = Z(296)
    if not 105 < px < 478 or z < (Z(302) if px < 212 else zig(px) - c): return False
    return (abs(x) / w) ** 2.3 + (max(0, z - low) / (top - low)) ** 2.1 <= 1
def skin(x, y, z):
    px = 300 - y * S; edge = Z(on(HOOD, px))
    if px < 236 and z < edge: return "Black" if px < 208 else "ShellDeep"
    if px < 236 and z < edge + c: return "ShellLight"
    if px > 212 and z < zig(px) + 2 * c: return "ShellDeep"                      # the shadow above the gold rim
    q = (math.floor(-y / c) + math.floor(abs(x) / c) // 2 + 60) % 6                # rows of armor: a dark seam, then a light edge
    return "Shell" if px < 200 else "ShellDeep" if q == 0 else "ShellLight" if q == 1 else "Shell"
shell = solid(dome, (-9.6, Y(480), Z(306)), (9.6, Y(103), Z(160)), c, skin)
belly = hull([(Y(a), b, t, w) for a, b, t, w in [(120, 5.0, 7.2, 1.8), (142, 4.6, 7.4, 4.2), (165, 4.0, 8, 5.8), (200, 3.5, 9, 6.4), (240, 3.2, 11, 7.2), (330, 3.2, 12, 7.2), (390, 3.6, 11.5, 6.0), (440, 5.2, 10.8, 4.2), (474, 7.4, 9.8, 2.2)]], c, "Black", power=3.4)
head = {**belly, **shell}
rim, brow = {}, {}
for (i, j, k) in shell:                    # the rim and the brow stand one block out of the shell
    px = 300 - (j + .5) * c * S
    if i < 0 or (i + 1, j, k) in shell: continue
    k0, kn = math.floor(zig(px) / c), math.floor(zig(px + c * S) / c)        # here and one block back, so the zigzag never breaks
    if 206 < px < 468 and min(k0, kn + 2) <= k <= max(k0 + 1, kn):
        for d in (0, 1): rim[i + d, j, k] = rim[-1 - i - d, j, k] = "GoldDeep" if k <= k0 else "Gold"
    if px < 228 and k == math.floor(Z(on(HOOD, px)) / c) + 1: brow[i + 1, j, k] = brow[-2 - i, j, k] = "ShellLight"
head.update(brow); head.update(rim)
# the gold ridge along the middle, which widens to a star three times
STARS = [(160, 2.2), (246, 2.2), (320, 2.2), (396, 1.6)]
high = {}
for i, j, k in shell: high[i, j] = max(high.get((i, j), -99), k)
for (i, j), k in high.items():
    px = 300 - (j + .5) * c * S; a = i if i >= 0 else -1 - i
    w = max([0] + [n - abs(px - v) / 13 for v, n in STARS])
    if a < 1 or a <= w and 112 < px < 440:
        head[i, j, k + 1] = "GoldLight" if a < 1 else "Gold"
m.part("Head", (0, 1, Z(270)))

# ---- slit eyes: one big angry pair in front, and three on each flank
class Deep:                               # makes the eye plates one thick layer, so they sink into the shell
    def grid(self, part, plate, scale, f): m.grid(part, {(i, j, -1): v for (i, j, k), v in plate.items() if k == 0}, (scale[0], scale[1], 1.3), f @ Matrix.Translation((0, 0, .15)))
BIG = ["L L L L . . . . .", "L Y Y L L L . . .", "L Y Y P S Y L L .", "L Y Y P S Y Y Y L", "L O Y Y S Y Y O L", ". L O Y S Y O L .", ". . L O S O L . .", ". . . L L L . . ."]
SIDE = [". . L L L L L . .", ". L Y Y S P Y L .", "L Y Y Y S P P Y L", "L O Y Y S Y Y O L", ". L O O S O O L .", ". . L L L L L . ."]
COLORS = {"L": "Lid", "Y": "Yellow", "P": "Pale", "S": "Slit", "O": "Orange"}
def side_reach(px, z):
    low = Z(296); top, w = Z(on(TOP, px)), on(WIDE, px); return w * max(0, 1 - ((z - low) / (top - low)) ** 2.1) ** (1 / 2.3)
def eye(px, py, out, size, pattern=SIDE): eyes(Deep(), "Head", head, c, at=(side_reach(px, Z(py)), Y(px), Z(py)), out=out, size=size, pattern=pattern, colors=COLORS, skin="Lid")
eye(134, 279, (.57, .81, .1), 4.3, BIG)
eye(296, 206, (.74, .08, .66), 3.3); eye(338, 228, (.88, -.05, .42), 2.6); eye(384, 206, (.7, -.3, .62), 2.8)
m.grid("Head", head, s)

# ---- golden spikes
def fang(part, p, out, width, length, colors=("GoldDeep", "Gold", "Gold", "GoldLight"), steps=4):
    n = Vector(out).normalized(); a = Vector((0, 1, 0)).cross(n).normalized() if abs(n.y) < .95 else Vector((1, 0, 0)); f = Matrix((a, n.cross(a), n)).transposed().to_4x4(); f.translation = Vector(p); h = length / steps
    for i in range(steps):
        w = width * (1 - i / steps * .85); low = i * h - (.6 if i == 0 else 0)
        m.grid(part, {(0, 0, 0): colors[i * len(colors) // steps]}, (w, w, (i + 1) * h - low), f @ Matrix.Translation((-w / 2, -w / 2, low)))
HOOK = ["....XX", "...XXX", "..XXX.", ".XXXX.", "XXXX.."]
for px in (212, 278, 342, 402, 446):       # hooks down the middle of the back, drawn from the front (left) to the back
    j0 = math.floor(Y(px) / .6); k0 = math.floor((Z(on(TOP, px + 14)) + .9) / .6)
    m.grid("Head", {(i, j0 - q, k0 + len(HOOK) - 1 - n): "GoldLight" if n < 2 else "Gold" for n, row in enumerate(HOOK) for q, ch in enumerate(row) if ch == "X" for i in ((-1, 0) if n < 4 else (-2, -1, 0, 1))}, (.6, .6, .6))
for px, py, out, w, l in ((420, 236, (.8, -.6, .15), 1.7, 3.2), (446, 230, (.55, -.8, .2), 1.7, 3.2), (466, 242, (.35, -.9, .1), 1.5, 2.8)):
    for sx in (-1, 1): fang("Head", (sx * (side_reach(px, Z(py)) - .2), Y(px), Z(py)), (sx * out[0], out[1], out[2]), w, l)

# ---- the stinger: black rings that get thinner, then a golden blade
g = .6; m.part("Stinger", (0, Y(466), Z(258))); tail = {}; j0, k0 = math.floor(Y(466) / g), round(Z(258) / g)
WIDTHS = [3] * 5 + [2] + [3] * 2 + [2] + [2] * 12 + [1] * 9                    # half the width of each slice, in blocks
for n, w in enumerate(WIDTHS, -3):
    ring = n < 9; thin = n in (3, 6); cutoff = not ring and w == 2 and (n < 10 or n > 13)
    for i in range(-w, w):
        for k in range(-w, w):
            if not (cutoff and i in (-w, w - 1) and k in (-w, w - 1)): tail[i, j0 - n, k0 + k] = ("Black" if n in (2, 5, 8) else "ShellDeep" if n < 0 else "Leg") if ring else "GoldDeep" if n < 11 else "Gold" if n < 22 else "GoldLight"
m.grid("Stinger", tail, (g, g, g))

# ---- legs: square bars with a big golden claw
def bar(p, q, sizes, color, c=.8):
    """A straight bar of blocks. sizes: how many blocks thick, from start to end."""
    cells = {}; p, q = Vector(p) / c, Vector(q) / c; count = 60
    for t in range(count + 1):
        w = sizes[min(len(sizes) - 1, int(t / count * len(sizes)))]; at = p.lerp(q, t / count); lo = [round(v - w / 2) for v in at]
        for i in range(w):
            for j in range(w):
                for k in range(w): cells.setdefault((lo[0] + i, lo[1] + j, lo[2] + k), color(t / count))
    return cells
def part_pair(name, pivot, cells):
    m.part("Right" + name, pivot); m.grid("Right" + name, cells, (.8,) * 3); m.part("Left" + name, (-pivot[0], *pivot[1:])); m.grid("Left" + name, mirrored(cells), (.8,) * 3)
for n, (hip, knee, ankle, toe, w) in enumerate(LEGS):
    claw = bar(ankle, (toe[0], toe[1], .8 * .6), (w, w, w, max(1, w - 1), max(1, w - 1), 1), lambda t: "Gold" if t < .7 else "GoldLight")
    shin = {**claw, **bar(knee, ankle, (w,), lambda t: "Leg" if t < .7 else "ShellLight")}
    thigh = bar(hip, knee, (w,), lambda t: "ShellDeep" if t < .6 else "Shell")
    part_pair(f"Shin{n + 1}", knee, shin); part_pair(f"Leg{n + 1}", hip, {b: v for b, v in thigh.items() if b not in shin})
