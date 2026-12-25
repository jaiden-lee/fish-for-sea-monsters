"""Button the clownfish, from docs/concept_art/fish/01-Coral-Reef-0m/01-03.png.

Drawn by hand, block by block, to stay under 800 triangles. A good example of a low triangle count:
the whole body is one grid, so no faces hide between the head and the back, and fins are one block thick.
Run after stud_blocks.py and shapes.py. Leaves the model in `m`.
"""
m = StudModel("Button", [("Orange", "FE7702", True), ("Cream", "FEECCE", True), ("Blue", "1376F9", True), ("LightBlue", "76CCFC", True), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .58; NAMES = {"o": "Orange", "c": "Cream", "b": "Blue", "l": "LightBlue", "w": "White", "x": "Ink"}
NOSE = 2.32      # y of the front of the face
m.part("Head", (0, .35, 0)); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, -2.2, 0)); m.part("DorsalFin", (0, -.5, 1.35)); m.part("BellyFin", (0, -.35, -1.35))

# body: one row per slice from the nose back. Width in blocks for each layer, top to bottom, and the slice's color
SLICES = [("03330", "o"), ("35553", "o"), ("35553", "o"), ("35553", "o"), ("35553", "c"), ("35553", "o"), ("33333", "o"), ("01110", "o")]
body = {(i, -1 - j, 2 - r): NAMES[col] for j, (row, col) in enumerate(SLICES) for r, w in enumerate(row) for i in range(-(int(w) // 2), int(w) // 2 + 1) if int(w)}
for i in (-2, 2): body.update({(i, j, k): "Ink" for j in (-2, -3) for k in (0, 1)})
m.grid("Torso", body, (c, c, c), Matrix.Translation((-c / 2, NOSE, -c / 2)))


def drawn(rows):
    """Cells of a picture. Its first letter is the top front block."""
    return {(0, -1 - j, -1 - r): NAMES[ch] for r, row in enumerate(rows) for j, ch in enumerate(row) if ch != "."}


# upright fins: pictures seen from the left side, nose to the left
def fin(part, rows, front, top): m.grid(part, drawn(rows), (c, c, c), Matrix.Translation((-c / 2, front, top)))
fin("Tail", [".bb", "llb", "llb", "llb", ".bb"], NOSE - 8 * c, 2.5 * c)
fin("DorsalFin", [".bbb", "ooob"], NOSE - 4 * c, 4.5 * c)
fin("BellyFin", ["oo", "bb"], NOSE - 4 * c, -2.5 * c)

# side fins: a flat picture, root first, turned out and back
paddle = {(i, 1 - r, 0): NAMES[ch] for r, row in enumerate([".lb", "llb", ".lb"]) for i, ch in enumerate(row) if ch != "."}
s = .5; X, W = Vector((.74, -.67, 0)).normalized(), Vector((-.30, -.34, 1))
both_sides(m, "Fin", (1.3, .15, -.45), paddle, (s, s, s * .7), frame((1.15, .1, -.45), X, W) @ Matrix.Translation((0, -s / 2, -s * .35)))

# eyes: body blocks painted dark, so they wrap the corner of the face and cost nothing. The glint is one small block
e = .3; f = Matrix.Translation((2.5 * c + .05 - e, NOSE - c + .05 - e, 1.32 * c - e))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), g)
a = .25; m.grid("Head", {(i, 0, -r): "Ink" for r, row in enumerate(["x..x", ".xx."]) for i, ch in enumerate(row, -2) if ch == "x"}, (a, .1, a), Matrix.Translation((0, NOSE - .02, -.4)))
KIND = "Fish"
