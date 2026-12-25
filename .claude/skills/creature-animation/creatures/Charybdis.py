"""Charybdis, a teal whirlpool beast with a round mouth full of curved fangs. Sheet 07-The-Void-3000m/61-63.png, row 1."""


def KIND(r):
    """A stiff shell. The flippers beat like wings, front pair first, the head nods, and the whirlpool in its throat never stops turning."""
    X, Y, Z = r["X"], r["Y"], r["Z"]; limb = r["limb"]
    spin = lambda x: x / math.tau / (1 + .08 * math.sin(x / 2))         # one even turn per loop: this cancels the uneven beat in sea_rig
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), head=[(X, 2.5, 1.2), (Z, 2, .4)], lobes=None, seconds=2.4, bob=.35, roll=2.5,
        fins=[*r["pair"](limb, "Flipper", "Body", X, [(Y, -15, -8, 0), (X, 9, 3, 1.4), (Z, 7, 3, .8)], lag=.7),
              *r["pair"](limb, "BackFlipper", "Body", X, [(Y, -11, -7, 0), (X, 7, 3, 1.4), (Z, 6, 4, .8)], lag=.7, delay=1.3),
              limb("Tail", "Body", -Y, [(Z, 9, 9, .5)], bones=2), r["hinge"]("Whirl", "Head", Y, [(Y, 180, 0, spin)])])


m = StudModel("Charybdis", [("Teal", "0B8286", True), ("TealDeep", "056A72", True), ("TealLight", "15A099", True), ("Mint", "4FCDB9", True), ("Cream", "FBE6C0", True), ("CreamDeep", "E3C797", True),
    ("Mark", "FBE6C0", False), ("Tooth", "FCEBCB", False), ("Navy", "2A4468", False), ("Ink", "0C1022", False), ("Gold", "FFCB1F", False)], OUT)
c = 2.6; s = (c, c, c); NOSE, LOW = 13.4, -6.5
NAMES = {"t": "Teal", "d": "TealDeep", "l": "TealLight", "m": "Mint", "c": "Cream", "e": "CreamDeep"}
m.part("Head", (0, 1.5, 1)); m.part("Torso", (0, 0, 0))
def box(part, size, f, color): m.grid(part, {(0, 0, 0): color}, size, f @ Matrix.Translation([-q / 2 for q in size]))

# body: a snout over a square lip, then the shell. Rows 2 and 3 are the lip around the open mouth
body = slices([("030000", "m"), ("350000", "lttttt"), ("355553", "lmmmmm"), ("355553", "ltttdd"), ("355553", "ttttdd"), ("355553", "ttttdd"), ("355553", "ttttdd"), ("033330", "ttttdd")], NAMES)
for b in list(body):
    i, j, k = b
    if j in (-3, -4) and abs(i) < 2 and 0 < k < 4: del body[b]
    elif j == -5 and abs(i) < 2 and 0 < k < 4: body[b] = "Ink"
    elif abs(i) == 2 and (j, k) == (-2, 4): body[b] = "Gold"
for i, j, k in body:                      # two bands across the back
    if k == 5 and j in (-4, -6): body[i, j, k] = "Cream"
m.grid("Torso", body, s, at_middle(c, NOSE, LOW))
for k in (1, -1):                         # an angry brow, a slit and the fangs around the lip
    box("Head", (1.6, 5.4, 1.3), Matrix.Translation((k * 5.9, NOSE - 1.6 * c, LOW + 5.1 * c)) @ Matrix.Rotation(-.24, 4, "X"), "TealDeep"); box("Head", (.3, .8, 2), Matrix.Translation((k * 2.5 * c, NOSE - 1.45 * c, LOW + 4.45 * c)), "Ink")
for turn, long in ((90, 3.4), (62, 3.2), (118, 3.2), (20, 2.8), (160, 2.8), (-20, 2.8), (200, 2.8), (-62, 3.0), (-90, 3.0), (-118, 3.0)):
    a = math.radians(turn); x, z = math.cos(a), math.sin(a); far = 4.1 / max(abs(x), abs(z)); d = Vector((-x, .75, -z)).normalized()
    f = frame((x * far, NOSE - 2.45 * c, z * far), d, (0, 1, 0)); box("Head", (long * .6, 1.7, 1.7), f @ Matrix.Translation((long * .3, 0, 0)), "Tooth"); box("Head", (long * .5, 1.0, 1.0), f @ Matrix.Translation((long * .72, .1, 0)), "Tooth")
m.part("Whirl", (0, -.4, 0))              # the whirlpool in its throat, which turns
for q in range(2): box("Whirl", (1.3, .5 + .1 * q, 7.0), Matrix.Translation((0, NOSE - 4 * c, 0)) @ Matrix.Rotation(math.radians(90 * q + 20), 4, "Y"), "Navy")

# a whirlpool on each side, made of five flat bars: (middle along, middle up, length, height)
for k in (1, -1):
    for n, (y, z, long, high) in enumerate(((2.9, 0, 1.4, 7.2), (0, 2.9, 7.2, 1.4), (-2.9, .4, 1.4, 6.4), (-1.2, -2.1, 4.8, 1.4), (.5, -.6, 1.4, 4.4))): box("Torso", (.8 - .05 * n, long, high), Matrix.Translation((k * 2.5 * c, y - .6, z + .1)), "Mark")

# flippers: a teal arm along the front edge and a cream sail behind it
WING = drawn_flat(["ttt.", "cctt", ".cec"], NAMES); w = 2.3
for part, at, along, up in (("Flipper", (5.6, -.6, -4.0), (.8, .16, -.52), (-.1, .75, .65)), ("BackFlipper", (5.4, -5.0, 1.6), (.66, -.6, .45), (.3, .3, .9))):
    both_sides(m, part, at, WING, (w, w, 1.4), frame(at, along, up) @ Matrix.Translation((-.6, -w / 2, -.7)))
m.part("Tail", (0, -6.6, .6)); m.grid("Tail", drawn(["..m", "ttt", "..d"], NAMES), s, at_middle(c, -6.8, .6 + 1.5 * c))
