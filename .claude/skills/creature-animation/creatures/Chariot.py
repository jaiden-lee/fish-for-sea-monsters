"""Chariot, a hippocamp: a green horse with a gold mane, webbed front legs and a koi tail. Sheet 03-Sunken-City-150m/25-27.png, row 2."""


def KIND(r):
    """A sea horse with legs. The neck and head nod, the mane trails the head, the front legs paddle in turn and the tail sweeps like a fish."""
    X, Y, Z, limb = r["X"], r["Y"], r["Z"], r["limb"]
    leg = lambda n, side, late: limb(n, "Body", (0, 0, -1), [(X, 17, 5, late), (Y, -5 * side, -3 * side, late + 1.4), (Z, 6 * side, 2 * side, late + 1)], bones=3, lag=.75)
    lock = lambda n, late: limb(n, "Face", (0, -1, 0), [(X, 5, 3, late), (Z, 6, 4, late + .6)], bones=4, lag=.8)
    return dict(spine=["Head", "Body", "Spine1", "Spine2", "Tail", "TailTip"], wave=.95, turn=(1, 9, 36), lobes=(.5, .75), seconds=1.7, bob=.14, roll=2,
        fins=[limb("Neck", "Body", Z, [(X, 2, 1.5, .4), (Z, 1.5, 1, 1.2)], bones=2, lag=.4),
              dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Neck2", moves=[(X, 2.5, 1.3), (Z, 2.5, 2)])]),
              limb("ManeTop", "Face", (0, -1, 0), [(X, .8, .6, 1.6), (Z, 3, 2, 2.2)], bones=4, lag=.8), lock("RightMane", 1.9), lock("LeftMane", 2.2), lock("RightManeLow", 2.3), lock("LeftManeLow", 2.6),
              leg("RightForeleg", 1, 0), leg("LeftForeleg", -1, math.pi)])


m = StudModel("Chariot", [("Green", "3A9789", True), ("GreenDeep", "2F8276", True), ("Cream", "FBE4B6", True), ("CreamDeep", "EDCF98", True), ("Coral", "FE6F4F", True),
    ("Gold", "FEC833", True), ("GoldDeep", "EEAA1E", True), ("Gem", "12CFCB", False), ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Mouth", "6B2A2C", False), ("Cheek", "FF9680", True)], OUT)
NAMES = {"g": "Green", "G": "GreenDeep", "c": "Cream", "C": "CreamDeep", "r": "Coral", "y": "Gold", "o": "GoldDeep", "I": "Ink", "h": "Cheek"}
def shaped(wide, skin):
    """A symmetric body seen from the side, nose to the left: how wide each column of blocks is, then its color."""
    return {(i, -1 - j, len(wide) - 1 - r): NAMES[skin[r][j]] for r, row in enumerate(wide) for j, w in enumerate(row) for i in range(-(int(w) // 2), int(w) // 2 + 1) if w != "0"}

# body: a green chest with a cream front, then coral and cream scales that curve up into a wide fan tail
c = .8; FRONT = 4.0; BASE = -1.8
body = shaped(["00000001", "33333331", "33333310", "03333000"], ["ggggrrrr", "gggyrcrc", "gggrcrcc", "CCCCCCCC"])
for k in (1, 2): body[0, -1, k] = "Cream"
m.part("Torso", (0, 0, .2)); m.grid("Torso", body, (c, c, c), at_middle(c, FRONT, BASE))
m.part("Tail", (0, FRONT - 7.5 * c, .6)); m.grid("Tail", drawn(["..rr", ".rcr", "rccr", "rccr", ".rcr", "..rr"], NAMES), (c, c, c), at_middle(c, FRONT - 8 * c, BASE + 6 * c))

# an upright neck and a big horse head: a cream muzzle, large eyes on the corners, a gold crown with a gem, and ears
n = .8; neck = shaped(["33", "33"], ["gg", "gg"]); neck.update({(0, -1, k): "Cream" for k in (0, 1)})
m.part("Neck", (0, 2.6, .55)); m.grid("Neck", neck, (n, n, n), at_middle(n, 3.45, .5))
h = .68; NOSE = 5.35; LOW = 1.95
head = shaped(["00555", "00555", "33555", "33555"], ["ggggg", "ggggg", "ccggg", "ccggg"])
for i in (-2, 2): head.update({(i, -j, k): "Ink" for j in (3, 4) for k in (1, 2)}); head[i, -3, 0] = "Cheek"
for k in (0, 1, 2): head.update({(i, -3, k): "Cream" for i in (-1, 0, 1)})
m.part("Head", (0, 2.75, 1.75)); m.grid("Head", head, (h, h, h), at_middle(h, NOSE, LOW))
e = .38; f = Matrix.Translation((2.5 * h + .05 - e, NOSE - 2 * h + .05 - e, LOW + 2.88 * h - e))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), g)
a = .26; m.grid("Head", {(i, 0, -r): "Mouth" for r, row in enumerate(["x..x", ".xx."]) for i, ch in enumerate(row, -2) if ch == "x"}, (a, .1, a), Matrix.Translation((0, NOSE - .02, LOW + .45)))
q = .55; f = frame((0, NOSE - 2 * h, LOW + 3.6 * h), (1, 0, 0), (0, -.25, .95))
m.grid("Head", {(-1, 0, 0): "Gold", (0, 0, 0): "Gem", (1, 0, 0): "Gold", (0, 1, 0): "Gold", (0, -1, 0): "GoldDeep"}, (q, q, .4), f @ Matrix.Translation((-q / 2, -q / 2, -.2)))
f = frame((1.35, 3.0, LOW + 3.8 * h), (.35, -.1, .9), (0, 1, 0)) @ Matrix.Translation((0, -.3, -.2))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "Green", (1, 0, 0): "Cream"}, (.6, .6, .4), g)

# mane: one thick mass that steps from the top of the head down the neck and curls up on the back
b = .82; m.part("ManeTop", (0, 3.1, LOW + 4 * h + .2))
m.grid("ManeTop", shaped(["3330000", "0055000", "0055000", "0033000", "0033003", "0033333"], ["yyyyyyy", "yyyyyyy", "yyooooo", "yyyyyyy", "yyyyyyy", "yyoooyo"]), (b, b, b), at_middle(b, 3.5, LOW + 4 * h + .74 - 6 * b))

# front legs: a green arm, a gold cuff and a webbed hoof
root = Vector((1.05, 2.45, -.55)); way = Vector((.45, .45, -.8)).normalized(); A = frame(root, way, (0, 1, 0)); w = .75
H = frame(root + way * 1.7, (.45, .35, -.85), (.75, -.6, .25)); s = .78
for name, side in (("Right", Matrix.Identity(4)), ("Left", MIRROR)):
    m.part(name + "Foreleg", side @ root)
    m.grid(name + "Foreleg", {(0, 0, 0): "Green", (1, 0, 0): "Green"}, (w, w, w), side @ A @ Matrix.Translation((-.3, -w / 2, -w / 2)))
    m.grid(name + "Foreleg", {(0, 0, 0): "Gold"}, (.45, 1.0, 1.0), side @ A @ Matrix.Translation((1.15, -.5, -.5)))
    m.grid(name + "Foreleg", drawn_flat([".gg", "gcc", ".gg"], NAMES), (s, s, .45), side @ H @ Matrix.Translation((-.25, -s / 2, -.22)))
