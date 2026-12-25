"""Gilt, a coin-shaped butterflyfish with a gold labyrinth on its sides. Sheet 03-Sunken-City-150m/19-21.png, row 1."""
KIND = "Fish"
m = StudModel("Gilt", [("Blue", "1848D0", True), ("BlueDeep", "0F36AC", True), ("Gold", "FFD008", True), ("GoldDeep", "F5AE00", True), ("Cream", "FFE8C0", True), ("CreamDeep", "F6D5A0", True),
    ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .25; s = (c, c, c); S = 35.6
Y = lambda px: 5 - (px - 189) / S        # sheet pixels to studs, side view
Z = lambda py: (266.8 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]

# The labyrinth, as rectangles of blocks on the side: first and last column (0 at the nose), first and last row (0 at the top).
MAZE = [(13, 24, 2, 3), (13, 14, 2, 8), (13, 18, 7, 8), (17, 18, 5, 8), (17, 25, 5, 6), (25, 26, 6, 7), (26, 27, 7, 16), (25, 26, 16, 18), (23, 25, 18, 19), (28, 30, 11, 12),
        (19, 23, 9, 10), (19, 19, 9, 13), (19, 20, 13, 13), (22, 23, 9, 16), (17, 23, 15, 16), (17, 18, 15, 20), (11, 18, 19, 20), (11, 12, 19, 23)]
BAND = [8, 8, 8, 8, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 8, 8, 8, 7, 7, 7, 7, 8, 9, 9]            # where the gold stripe behind the face starts, row by row
FACE = [0, 0, 0, 0, 5, 5, 6, 6, 7, 7, 7, 7, 7, 7, 6, 6, 5, 5, 4, 4, 0, 0, 0, 0]            # the face is cream up to this column
def skin(x, y, z):
    col, row = math.floor((5 - y) / c), min(23, max(0, math.floor((3 - z) / c)))
    if col < FACE[row]: return "Cream" if row < 16 else "CreamDeep"
    if col < BAND[row] - 1 and abs(x) < c * {2: 1, 3: 2, 4: 3, 5: 4, 6: 5, 18: 4, 19: 3, 20: 2, 21: 1}.get(row, 0): return "Cream" if row < 9 else "CreamDeep"      # the face narrows to a point
    if BAND[row] <= col < BAND[row] + 2: return "Gold" if row < 15 else "GoldDeep"
    if abs(x) > 1.05 and any(a <= col <= b and t <= row <= u for a, b, t, u in MAZE): return "Gold" if row < 15 else "GoldDeep"
    if abs(x) < c * 2 and col > BAND[row] and z > 0: return "Gold"
    return "Blue" if row < 15 else "BlueDeep"
rows = [(189, 264, 294, .5), (200, 252, 304, .72), (215, 226, 318, 1.0), (235, 200, 335, 1.4), (262, 175, 353, 1.8), (300, 163, 367, 2.12), (340, 160, 372, 2.2), (380, 166, 369, 2.1),
        (410, 180, 360, 1.85), (435, 203, 341, 1.4), (450, 232, 314, .95), (458, 246, 298, .6)]
body = hull([(Y(a), Z(b), Z(t), w) for a, t, b, w in rows], c, skin, power=2.15)
CUT = 2.9
head = {b: v for b, v in body.items() if (b[1] + .5) * c > CUT}; torso = {b: v for b, v in body.items() if b not in head}
m.part("Head", (0, CUT, 0)); m.part("Torso", (0, 0, 0))
eyes(m, "Head", head, c, at=(1.25, Y(231), Z(256)), out=(.8, .6, .04), size=1.55)
mouth(m, "Head", head, c, z=Z(282), pattern=["X........X", "XX......XX", ".XXXXXXXX.", "...XXXX..."], size=.1)
m.grid("Head", head, s); m.grid("Torso", torso, s)

def fin(name, pivot, poly, color): m.part(name, pivot); m.grid(name, upright(poly, c, color), s)
def patched(patch, origin, step):
    """Gold fin rays with a blue patch, which has rays of its own."""
    gold, blue, inside = rays(origin, step, "Gold", "GoldDeep"), rays(origin, step, "Blue", "BlueDeep"), P(*patch)
    return lambda y, z: (blue if in_polygon((y, z), inside) else gold)(y, z)
fin("Tail", (0, Y(452), Z(270)), P((440, 250), (456, 238), (478, 212), (500, 190), (516, 190), (533, 212), (546, 245), (546, 287), (533, 322), (516, 346), (500, 346), (478, 324), (456, 300), (440, 290)),
    patched([(430, 268), (460, 250), (506, 208), (521, 240), (526, 270), (521, 300), (506, 330), (460, 288)], (Y(415), Z(269)), 9))
fin("DorsalFin", (0, Y(365), Z(168)), P((262, 180), (280, 150), (305, 130), (335, 117), (370, 109), (420, 116), (455, 145), (464, 172), (460, 198), (446, 224), (420, 215), (360, 180)),
    patched([(361, 175), (387, 128), (408, 131), (430, 143), (449, 176), (424, 200), (390, 190)], (Y(330), Z(260)), 9))
fin("BellyFin", (0, Y(385), Z(362)), P((300, 358), (325, 386), (360, 397), (400, 394), (440, 372), (453, 345), (450, 325), (440, 310), (400, 340)),
    patched([(400, 345), (430, 330), (441, 342), (430, 362)], (Y(350), Z(290)), 10))
side = flat([(0, -.25), (0, .25), (.7, .7), (1.5, 1.05), (2.1, .95), (2.45, .5), (2.45, -.3), (2.1, -.85), (1.5, -1.0), (.7, -.6)], c, rays((-.5, 0), 13, "Gold", "GoldDeep"))
both_sides(m, "Fin", (1.75, Y(278), Z(288)), side, (c, c, .2), frame((1.7, Y(276), Z(288)), (.86, -.51, 0), (0, 0, 1)))
