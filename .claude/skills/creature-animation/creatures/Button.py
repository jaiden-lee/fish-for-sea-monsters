"""Button the clownfish, from docs/concept_art/fish/01-Coral-Reef-0m/01-03.png.

The example to copy: drawn by hand, block by block, to stay under 800 triangles. The whole body is one grid,
so no faces hide between the head and the back. Fins are one block thick, and the eyes are painted onto body blocks.
Run after stud_blocks.py and shapes.py. Leaves the model in `m`.
"""
m = StudModel("Button", [("Orange", "FE7702", True), ("Cream", "FEECCE", True), ("Blue", "1376F9", True), ("LightBlue", "76CCFC", True), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .58; NAMES = {"o": "Orange", "c": "Cream", "b": "Blue", "l": "LightBlue"}
NOSE = 2.32      # y of the front of the face
m.part("Head", (0, .35, 0)); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, -2.2, 0)); m.part("DorsalFin", (0, -.5, 1.35)); m.part("BellyFin", (0, -.35, -1.35))

# body and eyes. The eyes are body blocks painted dark, so they wrap the corner of the face and cost nothing
body = slices([("03330", "o"), ("35553", "o"), ("35553", "o"), ("35553", "o"), ("35553", "c"), ("35553", "o"), ("33333", "o"), ("01110", "o")], NAMES, -2)
for i in (-2, 2): body.update({(i, j, k): "Ink" for j in (-2, -3) for k in (0, 1)})
m.grid("Torso", body, (c, c, c), at_middle(c, NOSE, -c / 2))
e = .3; f = Matrix.Translation((2.5 * c + .05 - e, NOSE - c + .05 - e, 1.32 * c - e))      # the glint is one small block
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), g)
a = .25; m.grid("Head", {(i, 0, -r): "Ink" for r, row in enumerate(["x..x", ".xx."]) for i, ch in enumerate(row, -2) if ch == "x"}, (a, .1, a), Matrix.Translation((0, NOSE - .02, -.4)))

# upright fins
for part, rows, front, top in (("Tail", [".bb", "llb", "llb", "llb", ".bb"], 8, 2.5), ("DorsalFin", [".bbb", "ooob"], 4, 4.5), ("BellyFin", ["oo", "bb"], 4, -2.5)):
    m.grid(part, drawn(rows, NAMES), (c, c, c), at_middle(c, NOSE - front * c, top * c))

# side fins: a flat picture, turned out and back
s = .5; both_sides(m, "Fin", (1.3, .15, -.45), drawn_flat([".lb", "llb", ".lb"], NAMES), (s, s, s * .7),
    frame((1.15, .1, -.45), Vector((.74, -.67, 0)).normalized(), Vector((-.30, -.34, 1))) @ Matrix.Translation((0, -s / 2, -s * .35)))
KIND = "Fish"
