"""Vaultkeeper, a giant crab under a bronze temple dome, with stone columns for claws. Sheet 03-Sunken-City-150m/25-27.png, row 3."""
KIND = "Crab"
m = StudModel("Vaultkeeper", [("Bronze", "B47338", True), ("BronzeDeep", "8E5528", True), ("Amber", "E29A32", True), ("Gold", "FBBE27", True), ("Green", "3F9687", True), ("GreenDeep", "2F7A6E", True),
    ("Cream", "FBE1B1", True), ("CreamDeep", "DFBB82", True), ("Groove", "C99F62", False), ("Window", "FFE81E", False), ("Cheek", "FF8A6E", True), ("White", "FFFFFF", False), ("Ink", "14183A", False),
    ("Mouth", "8E2A36", False), ("Tongue", "FF7A6B", False), ("Lid", "FBE1B1", False)], OUT)
c = .4; s = (c, c, c)

# the temple, in square layers from the bottom rim up: (radius, color)
def wall(row):
    def color(x, y, z):
        a = math.degrees(math.atan2(y, x)) % 30; d = abs((a + 15) % 30 - 15) * math.radians(3.4)          # twelve windows, and how far this block is from the nearest one
        return "Window" if d < .4 and row < 2 else "Bronze" if d < .82 else "BronzeDeep"
    return color
def dome(x, y, z): return "Amber" if abs(abs(x) - abs(y)) < .5 else "Green"
def columns(x, y, z): return "BronzeDeep" if .4 < min(abs(x), abs(y)) < .8 or max(abs(x), abs(y)) < .8 else "Cream"
LAYERS = [(3.85, "Bronze"), (3.6, "Amber"), (3.35, wall(0)), (3.35, wall(1)), (3.35, wall(2)), (3.6, "Bronze"), (3.85, "Amber"),
          (3.4, dome), (3.4, dome), (3.3, dome), (2.8, dome), (2.1, dome), (1.45, "Amber"), (1.05, columns), (1.05, columns), (1.3, "Amber"), (.85, "Gold"), (.45, "Gold")]
shell = {}
for k, (r, color) in enumerate(LAYERS): shell.update(solid(lambda x, y, z: math.hypot(x, y) < r, (-r, -r, k * c), (r, r, (k + 1) * c - .01), c, color))
under = solid(lambda x, y, z: math.hypot(x, y) < 2.9 + .5 * z, (-3, -3, -1.6), (3, 3, -.01), c, lambda x, y, z: "GreenDeep" if z > -.8 else "BronzeDeep")
torso = {**shell, **under}

# a wreath on each side of the dome, where its lower steps are flush. Half of it is drawn, from the middle out
WREATH = [".....X.", "...X.XX", "..XX..X", "..X.XX.", "X..XXX.", "X.XX..."]
wreath = {(a, 0, 5 - r): "Gold" for r, row in enumerate(WREATH) for i, ch in enumerate(row) if ch == "X" for a in (i, -1 - i)}

# face
def face(x, y, z): return "Cheek" if (abs(x) - 1.75) ** 2 + (z + .75) ** 2 < .33 and y > 2.4 else "CreamDeep" if z < -1.6 else "Cream"
head = hull([(4.4, -1.55, .25, 1.45), (4.0, -1.85, .4, 1.9), (3.2, -2.0, .4, 2.15), (2.0, -2.0, .2, 2.1), (1.6, -1.8, 0, 1.8)], c, face, power=3)
head = {b: v for b, v in head.items() if b not in shell}; torso = {b: v for b, v in torso.items() if b not in head}
m.part("Head", (0, 2.6, -.6)); m.part("Torso", (0, 0, 0))
eyes(m, "Head", head, c, at=(1.0, 4.2, -.25), out=(.3, 1, .02), size=1.4, skin="Lid")
mouth(m, "Head", head, c, z=-1.1, pattern=["X......X", "XXXXXXXX", ".XTTTTX.", "..XTTX.."], colors={"T": "Tongue"}, size=.13)
m.grid("Head", head, s); m.grid("Torso", torso, s)
for turn in (0, 1, 3): m.grid("Torso", wreath, (c / 2, .1, c / 2), Matrix.Rotation(turn * math.pi / 2, 4, "Z") @ Matrix.Translation((0, 8 * c - .01, 7 * c)))

# legs: green, then cream, then a green point
b = .44
def leg_skin(root):
    def color(x, y, z):
        d = math.hypot(x - root[0], y - root[1]); return "GreenDeep" if z < -3.0 else "Green" if z < -2.1 or d < 1.15 else "CreamDeep" if z < -1.75 else "Cream"
    return color
for n, pts in enumerate(([(2.3, 1.5, -.7, .6), (3.75, 1.9, -.7, .74), (4.5, 2.15, -1.6, .66), (4.75, 2.25, -2.5, .56), (4.8, 2.3, -3.7, .28)],
                         [(2.6, -.6, -.7, .6), (3.95, -1.0, -.7, .74), (4.7, -1.25, -1.6, .66), (4.95, -1.3, -2.5, .56), (5.0, -1.35, -3.7, .28)],
                         [(1.6, -2.3, -.7, .6), (2.3, -3.5, -.7, .74), (2.7, -4.2, -1.6, .66), (2.85, -4.45, -2.5, .56), (2.9, -4.5, -3.7, .28)]), 1):
    leg = tube(pts, b, leg_skin(pts[0])); m.part(f"RightLeg{n}", pts[0][:3]); m.grid(f"RightLeg{n}", leg, (b, b, b))
    m.part(f"LeftLeg{n}", (-pts[0][0], *pts[0][1:3])); m.grid(f"LeftLeg{n}", mirrored(leg), (b, b, b))

# claws: a standing column with scrolls. One finger grows out of the top, the other out of the foot and snaps
g = .38; F = Matrix.Translation((4.2, 4.75, -1.75)) @ Matrix.Rotation(math.radians(9), 4, "Y")
def shaft(x, y, z): return "CreamDeep" if (math.floor(x / g) if abs(y) >= abs(x) else math.floor(y / g)) % 2 else "Cream"
col = {}
for k in range(12):
    if k < 2: col.update(solid(lambda x, y, z: math.hypot(x, y) < 1.42 and max(abs(x), abs(y)) < 1.4, (-1.5, -1.5, k * g), (1.5, 1.5, (k + 1) * g - .01), g, "Amber" if k else "Bronze"))
    elif k < 8: col.update(solid(lambda x, y, z: math.hypot(x, y) < 1.2, (-1.2, -1.2, k * g), (1.2, 1.2, (k + 1) * g - .01), g, shaft))
    else:                                                                                   # the capital: a slab with a scroll under each corner
        w = (3 if k == 11 else 4) * g - .01
        col.update(solid(lambda x, y, z: abs(x) + abs(y) < 2.8 and (k > 9 or min(abs(x), abs(y)) > 2 * g or max(abs(x), abs(y)) < 3 * g), (-w, -w, k * g), (w, w, (k + 1) * g - .01), g, "Cream"))
top = tube([(0, .8, 3.6, .62), (0, 2.0, 3.55, .62), (0, 2.8, 3.0, .48), (0, 3.1, 2.3, .24)], g, "Cream"); low = tube([(0, 1.0, .55, .55), (0, 1.9, .45, .62), (0, 2.65, .8, .48), (0, 2.95, 1.35, .24)], g, "Cream")
col = {**top, **col}; low = {q: v for q, v in low.items() if q not in col}
SCROLL = ["XXXXX", "X...X", "X.X.X", "X.XXX", "X...."]
arm = tube([(2.3, 1.9, -.8, .7), (3.2, 2.9, -.55, .74), (4.15, 3.7, -.05, .8)], b, lambda x, y, z: "Bronze" if y > 3.35 else "GreenDeep" if y > 2.9 else "Green")
q = g * 2 / 5; scrolls = {(i, r, 0): "Groove" for r, row in enumerate(SCROLL[::-1]) for i, ch in enumerate(row) if ch == "X"}
for side, name, M in ((1, "Right", F), (-1, "Left", MIRROR @ F)):
    root = (2.3 * side, 1.9, -.8); m.part(name + "Claw", root); m.grid(name + "Claw", arm if side > 0 else mirrored(arm), (b, b, b)); m.grid(name + "Claw", col, (g, g, g), M)
    for turn in (0, 270):
        for flip in (Matrix.Identity(4), MIRROR):
            face_at = Matrix.Rotation(math.radians(turn), 4, "Z") @ flip @ Matrix(((1, 0, 0, 2 * g), (0, 0, 1, 4 * g), (0, 1, 0, 8 * g), (0, 0, 0, 1)))
            m.grid(name + "Claw", scrolls, (q, q, .1), M @ face_at)
    m.part(name + "Pincer", M @ Vector((0, 1.2, .5))); m.grid(name + "Pincer", low, (g, g, g), M)
