"""Boiler, a giant tube worm with a toothed mouth, a crown of fire petals and lava cracks. Sheet 06-Volcanic-Trench-1500m/49-51.png, row 1."""
PETALS = 12
def petal(i):
    """Where petal i grows, counted clockwise from the top as seen from the front: the direction away from the middle."""
    a = math.tau * i / PETALS; return Vector((math.sin(a), 0, math.cos(a)))
def breathe(x): return -math.cos(x + .5 * math.sin(x))           # opens slowly, closes a little faster
def KIND(r):
    """A worm: slow up and down waves run from the neck to the tail. Petal1 to Petal12: each folds back and opens, and its tip trails. The mouth is stiff."""
    fins = []
    for i in range(PETALS):
        d = petal(i); fold = d.cross(-r["Y"]); f = r["limb"](f"Petal{i + 1}", "Head", d, [(fold, 6, 5, 0), (r["Y"], 2.5, 3, 1.2)], bones=3, lag=.7, delay=.45 * (1 - d.z) + .25 * (i % 2)); f["wave"] = breathe; fins.append(f)
    return dict(spine=["Head", "Body", "Spine1", "Spine2", "Spine3", "Spine4"], axis=r["X"], wave=.95, turn=(5, 9, 22), lobes=None, seconds=2.6, bob=.15, roll=3, fins=fins)


m = StudModel("Boiler", [("Bone", "EED8C9", True), ("BoneDeep", "CDB1A5", True), ("Rock", "5E4A52", True), ("Red", "EF300E", True), ("RedDeep", "B81810", True),
    ("Orange", "FF8A12", True), ("Yellow", "FFC707", True), ("Ember", "FE7010", False), ("Tooth", "FFF3E4", False), ("Dark", "2A060B", False)], OUT)
c = 1.38; FRONT = 9.2; NAMES = {"b": "Bone", "d": "BoneDeep"}
m.part("Head", (0, 6.4, 0)); m.part("Torso", (0, 0, 0))

# body: a round tube in rings, with a mouth cut into the front and a lava crack that zigzags along both sides
rows = ["b", "b", "d", "b", "b", "d", "b", "b", "d", "b", "b", "d", "b", "b"]; body = slices([("35553" if n < 9 else "03330" if n < 13 else "00100", q) for n, q in enumerate(rows)], NAMES, -2)
for i in (-1, 0, 1):
    for k in (-1, 0, 1): del body[i, -1, k]; body[i, -2, k] = "Dark"
for j, k in ((4, 0), (5, 0), (6, 1), (7, 1), (8, 0), (9, 0), (10, -1), (11, -1), (12, 0), (13, 0)):
    for q in (1, -1): body[q * (2 if j < 10 else 1), -j, k] = "Orange"
m.grid("Torso", body, (c, c, c), Matrix.Translation((-c / 2, FRONT, -c / 2)))

# eight teeth that point at the middle of the mouth
for n in range(8):
    a = math.tau * n / 8; out = Vector((math.sin(a), 0, math.cos(a))); long = 1.25 if n % 2 == 0 else 1.6; r = 1.5 * c if n % 2 == 0 else 1.5 * c * 1.3
    m.grid("Head", {(0, 0, 0): "Tooth"}, (long, .62, .62), frame(out * r + Vector((0, FRONT - .45, 0)), -out + Vector((0, .15, 0)), (0, 1, 0)) @ Matrix.Translation((-.1, -.31, -.31)))

# boulders with a glowing spot, between the cracks
for x, y, z, w in ((2.75, 1.3, 2.7, 2.1), (2.5, -4.3, 1.9, 1.6), (2.75, -.6, -2.7, 1.9), (2.1, -5.6, -2.0, 1.5)):
    out = Vector((x, 0, z)).normalized(); f = frame((x, y, z), out, (0, 1, 0))
    for g in (f, MIRROR @ f):
        m.grid("Torso", {(0, 0, 0): "Rock"}, (w * .8, w, w), g @ Matrix.Translation((-w * .4, -w / 2, -w / 2)))
        m.grid("Torso", {(0, 0, 0): "Ember"}, (.3, w * .45, w * .45), g @ Matrix.Translation((w * .4 - .18, -w * .225, -w * .225)))

# crown: petals that lean back. Every second one sits deeper and darker
for i in range(PETALS):
    d = petal(i); back = i % 2; lean = math.radians(46 if back else 26); at = d * 2.7 + Vector((0, 6.3 if back else 7.4, 0)); f = frame(at, d * math.cos(lean) + Vector((0, -math.sin(lean), 0)), d.cross(Vector((0, 1, 0))))
    skin = "RedDeep" if back else "Red"; m.part(f"Petal{i + 1}", at)
    m.grid(f"Petal{i + 1}", {(0, 0, 0): skin, (1, 0, 0): skin, (2, 0, 0): "Orange" if back else "Yellow"}, (1.9, 2.3, .75), f @ Matrix.Translation((0, -1.15, -.375)))
