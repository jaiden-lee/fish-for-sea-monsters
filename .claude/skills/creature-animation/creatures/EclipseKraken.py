"""Eclipse Kraken, a lavender kraken with a dark face, a gold crescent crown and the phases of the moon. Sheet 07-The-Void-3000m/61-63.png, row 2."""


def KIND(r):
    """It swims head first. The body sways softly, and long waves run down the trailing arms, each pair a little after the one above it."""
    X, Y, Z = r["X"], r["Y"], r["Z"]; arms = []
    for i in range(4):
        for side, k, late in (("Right", 1, 0), ("Left", -1, .5)):
            arms.append(r["limb"](f"{side}Arm{i + 1}", "Body", -Y, [(X, 3, (2.6, 2.4, 2.4, 2)[i], 0), (Z, 2.5 * k, (2, 2.2, 2, .8)[i] * k, 1.4)], bones=5, lag=.85, delay=.5 + i * .55 + late))
    return dict(spine=["Head", "Body", "Tail", "TailTip"], axis=X, wave=.45, turn=(1.5, 1.5, 6), head=[(Z, 2, .3)], lobes=None, seconds=2.8, bob=.3, roll=2.5, fins=arms)


m = StudModel("EclipseKraken", [("Lavender", "B47CF0", True), ("LavenderLight", "C99BFA", True), ("LavenderDeep", "9660D6", True), ("Purple", "6A3C9E", True), ("PurpleDeep", "4C2878", True), ("Face", "3B2160", True),
    ("Gold", "FFC928", True), ("GoldLight", "FFE066", True), ("GoldDeep", "F0A416", True), ("Moon", "FCE7B4", False), ("Ink", "160C28", False), ("Yellow", "FFD21F", False)], OUT)
c = 2.3; s = (c, c, c); NOSE, LOW = 14.3, -3.8
NAMES = {"l": "Lavender", "w": "LavenderLight", "d": "LavenderDeep", "p": "Purple", "u": "PurpleDeep", "f": "Face"}
m.part("Head", (0, 7.5, 0)); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, -5.3, 1.4))
def box(part, size, f, color): m.grid(part, {(0, 0, 0): color}, size, f @ Matrix.Translation([-q / 2 for q in size]))

# head and mantle: a dark face, then lavender with a purple band on each side and on the back
body = slices([("0033", "llff"), ("0555", "wlll"), ("3555", "wllu"), ("5555", "wplu"), ("5553", "wplu"), ("5553", "wplu"), ("3553", "wplu"), ("3330", "wplu"), ("1330", "wplu"), ("0110", "wplu"), ("0110", "wpuu")], NAMES)
for i, j, k in body:
    if (i, k) in ((-2, 2), (2, 2), (-1, 2), (1, 2)) and j in (-5, -7) or k == 2 and j == -9 and i: body[i, j, k] = "Moon"      # the moon on both sides
    if i == 0 and (k == 3 and -9 <= j <= -5 or k == 2 and j < -9): body[i, j, k] = "Moon" if j in (-6, -8, -10) else "Purple"   # and along the back
    if j == -1 and i: body[i, j, k] = "Yellow" if k == 1 else "Lavender"
m.grid("Torso", {b: v for b, v in body.items() if b[1] > -10}, s, at_middle(c, NOSE, LOW)); m.grid("Tail", {b: v for b, v in body.items() if b[1] <= -10}, s, at_middle(c, NOSE, LOW))
for k in (1, -1):                         # an angry brow and a lavender fang on each side of the dark one
    box("Head", (3.2, 2.8, 1.0), Matrix.Translation((k * 2.4, NOSE - .5 * c, LOW + 1.95 * c)) @ Matrix.Rotation(k * -.36, 4, "Y"), "Ink")
    m.grid("Head", {(0, 0, 0): "Lavender", (0, 0, -1): "LavenderLight"}, (1.5, 1.5, 2.0), Matrix.Translation((k * 2.9, NOSE - .7 * c, LOW + .3 * c)) @ Matrix.Rotation(.25, 4, "X") @ Matrix.Translation((-.75, -.75, -1.2)))
box("Head", (1.7, 1.7, 3.2), Matrix.Translation((0, NOSE - 1.0, LOW - .8)), "Face")

# crown: one big crescent that leans back from a point between the eyes
g = 1.8; CROWN = [".g...g.", "gg...gg", "gg...gg", ".gghgg.", "..ghg.."]
m.grid("Head", {(i - 3, 4 - r, 0): "GoldLight" if ch == "h" else "GoldDeep" if r == 0 else "Gold" for r, row in enumerate(CROWN) for i, ch in enumerate(row) if ch != "."}, (g, g * 1.15, 1.5),
    frame((0, NOSE - .2, LOW + 2.05 * c), (1, 0, 0), (0, -.62, .78)) @ Matrix.Translation((-g / 2, 0, -1.4)))

# arms: thick at the body, with a hook at the end. b goes the way the hook rolls
HOOK = [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (4, 1), (4, 2), (3, 2)]; TINT = ("Purple", "LavenderDeep", "LavenderDeep", "Moon", "Lavender", "Lavender", "LavenderLight", "LavenderLight")
for n, (at, along, roll) in enumerate((((2.4, -3.0, 3.2), (.5, -.72, .55), (.35, .1, -.95)), ((4.2, .4, .6), (.8, -.62, .12), (.55, .2, .8)), ((4.6, 4.2, -2.0), (.78, -.55, -.3), (.2, .1, -.95)), ((1.9, 6.4, -3.0), (.3, -.62, -.72), (.75, .3, .1))), 1):
    both_sides(m, f"Arm{n}", at, {(a, b, 0): TINT[q] if q != 3 or n in (1, 4) else "Lavender" for q, (a, b) in enumerate(HOOK)}, (2.0, 1.75, 1.8), frame(at, along, roll) @ Matrix.Translation((-1.0, -.87, -.9)))
