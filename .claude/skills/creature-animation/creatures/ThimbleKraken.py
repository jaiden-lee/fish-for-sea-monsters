"""ThimbleKraken, a round young kraken with cat eyes, two knobby horns and eight curling arms. Sheet 04-Midnight-Zone-400m/34-36.png, row 3."""
KIND = "Kraken"
m = StudModel("ThimbleKraken", [("Purple", "651482", True), ("PurpleDeep", "4F0F69", True), ("Violet", "AC37E3", True), ("Arm", "9A2CCB", True), ("ArmDeep", "6E1A92", True), ("Mint", "77F4B3", True), ("MintLight", "B8FDD3", True),
    ("Cup", "551070", True), ("Rim", "2C0840", False), ("Iris", "8CF7BE", False), ("Shine", "D2FFE4", False), ("Ink", "14183A", False), ("White", "FFFFFF", False)], OUT)
c = .44; s = (c, c, c); S = 28; e = .45
Y = lambda px: (385 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (850 - py) / S
line = lambda pts, v, n: next((a[n] + (b[n] - a[n]) * (v - a[0]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:]) if a[0] <= v <= b[0]), 0)

# head and mantle: (pixel along the side view, top, bottom, half width in pixels)
rows = [(272, 826, 864, 18), (281, 811, 880, 36), (293, 799, 893, 50), (312, 786, 902, 63), (335, 772, 908, 71), (365, 761, 910, 80), (400, 754, 910, 86), (440, 753, 909, 88), (475, 759, 904, 83), (502, 773, 893, 70), (520, 790, 877, 51), (533, 808, 858, 33), (541, 824, 846, 16)]
POW = 2.25; side = lambda px, py: line(rows, px, 3) * max(0, 1 - (abs(py - (line(rows, px, 1) + line(rows, px, 2)) / 2) / ((line(rows, px, 2) - line(rows, px, 1)) / 2)) ** POW) ** (1 / POW) / S
def over(px, x):                          # height of the skin above a point on the top view
    t, b, w = (line(rows, px, n) for n in (1, 2, 3)); return Z((t + b) / 2 - (b - t) / 2 * max(0, 1 - (abs(x) * S / w) ** POW) ** (1 / POW))
snap = lambda px: 385 - round(Y(px) / c) * c * S; level = lambda py: 850 - round(Z(py) / c) * c * S      # spots sit on the grid, so they come out round
SPOTS = [(side(snap(a), level(b)), Y(snap(a)), Z(level(b)), r) for a, b, r in ((428, 806, .9), (494, 794, .9), (466, 856, .9), (400, 852, .66), (516, 850, .66))] + \
        [(x, Y(snap(a)), over(snap(a), x), r) for a, x, r in ((468, 0, 1.0), (425, 0, .66), (330, 0, .95), (302, 1.2, .62))]
base = lambda x, y, z: "PurpleDeep" if z < Z(line(rows, 385 - y * S, 1) + 88) else "Purple"
body = hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in rows], c, spots(SPOTS, "Violet", base), power=POW)
HEAD = 366
head = {b: v for b, v in body.items() if (b[1] + .5) * c > Y(HEAD)}; torso = {b: v for b, v in body.items() if b not in head}
m.part("Head", (0, Y(HEAD), Z(850))); m.part("Torso", (0, 0, 0))
CAT = [". D D D D . . . . . .", "D D I I D D D D . . .", "D I I I K K I D D D .", "D I I I K K I I I D D", "D I S S K K I I I I D", "D I S S K K I I I I D", "D I I I K K I I I I D", "D D I I K K I I I D D", ". D D I K K I I D D .", ". . D D D D D D D . ."]
eyes(m, "Head", head, c, at=(1.5, Y(313), Z(846)), out=(.62, .78, .05), size=2.15, pattern=CAT, colors={"D": "Rim", "I": "Iris", "K": "Ink", "S": "Shine"}, skin="Rim")
m.grid("Head", head, s); m.grid("Torso", torso, s)

# two knobby horns: a dark cup with a mint ball
h = .4; KNOB = (5 * h, round(Y(397) / h) * h, round(Z(734) / h) * h)
for k in (1, -1):
    cup = tube([(1.5, KNOB[1], Z(790), 1.0), (1.95, KNOB[1], Z(757), 1.0)], h, "Cup"); knob = ball(KNOB, 2.75 * h, h, lambda x, y, z: "MintLight" if z > KNOB[2] + h else "Mint", power=3)
    cup = {b: v for b, v in cup.items() if b not in knob}
    for q in (cup, knob): m.grid("Torso", q if k > 0 else mirrored(q), (h, h, h))

# one arm, drawn flat: it dips, sweeps out and curls. (along, toward the curl, radius)
PATH = [(0, 0, .95), (1.4, -.5, .88), (2.8, -.9, .77), (4.2, -.85, .66), (5.25, -.3, .57), (5.7, .55, .5), (5.35, 1.3, .45), (4.55, 1.4, .42), (4.05, .95, .4)]
SEG = [(Vector(a[:2]), Vector(b[:2]), a[2], b[2]) for a, b in zip(PATH, PATH[1:])]
def armskin(x, y, z):                     # light on the outside of the curl, dark on the inside
    q = Vector((x, y)); best = (9, 0)
    for a, b, ra, rb in SEG:
        d = b - a; t = min(1, max(0, (q - a).dot(d) / d.length_squared)); o = q - a - d * t; r = ra + (rb - ra) * t; best = min(best, (o.length, (d.x * o.y - d.y * o.x) / d.length / r))
    return "ArmDeep" if best[1] > .3 else "Arm" if best[1] > -.45 else "Violet"
arm = tube([(a, b, 0, r) for a, b, r in PATH], e, armskin)
walk = []                                 # points every tenth of a stud along the arm
for a, b, *_ in SEG: n = round((b - a).length * 10); walk += [a + (b - a) * i / n for i in range(n)]
DOTS = []                                 # mint suckers: thin square plates on both faces
for i, w in ((13, .56), (23, .56), (33, .54), (43, .5), (53, .46), (63, .42), (73, .36)):
    q = walk[i]; ks = [b[2] for b in arm if abs((b[0] + .5) * e - q.x) < .5 * e and abs((b[1] + .5) * e - q.y) < .5 * e]
    for z in ((max(ks) + 1) * e, min(ks) * e): DOTS.append(({(0, 0, 0): "Mint"}, (w, w, .12), Matrix.Translation((q.x - w / 2, q.y - w / 2, z - .06))))
for right, left, a, r, pole in ((1, 4, 20, 1.7, 1), (2, 3, 58, 1.9, 1), (8, 5, -22, 1.7, -1), (7, 6, -62, 1.9, -1)):
    a = math.radians(a); d = Vector((math.cos(a), math.sin(a), 0)); at = Vector((d.x * r, Y(395) + d.y * (r + .5), Z(888))); way = Vector((-d.y, d.x, 0)) * pole
    f = frame(at, d + Vector((0, 0, -.45)), way * .8 + Vector((0, 0, .6)))
    m.part(f"Tentacle{right}", at); m.grid(f"Tentacle{right}", arm, (e, e, e), f)
    m.part(f"Tentacle{left}", (-at.x, at.y, at.z)); m.grid(f"Tentacle{left}", arm, (e, e, e), MIRROR @ f)
    for q, w, g in DOTS: m.grid(f"Tentacle{right}", q, w, f @ g); m.grid(f"Tentacle{left}", q, w, MIRROR @ f @ g)
