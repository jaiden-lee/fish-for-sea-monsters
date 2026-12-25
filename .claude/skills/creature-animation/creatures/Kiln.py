"""Kiln, a horned and striped lionfish with big spiny fins. Sheet 06-Volcanic-Trench-1500m/46-48.png, row 3."""
KIND = "Fish"
m = StudModel("Kiln", [("Red", "E01A1E", True), ("RedDeep", "B31226", True), ("Maroon", "841830", True), ("Orange", "FC6A10", True), ("Cream", "F6D9B4", True), ("Bone", "FDDEAC", True),
    ("Ink", "1C1018", False), ("Amber", "FFA800", False), ("Maw", "4A0C16", False), ("Tooth", "FFF0D2", False)], OUT)
c = 1.35; NOSE, LOW = 11.3, -3.1         # LOW: the bottom of the body
NAMES = {"r": "Red", "d": "RedDeep", "m": "Maroon", "o": "Orange", "c": "Cream", "b": "Bone", "a": "Amber", "k": "Maw"}
m.part("Head", (0, 7, 0)); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, -6.2, 0)); m.part("DorsalFin", (0, 1.5, 2.2))

# head and body in one grid: a snout over an open mouth and a heavy jaw, then one stripe per slice
body = slices([("0303", "ooko"), ("3535", "oakc"), ("3555", "rarc"), ("3555", "rrdc"), ("3333", "ddmm"), ("3333", "c"), ("3333", "d"), ("3333", "c"), ("3333", "d"), ("3330", "c"), ("0330", "d"), ("0110", "c")], NAMES)
for i in (-1, 0, 1): body[i, -1, 0] = "Cream"
m.grid("Torso", body, (c, c, c), at_middle(c, NOSE, LOW))


def pair_of(part, cells, scale, f):
    for g in (f, MIRROR @ f): m.grid(part, cells, scale, g)
def block(part, name, size, at): pair_of(part, {(0, 0, 0): name}, size, Matrix.Translation(Vector(at) - Vector(size) / 2))

# face: a slit on each amber eye under a slanted brow, two long fangs, and tusks on the jaw
EYE = LOW + 2.5 * c
block("Head", "Ink", (.42, .42, 1.1), (2.5 * c - .15, NOSE - c - .15, EYE - .05))
pair_of("Head", {(0, j, 0): "Red" for j in range(2)}, (1.1, 1.7, .6), frame((2.55, NOSE - 2 * c, EYE + .95), (1, .3, 0), (-.3, .93, -.42)) @ Matrix.Translation((-.55, -1.7, -.3)))
block("Head", "Tooth", (.62, .62, 1.7), (1.35, NOSE + .1, LOW + 1.45 * c)); block("Head", "Tooth", (.7, .7, 1.6), (2.6, NOSE - c - .05, LOW + 1.4 * c))
# horns: out to the side, then up and back
pair_of("Head", {(0, 0, 0): "Bone", (1, 0, 0): "Bone", (1, 1, 0): "Bone", (1, 2, 0): "Bone", (1, 3, 0): "Bone"}, (1.05, 1.35, 1.05), frame((1.5, 6.6, 1.9), (1, -.15, .15), (.12, -.62, 1)))

# fins: fans of separate striped rays with bone tips
def ray(part, f, turn, start, n, size, lift=0.):
    """One ray of a fan. turn: degrees up from the way the fan points. lift: keeps neighbors out of each other's plane."""
    long, wide, thick = size; colors = ("Maroon", "Orange", "Red", "Bone") if n == 4 else ("Orange", "Red", "Bone")
    m.grid(part, {(i, 0, 0): colors[i] for i in range(n)}, size, f @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation((start, -wide / 2, -thick / 2 + lift)))
for n, (y, turn, long) in enumerate(((4.6, 88, 1.95), (2.9, 74, 2.0), (1.1, 62, 1.95), (-.5, 50, 1.8), (-1.75, 36, 1.65))): ray("DorsalFin", frame((0, y, LOW + 4 * c - .4), (0, -1, 0), (0, 0, 1)), turn, 0, 4, (long, 1.05, 1.0))
for n, turn in enumerate((52, 18, -18, -52)): ray("Tail", frame((0, -4.6, -.4), (0, -1, 0), (0, 0, 1)), turn, .6, 3, (2.5, 1.5, 1.0), .06 * (n % 2))
for side, k in (("Right", 1), ("Left", -1)): m.part(side + "Fin", (k * 2, 5.3, -1.3))
for n, turn in enumerate((48, 16, -16, -48)):
    f = frame((1.3, 5.2, -.9), (.88, -.47, 0), (0, 0, 1))
    for side, g in (("Right", f), ("Left", MIRROR @ f)): ray(side + "Fin", g, turn, .7, 4, (2.15, 1.75, .8), .06 * (n % 2))
