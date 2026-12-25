"""Scissor, a teal lobster with one big and one small leaf for claws. Sheet 02-Kelp-Forest-50m/16-18.png, row 2."""
KIND = "Lobster"
m = StudModel("Scissor", [("Teal", "23897C", True), ("TealDeep", "1C7469", True), ("Dark", "185A5E", True), ("Leaf", "96C814", True), ("LeafDeep", "82B30E", True), ("Vein", "DDEB4E", True),
    ("Yellow", "F5DC34", True), ("Cream", "E9DFA6", True), ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Tongue", "FF7F96", False)], OUT)
c = .6; s = (c, c, c); NOSE, LOW = 2.55, -1.05; NAMES = {"t": "Teal", "e": "TealDeep", "d": "Dark", "v": "Vein", "c": "Cream", "l": "Leaf", "n": "LeafDeep", "y": "Yellow"}
m.part("Head", (0, .9, .2)); m.part("Torso", (0, 0, .2)); m.part("Tail", (0, NOSE - 7 * c, .1))

# head, shell with a sprig on its back, and a ringed tail with a fan
body = slices([("0330", "t"), ("3553", "tttc"), ("3553", "tttc"), ("3553", "eeec"), ("3553", "tttc"), ("3553", "tttc"), ("3553", "tttc")], NAMES)
for i in (-2, 2): body.update({(i, j, k): "Ink" for j in (-2, -3) for k in (1, 2)})
for i, j in ((0, -4), (0, -5), (0, -6), (0, -7), (1, -4), (1, -6)): body[i, j, 3] = body[-i, j, 3] = "Vein"
at = at_middle(c, NOSE, LOW); m.grid("Torso", body, s, at)
tail = slices([("0330", "d"), ("0330", "vvdd"), ("0330", "d")], NAMES); tail.update({(i, -4 - j, 1): NAMES[ch] for j, row in enumerate(["ttt", "tdtdt", "vvvvv"]) for i, ch in enumerate(row, -(len(row) // 2))})
m.grid("Tail", tail, s, at_middle(c, NOSE - 7 * c, LOW))
e = .32; f = Matrix.Translation((2.5 * c + .05 - e, NOSE - c + .05 - e, LOW + 3 * c - .06 - e))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), g)
a = .33; m.grid("Head", {(i, 0, k): "Tongue" if i == 0 and k < 0 else "Ink" for i in (-1, 0, 1) for k in (0, -1) if i == 0 or k == 0}, (a, .1, a), Matrix.Translation((-a / 2, NOSE - .02, LOW + 1.75 * c)))

for q, x in (("Right", 1), ("Left", -1)):
    g = Matrix.Identity(4) if x > 0 else MIRROR
    for n, (y, back) in enumerate(((.35, .25), (-.35, 0), (-1.05, -.25)), 1):
        m.part(f"{q}Leg{n}", (.75 * x, y, -.6)); m.grid(f"{q}Leg{n}", {(j, 0, 0): "Vein" if j else "Dark" for j in range(2)}, (.86, .4, .4), g @ frame((1.0, y, -.65), (.42, back, -1), (0, 1, 0)) @ Matrix.Translation((0, -.2, -.2)))
    b = .36; m.part(q + "Whisker", (.4 * x, 1.7, 1.4)); m.grid(q + "Whisker", {v: "Vein" if n > 3 else "Dark" for n, v in enumerate(((0, 0, 0), (0, 0, 1), (0, 0, 2), (1, 0, 2), (2, 0, 2)))}, (b * 1.2, b, b * 1.2), g @ frame((.3, 1.5, 1.35), (.8, -.75, .25), (.6, .8, 0)))


# claws: a leaf on a thick arm. The half under the middle vein is the pincer, so the leaf snips like scissors
def claw(q, upper, lower, w, at, along, up):
    x = 1 if q == "Right" else -1; root = Vector((.95 * x, 1.0, -.45)); at = Vector(at); f = frame(at, along, up); r = .72; way = at - root
    m.part(q + "Claw", root); m.grid(q + "Claw", {(0, 0, 0): "Dark", (1, 0, 0): "Teal"}, (way.length / 2 + .1, r, r), frame(root, way, (0, 0, 1)) @ Matrix.Translation((0, -r / 2, -r / 2)))
    lay = f @ Matrix.Translation((-.15, -w / 2, -.2)); paint = lambda rows, top: {(i, top - k, 0): NAMES[ch] for k, row in enumerate(rows) for i, ch in enumerate(row) if ch != "."}
    m.grid(q + "Claw", paint(upper, len(upper) - 1), (w, w, .4), lay); m.part(q + "Pincer", f @ Vector((w, -w / 2, 0))); m.grid(q + "Pincer", paint(lower, -1), (w, w, .4), lay)
    size = len(upper[-1]) * w; m.grid(q + "Claw", {(0, 0, 0): "Vein"}, (size - .3, .17, .5), lay @ Matrix.Translation((w * .7, .1, -.05)))      # a thin vein on both faces
    for a in (1.5, 2.75) if size > 4 else (): m.grid(q + "Claw", {(0, 0, 0): "Vein"}, (1.0, .17, .48), lay @ Matrix.Translation((a, .15, -.04)) @ Matrix.Rotation(math.radians(48), 4, "Z"))
claw("Right", [".llll.", "tlllll"], [".nnnn", "..n.n"], .7, (1.75, 1.6, -.85), (.12, 1, -.5), (.72, .2, .7))
claw("Left", [".ll.", "tllll"], [".yyy", ".y.y"], .56, (-1.65, 1.9, -.9), (-.1, 1, -.5), (-.5, .25, .85))
