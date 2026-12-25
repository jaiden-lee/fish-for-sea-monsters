"""Pom Pom, a plump red starfish with orange bumps, lying flat with a smile on the dome. Sheet 01-Coral-Reef-0m/04-06.png, row 3."""
KIND = "Star"
m = StudModel("PomPom", [("Red", "E8323A", True), ("Amber", "FEB010", True), ("Peach", "FECC9A", True), ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Tongue", "FF6F8E", False)], OUT)
NAMES = {"r": "Red", "p": "Peach"}
m.part("Head", (0, 0, 1.6)); m.part("Torso", (0, 0, 1.0))

# the middle: a stepped dome with the face on it
c, h = .7, .62; FACE = 2.5 * c
body = {(i, j, k): "Red" for i in range(-2, 3) for j in range(-2, 3) for k in range(3) if abs(i) + abs(j) < 4 and (k < 2 or abs(j) < 2)}
for i in (-2, 2): body[i, 1, 1] = body[i, 1, 2] = "Ink"
m.grid("Torso", body, (c, c, h), Matrix.Translation((-c / 2, -c / 2, .02 + h)))
e = .3; f = Matrix.Translation((FACE + .05 - e, 1.05 + .05 - e, 3.75 * h - e))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), g)
a, y, z = .19, FACE - .02, 2.92 * h - .19      # the mouth: a bar, two raised corners and the tongue
for name, x, w, up in (("Ink", -2, 4, -1), ("Ink", -2, 1, 0), ("Ink", 1, 1, 0), ("Tongue", -1, 2, -2)): m.grid("Head", {(0, 0, 0): name}, (w * a, .1, a), Matrix.Translation((x * a, y, z + up * a)))
def lump(part, at, w, tall, f=Matrix.Identity(4)): m.grid(part, {(0, 0, 0): "Amber"}, (w, w, tall), f @ Matrix.Translation((at[0] - w / 2, at[1] - w / 2, at[2])))
lump("Head", (0, 0, 4 * h - .05), 1.2, .4)

# five arms, all the same, each turned to its own direction. Arm1 points forward, the rest go counterclockwise
b = .8
for k in range(5):
    f = Matrix.Rotation(math.tau * k / 5, 4, "Z") @ Matrix.Translation((0, 0, .004 * k)); part = f"Arm{k + 1}"; m.part(part, f @ Vector((0, 1.15, .6)))
    m.grid(part, slices([("11", "rp"), ("33", "rp"), ("33", "rp")], NAMES), (b, b, .5), f @ at_middle(b, 3.8))
    for y, w in ((2.86, .56), (3.45, .42)) if k == 0 else ((2.2, .7), (3.15, .52)): lump(part, (0, y, .95), w, .3, f)
