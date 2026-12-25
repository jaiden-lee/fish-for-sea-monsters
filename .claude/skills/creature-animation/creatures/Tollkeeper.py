"""Tollkeeper, a black and gold armored horseshoe crab with many slit eyes and a long stinger. Sheet 08-Unknown-5000m/64-66.png, row 1."""
# The legs, right side, front to back: hip, knee and toe in studs, and how thick they are. The front pair are the pincers.
LEGS = [[(3.2, 8.6, 5.2), (4.6, 11.4, 5.2), (4.6, 11.6, 0), 2.6], [(5.0, 5.2, 5.2), (8.8, 6.8, 5.6), (9.6, 7.1, 0), 2.0], [(5.2, 1.8, 5.2), (9.4, 2.4, 5.6), (10.3, 2.6, 0), 2.0],
        [(5.2, -1.8, 5.2), (9.4, -2.1, 5.6), (10.3, -2.2, 0), 2.0], [(5.0, -5.2, 5.2), (8.8, -6.6, 5.6), (9.6, -7.0, 0), 2.0]]

def KIND(r):
    """The heavy shell rocks slowly from side to side and never bends. The legs step in a wave from the back pair to the front pair, and the stinger sways late, from base to tip."""
    X, Y, Z, feather = r["X"], r["Y"], r["Z"], r["feather"]; fins = []; step = .9
    lift = lambda x: feather(x + math.pi + .15) ** 1.4                    # 0 while the foot pushes, 1 in the middle of the reach
    for side, k, late in (("Right", 1, 0), ("Left", -1, math.pi)):
        for i, (hip, knee, toe, _) in enumerate(LEGS):
            d = Vector(((toe[0] - hip[0]) * k, toe[1] - hip[1], 0)); far = d.length; d.normalize(); up = d.cross(Z); p = (len(LEGS) - 1 - i) * 1.05 + late; n = f"{side}%s{i + 1}"
            swing, reach = math.degrees(step * Z.cross(d).y / far), math.degrees(step * d.y / knee[2])      # turn the hip, or stretch the leg out: whichever moves the foot forward
            fins += [r["hinge"](n % "Leg", "Body", d, [(Z, swing, p), (up, 11, p, lift)]), r["hinge"](n % "Shin", n % "Leg", -Z, [(up, reach, p), (up, -9, p + .5, lift)])]
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=2.2, bob=.16, roll=2.6,
        fins=[*fins, r["limb"]("Stinger", "Body", -Y, [(Z, 5, 4.5, .4), (X, 2.5, 2.5, 1.6)], bones=4, lag=.75)])


m = StudModel("Tollkeeper", [("Shell", "514A6C", True), ("ShellLight", "736A96", True), ("ShellDeep", "2F2942", True), ("Black", "221D30", True), ("Gold", "FFB91A", True), ("GoldLight", "FFD250", True), ("GoldDeep", "E08E0C", True),
    ("Yellow", "FFD60A", False), ("Slit", "1A0B08", False)], OUT)
c = 2.5; NOSE, LOW = 13.5, 3.9; NAMES = {"s": "Shell", "l": "ShellLight", "d": "ShellDeep", "b": "Black"}
m.part("Head", (0, 1, 8.5))

# the shell: a dome with a hood over the face, spikes on top and a black belly. Layers from the spikes down
body = slices([("000353", "bbblbb"), ("003555", "bbllbb"), ("135775", "ssssbb"), ("035775", "ssssbb"), ("135775", "ssssbb"), ("035775", "ssssbb"), ("135775", "ssssbb"), ("035773", "ssssbb"), ("013553", "ssssdb"), ("000330", "sssddb")], NAMES)
at = lambda i, row, k: (i, -1 - row, k)
for i, j, k in list(body):
    row = -1 - j
    if i == 0 and k > 1 and (0, j, k + 1) not in body or k == 5: body[i, j, k] = "GoldLight" if k == 5 else "Gold"      # the ridge
    if abs(i) == 3: body[i, j, k] = "Gold" if k == 1 or row in (2, 7) else "ShellDeep"           # the zigzag rim
eyes_at = [(2, 3, 3), (3, 4, 2), (2, 6, 3)]
for i in (-1, 1):
    body[at(i, 0, 1)] = body[at(2 * i, 0, 1)] = "Yellow"
    for a, row, k in eyes_at: body[at(a * i, row, k)] = "Yellow"
m.grid("Head", body, (c, c, c), at_middle(c, NOSE, LOW))
def lone(part, place, size, color, turn=None):
    """One block with its middle at `place`, on both sides."""
    f = Matrix.Translation(place) @ (turn or Matrix.Identity(4)) @ Matrix.Translation([-v / 2 for v in size])
    for g in (f, MIRROR @ f): m.grid(part, {(0, 0, 0): color}, size, g)
lone("Head", (1.5 * c, NOSE, LOW + 1.4 * c), (.7, .3, 2.2), "Slit")
lone("Head", (1.6 * c, NOSE - .2, LOW + 2.1 * c), (5.6, 1.8, 1.5), "Shell", Matrix.Rotation(math.radians(-18), 4, "Y"))         # the angry brow
for a, row, k in eyes_at: lone("Head", ((a + .5) * c, NOSE - (row + .5) * c, LOW + (k + .5) * c), (.3, .7, 2.1), "Slit")
for row, a in ((7, 3.1), (8.2, 2.2)): lone("Head", (a * c + .9, NOSE - (row + .7) * c, LOW + 2.4 * c), (1.7, 3, 1.7), "Gold", Matrix.Rotation(math.radians(35), 4, "Z"))

# the stinger: dark rings, then a golden blade
m.part("Stinger", (0, -11.4, 9.4))
for size, front, names in ((2.3, -11.0, ["Shell", "ShellDeep", "Shell"]), (1.9, -17.6, ["GoldDeep", "Gold", "Gold", "GoldLight"]), (1.2, -25.0, ["GoldLight"] * 2)):
    m.grid("Stinger", {(0, -1 - n, 0): v for n, v in enumerate(names)}, (size,) * 3, at_middle(size, front, 9.4 - size / 2))

# legs: a short thigh, and a shin that ends in a golden claw
for n, (hip, knee, toe, w) in enumerate(LEGS, 1):
    hip, knee, toe = Vector(hip), Vector(knee), Vector(toe); d = knee - hip; h = (knee.z + w * .45) / 3
    both_sides(m, f"Leg{n}", hip, {(0, 0, 0): "ShellDeep"}, (d.length + .4, w * .9, w * .9), frame(hip, d, (0, 0, 1)) @ Matrix.Translation((-.4, -w * .45, -w * .45)))
    out = Vector((d.x, d.y, 0))
    both_sides(m, f"Shin{n}", knee, {(0, 0, 0): "GoldLight", (0, 0, 1): "Gold", (0, 0, 2): "ShellLight"}, (w, w, h), Matrix.Translation((toe.x - w / 2, toe.y - w / 2, 0)))
