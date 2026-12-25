"""Parasol, a black umbrella jellyfish with a gold star map on its dome and a fringe of aqua eyes. Sheet 07-The-Void-3000m/55-57.png, row 2."""
ARMS = 10
def KIND(r):
    """The stock Jellyfish, slower, with a bigger lift and ten arms."""
    X, Y, Z = r["X"], r["Y"], r["Z"]; J = r["KINDS"]["Jellyfish"]; bell = [f for f in J["fins"] if f["part"] == "Bell"]
    return {**J, "seconds": 3.2, "rise": (1.9, 1.3, r["pulse"]), "bob": .25,
            "fins": bell + [r["limb"](f"Ribbon{i + 1}", "Body", -Z, [(X, 3, 5, .4), (Y, 4, 4, 1.7), (Z, 3, 2, 1)], bones=4, lag=.95, delay=1.2 + (i * 1.9) % 2.6) for i in range(ARMS)]}
m = StudModel("Parasol", [("Night", "2B1A5C", True), ("NightDeep", "221450", True), ("Nebula", "5A32B8", True), ("Star", "C9B6FF", True), ("Purple", "8E44E0", True), ("PurpleDeep", "6F31BE", True), ("Lilac", "B46CF5", True),
    ("Gold", "FFCB4A", True), ("GoldDeep", "EDA52C", True), ("Teal", "1B4F78", True), ("Eye", "2FF0E6", False), ("EyeLight", "C2FFF8", False), ("Slit", "0B2A44", False), ("Blue", "5B7BF0", True), ("Cyan", "3FE9F2", True), ("Core", "3B2080", True)], OUT)
c = .88; s = (c, c, c); S = 15.1
OUTLINE = [(-9, 12.1), (.2, 12.1), (1.0, 12.1), (2.2, 11.2), (3.2, 10.1), (4.4, 8.8), (5.6, 7.2), (6.8, 5.2), (7.6, 3.5), (8.4, 1.8)]     # height, radius
def on(t, v): return next((a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0]) for a, b in zip(t, t[1:]) if a[0] <= v <= b[0]), 0)
def lobe(x, y): a = math.atan2(x, y) / math.tau * 12; return 1 - 2 * abs(a - round(a))       # 1 above an eye, 0 between two
def star(x, y):
    """The gold map, seen from above."""
    i, j = abs(round(x / c)), abs(round(y / c)); p, q = max(i, j), min(i, j); d = abs(p - 9)      # the bell has a middle row of blocks, so points can be sharp
    if p + q < 3 or q == 0 and p < 6 or p == q < 4: return "Gold"
    if d + q < 3 or d == 0 and q < 4 or q == 0 and d < 4: return "Gold"
    if q == 0 and p < 13 or abs(math.hypot(i, j) - 6) < .5: return "GoldDeep"
def bell(x, y, z):
    far, w = math.hypot(x, y), lobe(x, y); low = max(0, min(1, (3.4 - z) / 2.4)); edge = on(OUTLINE, z) + low * 1.1 * w; under = -1.0 + 2.8 * min(1, 1.5 * w)
    if far > edge: return None
    if z < under or far < 9 and z < .9: return "Teal" if 8.6 < far < 11.3 and z > -1.3 else "Core" if far < 8.8 and z > (-.3 if far > 5.4 else -2.2 if far > 3.4 else -3.1) else None
    if z < under + c * 1.02 and far > 10: return "Lilac"
    if z < 1.9 + 1.4 * w: return "Purple"
    got = star(x, y)
    if got: return got
    i, j = abs(round(x / c)), abs(round(y / c)); d = abs(i - 7) + abs(j - 7)
    if d == 0 or (i, j) in ((5, 10), (10, 5), (3, 7), (7, 3)): return "Star"
    if d < 3: return "Nebula"
    return "NightDeep" if int(math.atan2(x, y) / math.tau * 12 + 12) % 2 else "Night"
cells = {(i, j, k): v for i in range(-16, 17) for j in range(-16, 17) for k in range(-4, 9) for v in [bell(i * c, j * c, (k + .5) * c)] if v}
m.part("Bell", (0, 0, 5.0)); m.grid("Bell", cells, s, Matrix.Translation((-c / 2, -c / 2, 0)))

# twelve slit eyes under the scallops
EYE12 = [". . . C C C . . .", ". C C C S L C C .", "C C C C S C C C C", ". C C C S C C C .", ". . . C S C . . .", ". . . . C . . . ."]
q = .45; pick = {"C": "Eye", "S": "Slit", "L": "EyeLight", "T": "Teal"}
for i in range(12):
    a = math.tau * i / 12; out = Vector((math.sin(a), math.cos(a), 0)); f = Matrix((Vector((out.y, -out.x, 0)), Vector((0, 0, 1)), out)).transposed().to_4x4()
    if f.to_3x3().determinant() < 0: f = Matrix((Vector((-out.y, out.x, 0)), Vector((0, 0, 1)), out)).transposed().to_4x4()
    f.translation = out * 11.0 + Vector((0, 0, .25))
    plate = {(u - 4, 2 - r, k): pick[ch] for r, row in enumerate(EYE12) for u, ch in enumerate(row.split()) if ch != "." for k in (0,)}
    m.grid("Bell", plate, (q, q, 1.0), f)

# arms: angular zigzags that spread out and end in a cyan point, with a cyan diamond halfway. They start in front and go around
def bar(part, p, q, w, color, up):
    """A straight square bar from p to q, two blocks thick."""
    d = q - p; n = max(1, round(d.length / (w / 2))); f = frame(p, d, up)
    m.grid(part, {(i, j, k): color for i in range(n) for j in (-1, 0) for k in (-1, 0)}, ((d.length + w * .3) / n, w / 2, w / 2), f @ Matrix.Translation((-w * .15, 0, 0)))
WIDE = (2.2, 2.0, 1.85, 1.75, 1.4, 1.05, .65); TINT = ("PurpleDeep", "PurpleDeep", "Purple", "Purple", "Blue", "Cyan", "Cyan")
for n in range(ARMS):
    a = math.tau * n / ARMS; out = Vector((math.sin(a), math.cos(a), 0)); side = Vector((out.y, -out.x, 0)); flip = -1 if math.sin(a) < -.01 else 1; long = (1, .84)[n % 2]
    path = [(5.6, 0, .3), (6.2, .2, -1.9), (7.7, .7, -3.5), (7.6, -.3, -5.4), (9.1, -.5, -7.9), (9.1, .4, -9.4), (10.0, .5, -10.9), (10.4, 0, -12.9)]
    pts = [out * r + side * t * flip + Vector((0, 0, z * long)) for r, t, z in path]; part = f"Ribbon{n + 1}"; m.part(part, pts[0])
    for p, q, w, color in zip(pts, pts[1:], WIDE, TINT): bar(part, p, q, w, color, out)
    d = (pts[4] - pts[3]).normalized(); f = frame(pts[3].lerp(pts[4], .52), d, side); f.translation += (out - d * out.dot(d)).normalized() * (WIDE[3] / 2 + .1); g = .3
    m.grid(part, {(u, v, 0): "Cyan" for u in range(-4, 4) for v in range(-3, 3) if abs(u + .5) * .6 + abs(v + .5) < 2.9}, (g, g, .3), f)
