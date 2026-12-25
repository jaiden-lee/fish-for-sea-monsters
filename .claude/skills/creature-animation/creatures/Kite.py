"""Kite, a blue-ringed stingray with a striped tail. Sheet 02-Kelp-Forest-50m/13-15.png, row 2."""
KIND = "Ray"
m = StudModel("Kite", [("Orange", "F9AE2B", True), ("Cream", "FEE9BC", True), ("Blue", "1F86F5", True), ("Navy", "0050C8", True),
    ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Mouth", "4A1218", False), ("Tongue", "FF6F8E", False)], OUT)
c = .5; s = (c, c, c); NOSE = 3.5; NAMES = {"o": "Orange", "b": "Blue", "n": "Navy", "c": "Cream"}
m.part("Head", (0, 2.2, .1)); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, NOSE - 10 * c, 0))

# the middle: a raised back with one big ring, the body, and a pale belly. Layers from top to bottom
body = slices([(w, "ooc") for w in ("333", "555", "555", "553", "553", "553", "553", "350", "050", "030")], NAMES, -1)
body.update({(i, j, 1): "Blue" for i in (-1, 0, 1) for j in (-4, -5, -6) if (i, j) != (0, -5)})
for i in (-2, 2): body.update({(i, j, k): "Ink" for j in (-2, -3) for k in (0, 1)})
m.grid("Torso", body, s, at_middle(c, NOSE, -c / 2))
e = .27; f = Matrix.Translation((2.5 * c + .05 - e, NOSE - c + .05 - e, 1.5 * c - .05 - e))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), g)
a = .25; m.grid("Head", {(i, 0, k): "Tongue" if k < 0 else "Mouth" for i in range(-2, 2) for k in (0, -1) if k == 0 or i in (-1, 0)}, (a, .1, a), Matrix.Translation((0, NOSE - .02, .06)))

# wings: one block thick and wide, with a blue rim and small blue marks. Drawn from above: first letter at the root, first row in front.
# The joint sits level with the middle of the wing, so its front corner stays on the body
wing = drawn_flat(["oon", "obon", "oooon", "oboon", "ooon", "on"], NAMES)
both_sides(m, "Wing", (2.5 * c, NOSE - 5.9 * c, 0), wing, s, frame((2.5 * c - .06, NOSE - 6.5 * c, 0), (1, 0, -.1), (0, 1, 0)) @ Matrix.Translation((0, -c / 2, -c / 2 + .02)))

t = .36; m.grid("Tail", drawn(["obobobo"], NAMES), (t, .6, t), Matrix.Translation((-t / 2, NOSE - 10 * c + .02, t / 2)))
