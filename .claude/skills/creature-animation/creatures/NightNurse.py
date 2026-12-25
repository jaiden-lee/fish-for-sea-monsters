"""NightNurse, a black sixgill shark with glowing slits and sleepy eyes without pupils. Sheet 04-Midnight-Zone-400m/34-36.png, row 2."""
KIND = "Fish"
m = StudModel("NightNurse", [("Black", "262042", True), ("Indigo", "4E3E7A", True), ("IndigoDeep", "3D3066", True), ("Belly", "8671B7", True), ("Turquoise", "15FBEE", True), ("Slit", "15FBEE", False), ("Glow", "A2FAF6", False),
    ("Mouth", "0D0A1E", False), ("Tooth", "FBE3D2", False), ("Lid", "262042", False)], OUT)
W, long, c = 1.0, 1.2, 1.2; NOSE = 7.4; LOW = -1.9; N = {"k": "Black", "i": "Indigo", "d": "IndigoDeep", "b": "Belly", "t": "Turquoise"}
box = lambda part, color, size, at, turn=None: m.grid(part, {(0, 0, 0): color}, size, Matrix.Translation(at) @ (turn or Matrix.Identity(4)) @ Matrix.Translation(-Vector(size) / 2))
m.part("Head", (0, 3.54, 0)); m.part("Torso", (0, 0, 0))

body = slices([("030", "k"), ("353", "dkb"), *[("355", "dkb")] * 5, ("353", "dkb"), ("330", "dkb"), ("010", "t")], N)
m.grid("Torso", body, (W, long, c), at_middle(W, NOSE, LOW))
GUM = LOW + c; SIDE = 2.5 * W; FACE = NOSE - long; box("Head", "Mouth", (2 * SIDE + .08, 2.6, .42), (0, FACE - 1.24, GUM))
box("Head", "Tooth", (2 * SIDE + .2, .4, .46), (0, 4.35, GUM + .06))                       # one bar through the head makes a tooth on each side, and the slits work the same way
for n in range(6): box("Torso", "Glow" if n in (2, 3) else "Slit", (2 * SIDE + .1, .3, 1.15 if n in (0, 5) else 1.5), (0, 3.5 - .62 * n, GUM + .43))
for x in (1, -1):
    box("Head", "Slit", (.9, 1.5, .62), (x * (SIDE - .37), FACE - .68, GUM + .66)); box("Head", "Lid", (1.1, 1.8, .42), (x * (SIDE - .4), FACE - .7, GUM + 1.14), Matrix.Rotation(math.radians(-14), 4, "X"))      # a glowing eye under a heavy lid
    for px in (.85, 1.8): box("Head", "Tooth", (.38, .38, .46), (x * px, FACE + .02, GUM + .06))

for part, pivot, rows, front, top in (("DorsalFin", (0, 0, 1.54), ["..k", ".ik", "itk"], 1.7, LOW + 6 * c - .04), ("BackFin", (0, -3.72, .87), ["d"], -2.3, LOW + 4 * c - .3),
                                      ("Tail", (0, -5.7, .1), ["...i", "..ii", "ktk.", "..ki", "...i"], -4.55, LOW + 4 * c)):
    m.part(part, pivot); m.grid(part, drawn(rows, N), (.94, 1.0 if part == "Tail" else long, c), at_middle(.94, front, top))
s = 1.25; t = .5; both_sides(m, "Fin", (1.45, 1.92, -1.08), drawn_flat(["iii.", "iiid"], N), (s, s, t), frame((1.7, 1.9, -1.1), (.68, -.55, -.48), (0, .5, 1)) @ Matrix.Translation((0, -s, -t / 2)))
both_sides(m, "RearPelvic", (.6, -1.67, -1.13), {(0, 0, 0): "IndigoDeep"}, (1.6, .95, t), frame((.9, -1.5, -1.5), (.35, -.45, -.8), (0, 1, -.4)) @ Matrix.Translation((0, -.47, -t / 2)))
