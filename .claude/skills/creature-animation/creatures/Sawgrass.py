"""Sawgrass, a moray eel with a wide toothy grin and a leafy frill down its back. Sheet 02-Kelp-Forest-50m/16-18.png, row 3."""
KIND = "Serpent"
m = StudModel("Sawgrass", [("Green", "3F6B3A", True), ("Brow", "2C4F2A", False), ("Olive", "A4B509", True), ("Lime", "CDD322", True), ("Spot", "ECEF50", True),
    ("Cream", "F7E795", True), ("Tooth", "DFE030", False), ("Mouth", "6B1F2A", False), ("Tongue", "E07088", False), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .72; s = (c, c, c); NOSE, LOW = 5.95, -1.7; NAMES = {"g": "Green", "c": "Cream", "o": "Olive", "l": "Lime"}
Y = lambda j: NOSE - j * c                # front of slice j, counted from 0
m.part("Head", (0, 2.6, 0)); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, Y(14), 0)); m.part("Jaw", (0, Y(4), LOW + c))

# one straight body. The first four slices are only the upper jaw
body = slices([("03300", "ggccc"), ("05500", "ggccc"), ("55500", "ggccc"), ("55500", "ggccc"), ("55553", "ggccc"), ("03553", "ggccc"), ("03553", "ggccc"), ("03333", "ggccc"), ("03333", "ggccc"), ("03333", "ggccc"),
    ("03333", "ggccc"), ("03330", "gggcc"), ("03330", "gggcc"), ("01110", "gggcc"), ("01110", "gggcc"), ("01100", "ggccc"), ("01100", "ggccc")], NAMES)
for j in range(5, 11):                    # the green flank below the crest
    for i in (-2, -1, 1, 2):
        if (i, -1 - j, 2) in body: body[i, -1 - j, 2] = "Green"
for i in (-2, 2): body.update({(i, j, k): "Ink" for j in (-3, -4) for k in (3, 4)})
for i in (-1, 0, 1): body[i, -5, 1] = "Mouth"
for i, j, k in [(2, -7, 2), (2, -7, 1), (1, -9, 3), (1, -10, 2), (1, -12, 3), (0, -15, 2)]: body[i, j, k] = body[-i, j, k] = "Spot" if j < -7 else "Cream"
# the crest: leaves that lean back
body.update({(0, -6 - j, 6 - r): NAMES[ch] for r, row in enumerate(["....ll......", "..l.ol..l...", "ool.oool.oll"]) for j, ch in enumerate(row) if ch != "."})
at = at_middle(c, NOSE, LOW); m.grid("Torso", {b: v for b, v in body.items() if b[1] >= -14}, s, at); m.grid("Tail", {b: v for b, v in body.items() if b[1] < -14}, s, at)

# the jaw hangs open
drop = Matrix.Translation((0, Y(4), LOW + c)) @ Matrix.Rotation(math.radians(-14), 4, "X") @ Matrix.Translation((0, -Y(4), -LOW - c))
m.grid("Jaw", slices([("3", "c"), ("5", "c"), ("5", "c"), ("5", "c")], NAMES), s, drop @ at)
m.grid("Jaw", {(0, 0, 0): "Tongue"}, (1.5, 2.1, .16), drop @ Matrix.Translation((-.75, Y(4) - .05, LOW + c - .02)))
t = .34
for x, j, up in ((.72, .06, 0), (1.45, 1.15, 0), (1.45, 2.4, 0), (.72, .1, 1), (1.45, 1.6, 1)):
    f = Matrix.Translation((x - t / 2, Y(j) - t, LOW + 2 * c - .42)) if not up else drop @ Matrix.Translation((x - t / 2, Y(j) - t, LOW + c - .04))
    for g in (f, MIRROR @ f): m.grid("Jaw" if up else "Head", {(0, 0, 0): "Tooth"}, (t, t, .46), g)

# angry eyes: a glint, and a brow that slopes down to the nose
e = .34; f = Matrix.Translation((2.5 * c + .05 - e, Y(2) + .05 - e, LOW + 4.55 * c - e))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), g)
f = frame((2 * c, Y(1.75), LOW + 4.78 * c), (0, -1, .3), (0, .3, 1)) @ Matrix.Translation((0, -.12, -.45))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "Brow"}, (1.7, .32, .9), g)

# a smaller frill on each side
f = frame((1.5 * c - .3, Y(6.1), LOW + 3.65 * c), (-.01, -1, -.02), (.6, 0, .8)) @ Matrix.Translation((0, -.1, 0))
for g in (f, MIRROR @ f): m.grid("Torso", {(i, 1 - r, 0): NAMES[ch] for r, row in enumerate([".ll.l", "ooooo"]) for i, ch in enumerate(row) if ch != "."}, (c * 1.15, .72, .32), g)
