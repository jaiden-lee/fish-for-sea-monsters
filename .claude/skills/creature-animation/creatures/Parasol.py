"""Parasol, a black umbrella jellyfish with a gold star map on its dome and a fringe of aqua eyes. Sheet 07-The-Void-3000m/55-57.png, row 2."""
ARMS = 8
def KIND(r):
    """The stock Jellyfish, slower, with a bigger lift."""
    X, Y, Z = r["X"], r["Y"], r["Z"]; J = r["KINDS"]["Jellyfish"]; bell = [f for f in J["fins"] if f["part"] == "Bell"]
    return {**J, "seconds": 3.2, "rise": (1.9, 1.3, r["pulse"]), "bob": .25,
            "fins": bell + [r["limb"](f"Ribbon{i + 1}", "Body", -Z, [(X, 3, 5, .4), (Y, 4, 4, 1.7), (Z, 3, 2, 1)], bones=4, lag=.95, delay=1.2 + (i * 1.9) % 2.6) for i in range(ARMS)]}
m = StudModel("Parasol", [("Night", "2B1A5C", True), ("Nebula", "5A32B8", True), ("Purple", "8E44E0", True), ("PurpleDeep", "6F31BE", True), ("Lilac", "B46CF5", True),
    ("Star", "C9B6FF", True), ("Gold", "FFCB4A", True), ("Eye", "2FF0E6", False), ("Slit", "0B2A44", False), ("Blue", "5B7BF0", True), ("Cyan", "3FE9F2", True)], OUT)
c = 2.2; s = (c, c, c); LOW = -1.0
RADIUS = (5.4, 5.4, 4.5, 3.7, 2.3)        # of each layer in blocks, bottom to top
def skin(i, j, k):
    p, q = max(abs(i), abs(j)), min(abs(i), abs(j)); eye = p == 5 and q < 2 or (p, q) == (4, 3)      # eight eyes around the rim, 3 blocks wide
    if k == 0: return "Eye" if eye else "PurpleDeep"
    if k == 1: return "Lilac" if eye else "Purple"
    if p + q < 2 or p == 4 and q == 0: return "Gold"                             # a small four-pointed star, and four single ones lower down
    return "Star" if (p, q) == (2, 2) else "Nebula" if (p, q) in ((3, 2), (3, 3)) else "Night"
bell = {(i, j, k): skin(i, j, k) for k, r in enumerate(RADIUS) for i in range(-5, 6) for j in range(-5, 6) if math.hypot(i, j) <= r}
m.part("Bell", (0, 0, 5.0)); m.grid("Bell", bell, s, Matrix.Translation((-c / 2, -c / 2, LOW)))
for i in range(8):                        # one dark slit in every eye
    a = math.tau * i / 8; far = 5.5 * c if i % 2 == 0 else 3.5 * c * 2 ** .5 + .75; w = .8
    m.grid("Bell", {(0, 0, 0): "Slit"}, (.3 if i % 2 == 0 else 1.2, w, c * .8), Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((far - (.15 if i % 2 == 0 else 1.2), -w / 2, LOW + c * .1)))

# arms: they lean outward, take one step to the side and end in cyan
w, h = 2.0, 2.9
for n in range(ARMS):
    a = math.tau * (n + .5) / ARMS; out = Vector((math.sin(a), math.cos(a), 0)); side = Vector((out.y, -out.x, 0)) * (1 if out.x > 0 else -1); at = out * 7.4 + Vector((0, 0, LOW + .5)); part = f"Ribbon{n + 1}"; m.part(part, at)
    up = (Z_UP - out * (.12 + .22 * (n % 2))).normalized(); f = Matrix((side.cross(up) if side.cross(up).dot(out) > 0 else up.cross(side), side, up)).transposed().to_4x4(); f.translation = at
    path = [(0, 0), (0, 1), (1, 1), (1, 2), (1, 3)] if n % 2 else [(1, 0), (1, 1), (0, 1), (0, 2), (0, 3)]
    m.grid(part, {(0, x, -1 - z): v for (x, z), v in zip(path, ("PurpleDeep", "Purple", "Lilac", "Blue", "Cyan"))}, (w, w, h), f @ Matrix.Translation((-w / 2, -w, 0)))
