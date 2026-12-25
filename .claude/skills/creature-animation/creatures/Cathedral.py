"""Cathedral, a giant clam with stained-glass shells, a sleepy pink face and a golden pearl. Sheet 03-Sunken-City-150m/22-24.png, row 3."""
CLOSE, OPEN = 14, 34                     # degrees. The lid is modeled OPEN degrees open, so it never reaches the pearl or the mantle
def KIND(r):
    """The Clam kind with the same bones, but the lid closes less than halfway."""
    return {**r["KINDS"]["Clam"], "seconds": 2.4, "fins": [r["hinge"]("TopShell", "Body", r["Y"], [(r["X"], CLOSE, 0, r["clap"])]), r["hinge"]("Pearl", "Body", r["Z"], [(r["Y"], 4, .8), (r["X"], 3, 0)])]}


m = StudModel("Cathedral", [("Blue", "1A50DC", True), ("Night", "123A9E", True), ("Azure", "1E86F6", True), ("Sky", "19C6FF", True), ("Gold", "FFCE12", True), ("Shell", "FFEBC2", True), ("Mantle", "C966DE", True),
    ("Pink", "FF8FC0", True), ("Cheek", "FF6C86", False), ("Shine", "FFF2A6", True), ("Ink", "14183A", False)], OUT)
c, h = 1.08, 1.1; BACK = -4.5 * c; R = range(-4, 5)
RIM = {(i, j) for i in R for j in R if abs(i) + abs(j) < 7}                  # seen from above: 9 blocks across with cut corners
DOME = {(i, j) for i, j in RIM if max(abs(i), abs(j)) < 4 and abs(i) + abs(j) < 6}
WAVE = [(i, j) for i in range(-5, 6) for j in range(-5, 6) if (abs(i), j) in ((0, 5), (2, 5))]      # blocks that stick out, so the front edge looks scalloped
def glass(i, j):
    i = abs(i)
    if i == abs(j) == 0 or i == 0 and abs(j) > 1 or j == 0 and i > 1 or i == abs(j) == 1: return "Gold"
    if i + abs(j) == 1: return "Night"
    return "Blue" if i + abs(j) == 5 or i == abs(j) else "Sky" if i > abs(j) else "Azure"
def stripe(i, j): return "Gold" if i * j == 0 or abs(i) == 2 and abs(j) == 3 else "Azure" if (i + j) % 4 else "Blue"

# bottom shell, with the purple mantle lying in it
low = {(i, j, 0): stripe(i, j) for i, j in DOME}; low.update({(i, j, -1): "Gold" if i * j == 0 else "Night" for i, j in DOME if max(abs(i), abs(j)) < 3 and abs(i) + abs(j) < 4}); low.update({(i, j, 1): "Mantle" if (i, j) in DOME else "Shell" for i, j in RIM}); low.update({(i, j, 1): "Shell" for i, j in WAVE})
place = Matrix.Translation((-c / 2, -c / 2, -2 * h)); m.part("Torso", (0, 0, -1)); m.grid("Torso", low, (c, c, h), place)

# top shell: a hollow lid built flat, then tilted open around the hinge at the back
lid = {(i, j, 0): "Shell" for i, j in RIM - DOME}; lid.update({(i, j, 1): glass(i, j) for i, j in DOME}); lid.update({(i, j, 0): "Shell" for i, j in WAVE}); lid.update({(i, j, 2): glass(i, j) for i, j in DOME if max(abs(i), abs(j)) < 3 and abs(i) + abs(j) < 4})
tilt = Matrix.Translation((0, BACK, 0)) @ Matrix.Rotation(math.radians(OPEN), 4, "X") @ Matrix.Translation((-c / 2, -c / 2 - BACK, 0))
m.part("TopShell", (0, BACK, 0)); m.grid("TopShell", lid, (c, c, h), tilt)

# the face: a pink bun with closed happy eyes, cheeks and the pearl
m.part("Pearl", (0, 0, -.1)); b = 1.1; FRONT = 2.2
face = {(i, -1 - j, k): "Pink" for i in range(-2, 3) for j in range(2) for k in range(2) if abs(i) < 2 or j + k == 0}
for i in (-2, 2): face[i, -1, 0] = "Cheek"
m.grid("Pearl", face, (b, b, b), Matrix.Translation((-b / 2, FRONT, -.1)))
a = .3; eye = {(0, 0, 0): "Ink", (1, 0, 0): "Ink", (2, 0, 0): "Ink", (0, 0, -1): "Ink", (2, 0, -1): "Ink"}
f = Matrix.Translation((.62, FRONT - .02, 1.3))
for g in (f, MIRROR @ f): m.grid("Pearl", eye, (a, .1, a), g)
m.grid("Pearl", {(0, 0, 0): "Gold"}, (1.5, 1.5, 1.5), Matrix.Translation((-.75, FRONT - .2, -.2))); m.grid("Pearl", {(0, 0, 0): "Shine"}, (.5, .5, .5), Matrix.Translation((.3, FRONT + .85, .85)))
