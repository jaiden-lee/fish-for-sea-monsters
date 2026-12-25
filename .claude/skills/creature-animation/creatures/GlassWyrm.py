"""Glass Wyrm, an ice blue crystal dragon with antlers, rune plates and long white whiskers. Sheet 07-The-Void-3000m/61-63.png, row 3."""


def KIND(r):
    """The shared Serpent swim, plus one stiff bone for the antlers. They reach far back over the body, so without it they would bend with the spine."""
    k = r["KINDS"]["Serpent"]; return {**k, "seconds": 2.4, "bob": .2, "fins": [*k["fins"], r["hinge"]("Antlers", "Head", r["Z"], [(r["X"], 1, 1.2)])]}


m = StudModel("GlassWyrm", [("Ice", "D8F2FF", True), ("Sky", "9AD8FA", True), ("Blue", "3C93E4", True), ("Lilac", "B79AF6", True), ("Whisker", "F6F5FF", True), ("WhiskerDeep", "CFCFEC", True),
    ("Rune", "F4FCFF", False), ("Ink", "101A3C", False), ("Yellow", "FFD01C", False)], OUT)
c = 1.6; s = (c, c, c); NOSE, LOW = 16, -2.4
NAMES = {"i": "Ice", "s": "Sky", "b": "Blue", "l": "Lilac", "w": "Whisker"}
m.part("Head", (0, 8.3, 0)); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, -11.0, 0))
def box(part, size, f, color): m.grid(part, {(0, 0, 0): color}, size, f @ Matrix.Translation([-q / 2 for q in size]))

# head and body: clean bands of two blues, two slices each
body = slices([("0030", "i"), ("0033", "iiis"), ("0553", "iiss"), ("3553", "iiss"), ("3553", "iiss"), *[("0333", v) for v in "bbssbbssbb"], ("0131", "s"), ("0131", "s")], NAMES)
for i, j, k in body:
    if abs(i) == 2 and k == 2 and j in (-3, -4): body[i, j, k] = "Yellow"
m.grid("Torso", body, s, at_middle(c, NOSE, LOW))
for k in (1, -1):                         # a brow that sweeps back, a nostril and a fang
    box("Head", (1.2, 4.6, 1.0), Matrix.Translation((k * 3.9, NOSE - 3.1 * c, LOW + 3.0 * c)) @ Matrix.Rotation(-.36, 4, "X"), "Blue")
    box("Head", (.6, .3, .5), Matrix.Translation((k * 1.2, NOSE, LOW + 1.6 * c)), "Ink"); box("Head", (.9, .9, 1.8), Matrix.Translation((k * 1.6, NOSE - .7, LOW + .75 * c)), "Rune")

# one row of crystal spikes on the back: squares standing on a corner
for n, y in enumerate((6.4, 3.2, 0, -3.2, -6.4)):
    r = 3.0 - .2 * n; box("Torso", (1.2, r, r), Matrix.Translation((0, y, 2.75)) @ Matrix.Rotation(math.radians(45), 4, "X"), "Ice")
both_sides(m, "Fin", (2.2, 6.0, -1.4), drawn_flat(["ss.", ".ss"], NAMES), (1.9, 1.5, 1.0), frame((2.0, 6.2, -1.4), (.62, -.58, -.52), (0, .65, .75)) @ Matrix.Translation((0, 0, -.5)))
t = 2.3; m.grid("Tail", drawn(["..l", ".ll", "lll", ".ll", "..l"], NAMES), (t, t, t * .8), at_middle(t, -10.9, 2.5 * t * .8))      # a solid lilac fan

# antlers: a trunk that forks in two
m.part("Antlers", (0, 9.8, 2.4)); f = frame((1.9, 9.8, 2.6), (.5, -.42, .76), (.8, .2, -.42)) @ Matrix.Translation((-.5, -.8, -.7))
ANTLER = {(0, 0, 0): "Sky", (1, 0, 0): "Sky", (2, 0, 0): "Sky", (3, 0, 0): "Lilac", (4, 0, 0): "Lilac", (1, 1, 0): "Sky", (1, 2, 0): "Lilac"}
for q in (f, MIRROR @ f): m.grid("Antlers", ANTLER, (2.2, 2.0, 1.6), q)

# whiskers: long white lines that start at the nose, step outward and trail back
at = (1.8, 15.2, -.4); WHISKER = [(0, 0), (0, 1), (1, 1), (2, 1), (2, 2), (3, 2), (4, 2)]
both_sides(m, "Whisker", at, {(a, b, 0): "WhiskerDeep" if a > 2 else "Whisker" for a, b in WHISKER}, (2.3, 1.4, 1.0), frame(at, (.12, -.98, -.12), (1, 0, 0)) @ Matrix.Translation((-1.0, -.6, -.55)))
