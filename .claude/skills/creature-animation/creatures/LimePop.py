"""LimePop, a round pufferfish with cream spikes, dark spots and pink lips. Sheet 01-Coral-Reef-0m/07-09.png, row 2."""
KIND = "Puffer"
m = StudModel("LimePop", [("Lime", "B6E111", True), ("LimeDeep", "99C503", True), ("Spot", "4A9A22", True), ("Belly", "F2E6A8", True), ("Spike", "FEECC3", True), ("SpikeDeep", "F0D09A", True),
    ("Cheek", "FE8F92", True), ("Lip", "FE8088", False), ("LipDeep", "EE5E70", False), ("Mouth", "6B1420", False), ("Tongue", "E8455C", False), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .2; s = (c, c, c); S = 50
Y = lambda px: (343 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (562 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
R = (2.2, 2.6, 2.28)                     # the round body's half width, half length and half height
def surface(d): k = sum((abs(d[i]) / R[i]) ** 2.1 for i in range(3)) ** (-1 / 2.1); return Vector(d) * k
def on(px, py): y, z = Y(px), Z(py); return (R[0] * max(0, 1 - abs(y / R[1]) ** 2.1 - abs(z / R[2]) ** 2.1) ** (1 / 2.1), y, z)      # a side view point, on the skin

top = lambda x, y: (x, y, R[2] * max(0, 1 - (x / R[0]) ** 2.1 - abs(y / R[1]) ** 2.1) ** (1 / 2.1))                                   # and a top view point
SPOTS = [(top(0, 2.05), .36)] + [(top(.8, y), .38) for y in (1.5, .45, -.75, -1.75)] + [(on(*p), .4) for p in ((308, 494), (378, 490), (359, 526), (415, 518), (442, 556))] + [(on(*p), .36) for p in ((265, 621), (333, 634), (415, 628))]
CHEEK = on(291, 570)
def skin(x, y, z):
    p = Vector((abs(x), y, z))
    if (p - Vector(CHEEK)).length < .46: return "Cheek"
    if any((p - Vector(a)).length < r for a, r in SPOTS): return "Spot"
    return "Belly" if z < -.05 - .5 * smoothstep((.2 - y) / 2) else "Lime"
def smoothstep(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
body = ball((0, 0, 0), R, c, skin, power=2.1); PIVOT = Y(295)
head = {b: v for b, v in body.items() if (b[1] + .5) * c > PIVOT}; torso = {b: v for b, v in body.items() if b not in head}
m.part("Head", (0, PIVOT, 0)); m.part("Torso", (0, 0, 0))
eyes(m, "Head", head, c, at=(1.6, Y(266), Z(532)), out=(.79, .55, .24), size=1.17)
for plate, *_ in m.parts["Head"][1][-2:]:  # only the front of each eye is white: its thick edge looks like skin
    for b in plate: plate[b] = plate[b] if b[2] == 0 else "Lime"
e = .15; lips = {}                       # a puckered ring with an open mouth inside
for r, row in enumerate([".LLLLLL.", "LLLLLLLL", "LLMMMMLL", "LLMMMMLL", "LLMTTMLL", "LLLLLLLL", ".DDDDDD."]):
    for i, ch in enumerate(row):
        for j in range(-5, 0):
            if ch != "." and not (ch in "MT" and j > -3) and not (j == -1 and (r in (0, 6) or i in (0, 7))): lips[i - 4, j, 3 - r] = {"L": "Lip", "D": "LipDeep", "M": "Mouth", "T": "Tongue"}[ch]
m.grid("Head", lips, (e, e, e), Matrix.Translation((0, 3.0, -.02)))
m.grid("Head", head, s); m.grid("Torso", torso, s)

square = {(i, j, 0): "Spike" for i in (-1, 0) for j in (-1, 0)}; base = {b: "SpikeDeep" for b in square}      # each spike is a small stepped pyramid
for d in [(0, .05, 2), (0, 1.7, 1.75), (0, -1.5, 1.8), (0, 1.9, -1.35), (0, -1.9, -1.35), (1.15, -.1, 1.85), (1.9, .15, 1.1), (1.15, -1.95, 1), (.9, .6, -1.9), (.9, -.8, -1.9), (1.8, -.7, -1.25)]:
    for x in ([1, -1] if d[0] else [1]):
        at = surface((d[0] * x, d[1], d[2])); n = Vector([at[i] / R[i] ** 2 for i in range(3)]).normalized()
        a = n.cross(Vector((0, 1, 0)) if abs(n.y) < .8 else Vector((1, 0, 0))).normalized(); f = Matrix((a, n.cross(a), n)).transposed().to_4x4(); f.translation = at
        for wide, low, high in ((.68, -.22, .16), (.46, .16, .4), (.24, .4, .66)):
            m.grid("Head" if at.y > PIVOT else "Torso", dict(base if low < 0 else square), (wide / 2, wide / 2, high - low), f @ Matrix.Translation((0, 0, low)))

m.part("Tail", (0, Y(472), Z(563))); m.grid("Tail", upright(P((452, 540), (472, 530), (495, 508), (512, 501), (527, 512), (539, 543), (539, 580), (525, 610), (510, 619), (490, 608), (468, 594), (452, 586)), c, rays((Y(425), Z(562)), 9, "Lime", "LimeDeep")), s)
side = flat([(-.3, -.3), (-.3, .3), (.1, .42), (.65, .78), (1.15, .88), (1.5, .6), (1.6, 0), (1.45, -.55), (1.1, -.85), (.6, -.72), (.1, -.4)], c, rays((-.7, 0), 11, "Lime", "LimeDeep"))
both_sides(m, "Fin", (2.1, Y(340), Z(580)), side, (c, c, .15), frame((2.08, Y(340), Z(580)), (.78, -.62, -.02), (-.1, -.1, 1)))
