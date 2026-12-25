"""Coconut, a teal hermit crab with one giant claw and a striped spiral shell. Sheet 01-Coral-Reef-0m/04-06.png, row 2."""
KIND = "Crab"
m = StudModel("Coconut", [("Aqua", "18D7DF", True), ("Teal", "0DBFC8", True), ("TealDeep", "0A98A3", True), ("Mint", "9FE8C6", True), ("Cream", "FCDFA6", True), ("Shell", "D9622A", True),
    ("Hollow", "6E2C12", True), ("Ivory", "FCEBC1", True), ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Tongue", "FF6F8E", False)], OUT)
NAMES = {"s": "Shell", "c": "Cream", "h": "Hollow", "a": "Aqua", "t": "Teal", "d": "TealDeep", "m": "Mint", "i": "Ivory"}
m.part("Head", (0, .3, 1.8)); m.part("Torso", (0, 0, 1.6))

# shell: this side picture runs through its whole width, so the stripes arch over the back and curl up on the sides
c = .7; SIDE = [".scsc.", "cscsss", "cscscc", ".scccs", "..ssss"]; WIDE = ["033310", "355553", "355555", "035555", "003333"]
shell = {(i, -1 - j, 4 - r): NAMES[ch] for r, row in enumerate(SIDE) for j, ch in enumerate(row) if ch != "." for w in [int(WIDE[r][j])] for i in range(-(w // 2), w // 2 + 1)}
m.grid("Torso", shell, (c, c, c), at_middle(c, 1.1, .75))

# head and body
b = .6; head = slices([("33", "tm"), ("33", "tm"), ("33", "td"), ("33", "d")], NAMES)
m.grid("Head", head, (b, b, b), at_middle(b, 1.75, 1.15))
a = .22; m.grid("Head", {(i, 0, -r): {"x": "Ink", "t": "Tongue"}[ch] for r, row in enumerate(["x..x", "xxxx", ".tt."]) for i, ch in enumerate(row, -2) if ch != "."}, (a, .1, a), Matrix.Translation((0, 1.73, 1.95)))

# eyes on stalks
for n, f in (("Right", Matrix.Identity(4)), ("Left", MIRROR)):
    m.part(n + "Eye", ((.6, -.6)[f is MIRROR], 1.35, 2.3))
    for w, name, x, y, z in (((.36, .36, .7), "Teal", .62, 1.35, 2.2), ((.84, .8, .95), "Mint", .72, 1.4, 2.8), ((.56, .1, .68), "Ink", .72, 1.83, 2.92), ((.22, .1, .22), "White", .82, 1.89, 3.3)):
        m.grid(n + "Eye", {(0, 0, 0): name}, w, f @ Matrix.Translation((x - w[0] / 2, y - w[1] / 2, z)))

# the big claw, turned outward. The ivory finger under it opens and closes
s = .56; PLACE = Matrix.Translation((.95, 1.0, 0)) @ Matrix.Rotation(math.radians(-32), 4, "Z") @ Matrix.Translation((-s / 2, 3.1, 2.55))
wide = lambda cells, half: {(i, j, k): v for (_, j, k), v in cells.items() for i in range(-half, half + 1)}
m.part("RightClaw", (.75, .8, 1.5)); m.grid("RightClaw", {b: v for b, v in wide(drawn(["..aaa.", "aaaaat", "a...tt", "a....."], NAMES), 1).items() if b[1] < -1 or b[0] == 0}, (s, s, s), PLACE)
m.part("RightPincer", (1.8, 2.3, 1.0)); m.grid("RightPincer", wide(drawn(["", "", ".i....", ".iiii."], NAMES), 1), (s, s, s), PLACE)

# legs: one block out, then down to a mint tip
s = .5
for n, x, y in ((1, .8, .75), (2, 1.0, 0), (3, .9, -.75)):
    leg = {(0, 0, 2): "TealDeep", (1, 0, 2): "Teal", (1, 0, 1): "Aqua", (1, 0, 0): "Mint"}
    both_sides(m, f"Leg{n}", (x, y, 1.25), leg, (s, s, s), Matrix.Translation((x, y - s / 2, 0)))
