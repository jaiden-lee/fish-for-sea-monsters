"""Veilwing, a purple cosmic manta with crescent moons on its wings, back spikes and twin whip tails. Sheet 07-The-Void-3000m/58-60.png, row 1."""


def KIND(r):
    """A Ray with two whips instead of one tail. The wings beat in slow, wide waves that run out to the tips and a little back."""
    X, Y, Z = r["X"], r["Y"], r["Z"]; wings = r["pair"](r["limb"], "Wing", "Body", X, [(Y, 10, 3.5, 0), (X, 2.5, 1.5, 1.5)], bones=4, lag=.7)
    for w in wings:                       # modeled hanging down, so the beat leans upward: the tips curl above the back
        up = -1 if w["part"] == "RightWing" else 1
        for b in w["bones"]: b["moves"] = [(*q, lambda x, up=up: math.sin(x) + up * .45) if i == 0 and up < 0 else (*q, lambda x: math.sin(x) - .45) if i == 0 else q for i, q in enumerate(b["moves"])]
    whips = [r["limb"](f"{side}Whip", "Body", -Y, [(X, 5, 4, 1.6 + late), (Z, 4, 2.5, late)], bones=4, lag=.8) for side, late in (("Right", 0), ("Left", .35))]
    return dict(spine=["Head", "Body"], axis=X, wave=.25, turn=(3, 2, 2), lobes=None, seconds=3.2, bob=.45, roll=1, fins=[*wings, *whips, r["ripple"]("DorsalFin", "Body", Z, (2, 4, 7))])


m = StudModel("Veilwing", [("Purple", "662199", True), ("PurpleDeep", "551A84", True), ("Dark", "431468", True), ("Violet", "A63DD6", True), ("VioletDeep", "8C30BE", True), ("Lilac", "D08FFB", True),
    ("Cream", "F6E6D8", True), ("CreamDeep", "DEC4B4", True), ("Magenta", "FF35D0", True), ("MagentaDeep", "DB1FB4", True), ("Ink", "25082F", False), ("Glow", "FF2FA8", False), ("Hot", "FFD6F2", False), ("Pearl", "FFF3E6", False), ("White", "FFFFFF", False)], OUT)
c = .5; s = (c, c, c)
def on(table, v):                         # read a value between two entries of a table
    return next((b + (d - b) * (v - a) / (e - a) for (a, b), (e, d) in zip(table, table[1:]) if a <= v <= e), table[0][1] if v < table[0][0] else table[-1][1])
Y = lambda px: (292 - px) / 22.2          # side view pixels to studs
Z = lambda py: (260 - py) / 22.2
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
TY = lambda px: (1200 - px) / 14.5        # top view pixels to studs. The wings are a little wider than on the sheet
TX = lambda off: off / 13

# ---- body: (side view pixel, top, bottom, half width in studs)
rows = [(52, 306, 317, .3), (66, 292, 324, .8), (84, 268, 328, 1.5), (106, 250, 328, 2.1), (135, 240, 324, 2.4), (165, 236, 314, 2.3), (210, 230, 305, 2.2), (260, 226, 298, 2.2), (320, 227, 290, 2.0), (370, 236, 283, 1.6), (408, 247, 279, 1.15), (434, 255, 277, .9)]
LIP = [(52, 300), (75, 293), (112, 291), (140, 279), (165, 270)]        # purple above this line, cream beak and cheeks below
def skin(x, y, z):
    px, py = 292 - y * 22.2, 260 - z * 22.2; ax = abs(x)
    if px < 168: return ("Cream" if py < 311 else "CreamDeep") if py > on(LIP, px) else "Violet" if ax < .5 and px > 70 else "Purple"
    if py > 283: return "Cream" if px < 300 else "Dark"
    top = on([(r[0], r[1]) for r in rows], px)
    if py < top + 26:                     # feathered ridge down the back
        k = ((px - 168) % 48) / 48
        if ax < 1.7 - 1.5 * k: return "Violet" if ax < .5 else "VioletDeep"
    return "Purple"
body = hull([(Y(a), Z(b), Z(t), w) for a, t, b, w in rows], c, skin, power=2.2)
HEAD = Y(178); mid = lambda b: ((b[0] + .5) * c, (b[1] + .5) * c, (b[2] + .5) * c)
head = {b: v for b, v in body.items() if mid(b)[1] > HEAD}; torso = {b: v for b, v in body.items() if b not in head}
m.part("Head", (0, HEAD, Z(275))); m.part("Torso", (0, 0, 0))
EYEBALL = [". . . . . . . D D D", ". . . . . D D D R D", ". . . D D D R R R D", ". D D D R H H R D .", "D D R R H H R R D .", "D D R R R R R D . .", ". D D D D D D . . ."]
eyes(m, "Head", head, c, at=(1.8, Y(106), Z(275)), out=(.76, .6, .2), size=1.75, pattern=[r[::-1] for r in EYEBALL], colors={"D": "Ink", "R": "Glow", "H": "Hot"}, skin="Dark")
spike(m, "Head", (0, Y(60), Z(309)), (0, 1, -.75), 1.5, 1.9, "Cream", steps=4)      # the hooked beak
m.grid("Head", head, s); m.grid("Torso", torso, s)
# brow horns that sweep back over the eyes, cheek fangs and the small spikes on the neck
g = .25
def slab(part, poly, x, color, wide=2):   # a flat upright plate at x, on both sides
    cells = {(i, j, k): v for (_, j, k), v in upright(poly, g, color).items() for i in range(round(x / g), round(x / g) + wide)}; m.grid(part, cells, (g, g, g)); m.grid(part, mirrored(cells), (g, g, g))
g = .5
horn = {(i, j): v for (i, j, _), v in flat([(-.6, -.5), (-.6, .7), (1.2, .9), (3.2, .5), (4.6, 1.3), (3.6, -.2), (2.0, -.6)], g, lambda a, b: "Violet" if b > .2 else "VioletDeep").items()}
f = frame((1.35, Y(92), Z(262)), (.3, -1, .32), (0, 0, 1)); plate = {(i, j, k): v for (i, j), v in horn.items() for k in (0, 1)}
m.grid("Head", plate, (g, g, .4), f); m.grid("Head", plate, (g, g, .4), MIRROR @ f)
slab("Head", P((104, 306), (152, 306), (128, 352)), 1.5, "Cream", 1)
def fin(part, poly, color, half=1): m.grid(part, upright(poly, c, color, half), s)
fin("Head", P((74, 285), (98, 243), (104, 262)), "Violet"); fin("Head", P((112, 260), (156, 222), (156, 250)), "Violet")
fin("Torso", P((160, 246), (200, 206), (202, 240)), "Violet")

# ---- wings: a thin sheet that hangs lower toward the tips
FRONT = [(0, 1080), (33, 1097), (58, 1110), (83, 1128), (108, 1155), (126, 1190), (135, 1228), (138, 1282)]        # pixels out from the middle, pixel along
BACK = [(0, 1292), (14, 1291), (28, 1276), (38, 1274), (52, 1290), (62, 1268), (78, 1252), (98, 1249), (116, 1258), (130, 1272), (138, 1290)]
droop = lambda x: 6.0 * (x / 10.6) ** 1.7
def top_color(x, y):
    px, off = 1200 - y * 14.5, x * 13; dy, dx = y - .5, x - 4.5
    if math.hypot(dy, dx) < 2.62 and math.hypot(dy - .8, dx - .3) > 1.85: return "Cream"
    if any(abs(y - a) < r and abs(x - b) < r for a, b, r in DOTS): return "Cream"
    if 1108 < px < 1160 and abs(off - on([(1108, 30), (1130, 41), (1160, 48)], px)) < 4: return "Cream"
    inner = on([(52, 1262), (62, 1238), (80, 1226), (100, 1226), (118, 1238), (138, 1284)], off)
    if off > 50 and px > inner: return "Violet" if (off - 50) // 15 % 2 else "VioletDeep"
    return "PurpleDeep" if px > on([(20, 1240), (50, 1215), (110, 1180), (138, 1240)], off) else "Purple"
DOTS = [(3.25, 6.75, .3), (1.5, 8.0, .55), (-.5, 8.5, .55), (-2.25, 8.75, .3)]
wing = {}
for i in range(2, 22):
    for j in range(-14, 20):
        x, y = (i + .5) * c, (j + .5) * c; px, off = 1200 - y * 14.5, x * 13
        if off > 138 or not on(FRONT, off) < px < on(BACK, off): continue
        k = round((.8 - droop(x) - .3 * max(0, y - 3)) / c); edge = px - on(FRONT, off) < 30 or off > 130
        wing[i, j, k] = top_color(x, y); wing[i, j, k - 1] = "Cream" if edge else "Dark"
        if off < 95 and 14 < px - on(FRONT, off) and px < on(BACK, off) - 14: wing[i, j, k - 2] = "Cream" if edge else "Dark"
wing = {b: v for b, v in wing.items() if b not in body}
root = sum(mid(b)[1] for b in wing) / len(wing)
m.part("RightWing", (1.5, root, .4)); m.grid("RightWing", wing, s); m.part("LeftWing", (-1.5, root, .4)); m.grid("LeftWing", mirrored(wing), s)

# ---- three swept spikes on the back
m.part("DorsalFin", (0, Y(300), Z(235)))
lit = lambda edge: lambda y, z: "Violet" if in_polygon((y, z), edge) else "PurpleDeep"
fin("DorsalFin", P((205, 236), (238, 192), (270, 170), (310, 156), (364, 147), (332, 166), (310, 190), (300, 236)), lit(P((195, 240), (238, 185), (270, 165), (310, 150), (370, 140), (310, 168), (270, 184), (246, 205), (228, 240))))
fin("DorsalFin", P((296, 236), (300, 212), (330, 195), (398, 187), (368, 206), (352, 240)), lit(P((290, 220), (330, 190), (405, 182), (340, 203), (305, 222))))
fin("DorsalFin", P((350, 244), (362, 232), (385, 224), (426, 222), (402, 236), (394, 254), (360, 254)), lit(P((345, 240), (385, 218), (430, 218), (390, 231), (360, 246))))

# ---- two whip tails with pearl diamonds and a magenta crystal at the end
def whip():
    cells = {}; path = [(-5.6, .75, -.3), (-7.5, .9, -.7), (-9.5, 1.1, -.8), (-11.5, 1.45, -.1), (-13, 1.75, .5)]
    X_, Z_ = [(-a, b) for a, b, _ in path], [(-a, d) for a, _, d in path]
    for j in range(-26, -11):
        y = (j + .5) * c; i, k = round(on(X_, -y) / c), round(on(Z_, -y) / c)
        for a in (-1, 0):
            for b in (-1, 0): cells[i + a, j, k + b] = "Purple" if b == 0 else "PurpleDeep"
        spot[j] = (i, k)
    i, k = spot[-26]
    for n, h in enumerate((1, 1, 2, 2, 2, 1, 1)):
        for a in range(-h, h):
            for b in range(-h, h):
                if abs(a + .5) + abs(b + .5) <= h + (h == 1) * 9: cells[i + a, -27 - n, k + b] = "Magenta" if b >= 0 else "MagentaDeep"
        if h == 1: cells.update({(i + a, -27 - n, k + b): "Magenta" for a in (-1, 0) for b in (-1, 0)})
    return cells
spot = {}; tail = whip(); m.part("RightWhip", (.75, -5.6, -.3)); m.part("LeftWhip", (-.75, -5.6, -.3)); m.grid("RightWhip", tail, s); m.grid("LeftWhip", mirrored(tail), s)
q = .25; DIAMOND = [(-2, 0), (-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 0), (0, 1), (1, 0)]      # along and across, for a thin plate
for j in (-15, -19, -23):
    i, k = spot[j]
    for sx, part in ((1, "RightWhip"), (-1, "LeftWhip")):
        m.grid(part, {(b, a, 0): "Pearl" for a, b in DIAMOND}, (q, q, .1), Matrix.Translation((sx * i * c - q / 2, (j + .5) * c, (k + 1) * c)))
        for side in (1, -1): m.grid(part, {(0, a, b): "Pearl" for a, b in DIAMOND}, (.1, q, q), Matrix.Translation((sx * i * c + (c if side > 0 else -c - .1), (j + .5) * c, k * c - q / 2)))
