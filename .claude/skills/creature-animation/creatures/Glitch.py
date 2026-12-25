"""Glitch, a ghostly glass catfish with a glowing pink skeleton and long whiskers. Sheet 07-The-Void-3000m/55-57.png, row 1."""
def KIND(r):
    """A slow Fish with two long whiskers on each side. They trail in long, late waves."""
    K = r["KINDS"]["Fish"]; limb, pair = r["limb"], r["pair"]; X, Y, Z = r["X"], r["Y"], r["Z"]
    fins = [f for f in K["fins"] if "Whisker" not in f["part"] and "Pelvic" not in f["part"]]
    fins += pair(limb, "Pelvic", "Spine1", -Z, [(X, 8, 6, 1.4), (Y, -6, -4, 2)], bones=2)
    for i in range(3): fins += pair(limb, f"Whisker{'ABC'[i]}", "Head", -Z, [(X, 5, 7, 0), (Y, 4, 6, 1.1)], bones=4, lag=.9, delay=.6 + i * .7)
    return {**K, "fins": fins, "turn": (5, 11, 34), "seconds": 1.9, "bob": .3}
m = StudModel("Glitch", [("Ice", "C4D4FC", True), ("IceLight", "EAF4FF", True), ("Pink", "E07CFB", True), ("PinkDeep", "B845E4", True), ("Cyan", "74F2FF", True), ("Socket", "35127A", False), ("Glow", "FF52F0", False), ("GlowLight", "FFE0FF", False)], OUT)
c = 2.1; s = (c, c, c); NOSE, LOW = 14.2, -4.3      # the front of the face and the bottom of the body
NAMES = {"i": "Ice", "w": "IceLight", "c": "Cyan"}
m.part("Head", (0, 6.5, 0)); m.part("Torso", (0, 0, 0))

# one pale body, with a purple spine along each side of the back half
body = slices([("0330", "i"), ("3330", "i"), ("3553", "i"), ("3553", "i"), ("3553", "w"), ("3333", "i"), ("3333", "i"), ("3333", "i"), ("0330", "i"), ("0110", "i")], NAMES)
for i, j, k in body:
    if j < -5 and k == 2: body[i, j, k] = "PinkDeep"
    if abs(i) == 2 and k == 2 and j in (-3, -4): body[i, j, k] = "Glow"
m.grid("Torso", body, s, at_middle(c, NOSE, LOW))
for n in range(3):                        # three ribs cross the spine
    for k in (1, -1): m.grid("Torso", {(0, 0, 0): "Pink"}, (.7, .85, 2.9 * c), Matrix.Translation((k * 1.5 * c - .35, NOSE - (5.55 + n) * c - .42, LOW + 1.05 * c)))
g = .8; f = Matrix.Translation((2.5 * c - g + .12, NOSE - 2 * c - g + .12, LOW + 2.4 * c))
for q in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "GlowLight"}, (g, g, g), q)
for k in (1, -1):                         # a slanted brow over each eye, then a mouth
    m.grid("Head", {(0, 0, 0): "Socket"}, (1.3, 4.8, 1.0), Matrix.Translation((k * (2.5 * c - .3), NOSE - 3 * c, LOW + 3.0 * c)) @ Matrix.Rotation(-.3, 4, "X") @ Matrix.Translation((-.65, -2.4, -.5)))

m.grid("Head", {(0, 0, 0): "Socket"}, (3.6, .3, .7), Matrix.Translation((-1.8, NOSE - .1, LOW + 1.25 * c)))

# solid pale fins with a cyan edge
for part, rows, front, top, pivot in (("DorsalFin", ["..c", ".ic", "iic"], 4.4, 7, 4), ("Tail", ["..c", ".ic", "ii.", ".ic", "..c"], 9.9, 4.5, 2)):
    y = NOSE - front * c; m.part(part, (0, y - (.3 if part == "Tail" else c), LOW + pivot * c)); m.grid(part, drawn(rows, NAMES), s, at_middle(c, y, LOW + top * c))
both_sides(m, "Fin", (4.8, 4.6, -1.4), drawn_flat(["ic", "ic"], NAMES), (2.5, 2.0, 1.2), frame((4.5, 4.8, -1.0), (.74, -.62, -.24), (0, .1, 1)) @ Matrix.Translation((0, -.9, -.6)))

# whiskers: slim feelers that sweep forward, out and down
w = .75; h = 2.4
for n, at, out in (("A", (2.2, 13.2, -1.4), (.55, .62, -.56)), ("B", (4.2, 9.4, -1.9), (.88, .1, -.46))):
    cells = {(0, -1 - k, 0): "PinkDeep" if k < 2 else "Pink" for k in range(4)}
    both_sides(m, "Whisker" + n, at, cells, (w, h, w), frame(at, Vector(out).cross((0, 0, 1)), -Vector(out)) @ Matrix.Translation((-w / 2, .6, -w / 2)))
