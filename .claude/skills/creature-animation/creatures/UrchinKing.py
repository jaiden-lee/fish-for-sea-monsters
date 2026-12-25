"""UrchinKing, a jolly purple sea urchin in a mossy stone crown. Sheet 03-Sunken-City-150m/19-21.png, row 3."""
# Spines: (degrees from the front toward the side, degrees up, length in studs). The ones in PAIRS are on both sides.
MIDDLE = [(0, 41, 2.1), (0, -44, 2.3), (180, 32, 2.3), (180, 0, 2.6), (180, -42, 2.4)]
PAIRS = [(62, 40, 2.5), (74, 2, 2.6), (55, -40, 2.4), (128, 33, 2.4), (143, -6, 2.4), (125, -42, 2.4), (80, -72, 2.0)]
def spikes():
    """(name, direction, length, degrees around)"""
    out = [(f"Spike{i + 1}", a, e, n) for i, (a, e, n) in enumerate(MIDDLE)]
    for i, (a, e, n) in enumerate(PAIRS): out += [(f"RightSpike{i + 1}", a, e, n), (f"LeftSpike{i + 1}", -a, e, n)]
    for name, a, e, n in out:
        a, e = math.radians(a), math.radians(e); yield name, Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))), n, a
def KIND(r):
    """The body is stiff and bobs. Each spine circles slowly at its base, and the wave travels around the body."""
    fins = []
    for name, d, n, a in spikes():
        across = d.cross(r["Z"]).normalized(); fins.append(r["limb"](name, "Body", d, [(across, 11, 0, 0), (d.cross(across), 9, 0, 1.4)], bones=1, delay=a + 1.6 * d.z))
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=2.3, bob=.28, roll=4, fins=[*fins, r["hinge"]("Crown", "Body", r["Z"], [(r["Y"], 3, 2.0), (r["X"], 2.5, .9)])])


m = StudModel("UrchinKing", [("Lilac", "C76AE0", True), ("Purple", "A544C4", True), ("Violet", "7E2C9E", True), ("Dark", "5B1C78", True), ("Gold", "FFD21E", True), ("GoldDeep", "F5A800", True), ("Stone", "DCC29C", True), ("StoneMid", "BFA282", True),
    ("StoneDeep", "8E7763", True), ("Moss", "8A9A10", True), ("MossDeep", "687608", True), ("Mark", "FFE6C4", True), ("Cheek", "FF8096", True), ("Tongue", "FF5C6C", False), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .4; s = (c, c, c); S = 25
Y = lambda px: (337 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (880 - py) / S
R = (4.1, 4.1, 3.62)
CROWN = Vector((0, -.7, 3.22))

def skin(x, y, z):
    a, y2, z2 = abs(x) / R[0], y / R[1], z / R[2]
    if (a * R[0] - 2.55) ** 2 / .5 + (z + .8) ** 2 / .3 < 1 and y > 0: return "Cheek"
    if a > .6 and any(abs(y + q * c) / .8 + abs(z - c / 2) / 1.15 < 1 for q in (1.5, 5.5)): return "Mark"
    if z > 2 and abs(x) / .9 + abs(y - CROWN.y) / 1.2 < 1: return "Mark"
    lit = .75 * y2 + .75 * z2 - .1 * a + .12 * math.sin(7 * a + 2) * math.sin(6 * z2 + 5 * y2)          # lighter toward the face and the top, in patches
    return "Lilac" if lit > .5 else "Purple" if lit > .02 else "Violet" if lit > -.5 else "Dark"
body = ball((0, 0, 0), R, c, skin, power=2.1)
head = dict(body); m.part("Head", (0, 1.5, 0))                     # all one stiff piece
eyes(m, "Head", head, c, at=(1.9, 3.4, .5), out=(.46, .88, .1), size=1.95)
mouth(m, "Head", head, c, z=-.7, size=.16, pattern=["XXXXXXXXXXX", "XXXXXXXXXXX", "XXXXXXXXXXX", "XXXXXXXXXXX", "XXXTTTTTXXX", "XXTTTTTTTXX", ".XTTTTTTTX.", "..XTTTTTX..", "...XXXXX..."], colors={"T": "Tongue"})
m.grid("Head", head, s)

for name, d, n, _ in spikes():
    # a stepped cone of square blocks, turned as a whole so it points straight out
    out = 1 / math.sqrt(sum((d[k] / R[k]) ** 2 for k in range(3))); base = d * (out - .3); size = n / 6.5
    cells = {(i, j, k): ("Violet" if j >= 0 else "Dark") if i < 3 else "Gold" if j >= 0 else "GoldDeep"
             for i, r in enumerate((2.3, 2.3, 2.3, 2.3, 1.5, 1.5, .5, .5)) for j in range(-2, 3) for k in range(-2, 3) if math.hypot(j, k) <= r}
    f = frame(base, d, (0, 0, 1)); m.part(name, base); m.grid(name, cells, (size, c, c), f @ Matrix.Translation((0, -c / 2, -c / 2)))

# ---- crown: a ring of old stone, tilted back, with a tall front point that holds a gem
def crown(x, y, z):
    r = math.hypot(x, y); a = math.degrees(math.atan2(abs(x), y)); h = math.floor(z / c)
    if h == 0: return 1.45 < r < 2.75
    if not 1.65 < r < 2.5: return False
    if y > 0 and abs(x) < 1.75 - .3 * (h - 3) and h < 8: return True
    return h < 4 or h < 6 and (68 < a < 100 or 135 < a < 162)
def stone(x, y, z):
    h = math.floor(z / c); a = math.degrees(math.atan2(x, y)) % 360
    if y > 0 and y > 1.5 and abs(x) < c * {3: 1, 4: 2, 5: 2, 6: 1}.get(h, 0): return "Lilac" if x < 0 else "Purple"
    for at, low, high, wide in ((62, 0, 2, 30), (95, 3, 6, 12), (200, 0, 3, 22), (305, 0, 2, 24), (280, 3, 6, 14), (12, 6, 9, 13)):
        if abs((a - at + 180) % 360 - 180) < wide - 5 * abs(h - low) * (low == 0) and low <= h < high: return "Moss" if h > low else "MossDeep"
    return "StoneDeep" if h == 0 else "StoneMid" if (int(a // 24) + h // 2) % 3 == 0 else "Stone"
m.part("Crown", CROWN)
m.grid("Crown", solid(crown, (-3, -3, 0), (3, 3, 3.4), c, stone), s, Matrix.Translation(CROWN) @ Matrix.Rotation(math.radians(13), 4, "X"))
