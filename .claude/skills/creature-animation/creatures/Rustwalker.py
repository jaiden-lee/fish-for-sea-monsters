"""Rustwalker, a spidery orange crab with a spiked shell and very long banded legs. Sheet 05-The-Abyss-800m/37-39.png, row 3."""
# Each leg: hip, knee, ankle and toe, in studs, right side. The front leg is first.
LEGS = [[(1.5, 3.0, 4.8), (3.2, 6.4, 5.8), (4.1, 8.8, 2.7), (4.2, 9.2, 0)], [(1.7, 1.2, 4.8), (4.2, 2.5, 6.2), (5.3, 3.5, 2.7), (5.4, 3.8, 0)],
        [(1.7, -.4, 4.8), (4.2, -1.3, 6.4), (5.3, -2.4, 2.8), (5.4, -2.7, 0)], [(1.4, -1.8, 5.0), (3.1, -4.6, 6.6), (4.0, -6.8, 3.0), (4.1, -7.2, 0)]]


def KIND(r):
    """A slow, tall stalk. Every leg has a stiff thigh, shin and foot. The knee lifts, the leg reaches forward, and the foot is planted and pushes back.
    Neighboring legs take turns, so four feet are always on the ground."""
    X, Y, Z, feather = r["X"], r["Y"], r["Z"], r["feather"]; fins = []; deg = math.degrees; step = 1.05
    lift = lambda x: feather(x + math.pi + .15) ** 1.4                    # 0 while the foot pushes, 1 in the middle of the reach
    for side, k, late in (("Right", 1, 0), ("Left", -1, math.pi)):
        for i, (hip, knee, ankle, toe) in enumerate(LEGS):
            d = Vector(((toe[0] - hip[0]) * k, toe[1] - hip[1], 0)); far = d.length; d.normalize(); up = d.cross(Z); p = i * (math.pi + .3) + late; n = f"{side}%s{i + 1}"
            swing, reach = deg(step * Z.cross(d).y / far), deg(step * d.y / knee[2])      # turn the hip, or stretch the leg out: whichever moves the foot forward
            fins += [r["hinge"](n % "Leg", "Body", d, [(Z, swing, p), (up, 15, p, lift)]), r["hinge"](n % "Shin", n % "Leg", -Z, [(up, reach, p), (up, -9, p + .5, lift)]),
                     r["hinge"](n % "Foot", n % "Shin", -Z, [(up, -reach * .4, p), (up, -12, p + .7, lift)])]
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=2.4, bob=.13, roll=1.8,
        fins=[dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Body", moves=[(X, 2, 1.2), (Z, 2, .4)])]), *fins,
              *r["pair"](r["hinge"], "Claw", "Face", Y, [(Z, 9, 0), (X, 6, 1.1)])])


m = StudModel("Rustwalker", [("Orange", "F96414", True), ("OrangeDeep", "DB4A0A", True), ("OrangeLight", "FF8130", True), ("Rust", "A83A12", True), ("Brown", "7A230D", True), ("Cream", "F6DCC4", True), ("CreamDeep", "E3BD9E", True),
    ("Yellow", "FEE301", True), ("YellowLight", "FFF47A", True), ("Ink", "2A120C", False), ("Gold", "FFE21A", False), ("Pale", "FFFBC4", False), ("Amber", "A8730A", False)], OUT)
c = .4; s = (c, c, c)
line = lambda pts, v: next((a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:]) if a[0] >= v >= b[0]), pts[0][1] if v > pts[0][0] else pts[-1][1])

# shell: a wedge that widens and rises toward the back, with a cream band across it. (along the body, top, half width)
SHELL = [(5.5, 6.7, .4), (4.8, 7.0, .85), (4.0, 7.3, 1.5), (3.0, 7.5, 1.95), (2.0, 7.8, 2.35), (1.0, 8.2, 2.8), (-.3, 8.5, 3.2), (-1.3, 8.4, 3.2), (-2.2, 7.9, 2.6), (-3.0, 7.3, 1.7), (-3.6, 6.9, .9)]
top, wide = ([(q[0], q[n]) for q in SHELL] for n in (1, 2))
RIM = 5.98
def in_shell(x, y, z): return -3.6 < y < 5.5 and z > RIM and (abs(x) / line(wide, y)) ** 1.9 + ((z - RIM) / (line(top, y) - RIM)) ** 1.9 <= 1
def paint(x, y, z):
    ax = abs(x); t = (line(top, y) - z) / (line(top, y) - RIM); band = y - 1.05 + 1.3 * t
    if abs(band) < .55: return "Cream"
    if z < RIM + c: return "OrangeDeep"
    if y < -.4 and (.7 < ax < 1.6 and -2.4 < y < -1.2 or 2 < ax < 2.8 and -1.6 < y < -.4): return "Yellow"
    return "OrangeLight" if ax < .5 and band < 0 else "Orange"
shell = solid(in_shell, (-3.4, -3.7, 5.6), (3.4, 5.6, 8.8), c, paint)
belly = hull([(4.6, 5.3, 6.4, .8), (4.2, 4.8, 6.5, 1.2), (3.4, 4.4, 6.5, 1.5), (2, 4.1, 6.5, 1.75), (-1, 4.1, 6.5, 1.85), (-2.2, 4.4, 6.5, 1.5), (-3.0, 5.0, 6.4, .9)], c, lambda x, y, z: ("OrangeDeep" if z > 5.1 else "Rust") if y > 2.6 else "Rust" if z > 4.8 else "Brown", power=2.8)
body = {**belly, **shell}
HEAD = 2.6
head = {b: v for b, v in body.items() if (b[1] + .5) * c > HEAD}; torso = {b: v for b, v in body.items() if b not in head}
m.part("Head", (0, HEAD, 6)); m.part("Torso", (0, 0, 6))
EYE_GLOW = [". . I I I I I . .", ". I I I I I I I .", "I I A Y Y A I I I", "I A Y P P Y A I I", "I Y P P P P Y I I", "I A Y P P Y A I I", "I I A Y Y A I I I", ". I I I I I I I .", ". . I I I I I . ."]
class Deep:                               # makes the eye plates thicker, so they sit in the head like a ball
    def grid(self, part, plate, scale, f): m.grid(part, {**{(i, j, k - q): "Ink" for i, j, k in plate for q in range(4)}, **plate}, scale, f)
eyes(Deep(), "Head", head, c, at=(1.2, 4.3, 6.2), out=(.66, .75, .05), size=1.7, pattern=EYE_GLOW, colors={"A": "Amber", "Y": "Gold", "P": "Pale"}, skin="Ink")
m.grid("Head", head, s); m.grid("Torso", torso, s)

# spikes on the back and around the rear edge
def thorn(at, out, long=1.3): spike(m, "Torso", at, out, 1.1, long, "Orange", "OrangeDeep")
thorn((0, -.5, 8.35), (0, 0, 1), .95); thorn((0, -3.4, 6.55), (0, -1, 0))
for k in (1, -1): thorn((1.8 * k, -.5, 7.85), (0, 0, 1), .95); thorn((3.05 * k, -.4, 6.5), (k, 0, 0)); thorn((2.2 * k, -2.2, 6.5), (.72 * k, -.7, 0))

# legs: square bars with a sharp foot
def bar(p, q, sizes, color):
    """A straight bar of blocks. sizes: how many blocks thick, from start to end."""
    cells = {}; p, q = Vector(p) / c, Vector(q) / c; count = 60
    for t in range(count + 1):
        w = sizes[min(len(sizes) - 1, int(t / count * len(sizes)))]; at = p.lerp(q, t / count); lo = [round(v - w / 2) for v in at]
        for i in range(w):
            for j in range(w):
                for k in range(w): cells.setdefault((lo[0] + i, lo[1] + j, lo[2] + k), color(t / count))
    return cells
def limb_part(name, pivot, cells):
    m.part("Right" + name, pivot); m.grid("Right" + name, cells, s); m.part("Left" + name, (-pivot[0], *pivot[1:])); m.grid("Left" + name, mirrored(cells), s)
for n, (hip, knee, ankle, toe) in enumerate(LEGS):
    foot = bar(ankle, (toe[0], toe[1], c * .6), (2, 2, 2, 1, 1), lambda t: "OrangeDeep" if t < .12 else "Orange")
    shin = {b: "Cream" if 0 < b[2] - ankle[2] / c - 1 < 3.2 else "OrangeDeep" if b[2] < ankle[2] / c + 1 else "Orange" for b in bar(knee, ankle, (2,), lambda t: "Orange")}       # a level band stays crisp
    thigh = bar(hip, knee, (2,), lambda t: "Rust" if t < .55 else "OrangeDeep")
    limb_part(f"Foot{n + 1}", ankle, {b: v for b, v in foot.items() if b not in shin}); limb_part(f"Shin{n + 1}", knee, shin); limb_part(f"Leg{n + 1}", hip, {b: v for b, v in thigh.items() if b not in shin})

# mouth claws: cream at the base, with an orange hook.
claw = {}
for a, b, w, color in (((.9, 4.3, 5.1), (1.05, 5.4, 4.9), (2,), "Cream"), ((1.05, 5.6, 4.8), (.8, 5.9, 3.5), (2, 2, 1), "Orange")): claw = {**bar(a, b, w, lambda t: color), **claw}
m.part("RightClaw", (.9, 4.2, 5.1)); m.grid("RightClaw", claw, s); m.part("LeftClaw", (-.9, 4.2, 5.1)); m.grid("LeftClaw", mirrored(claw), s)
