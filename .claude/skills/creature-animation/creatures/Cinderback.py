"""Cinderback, a dark shark with glowing lava cracks and square spots. Sheet 06-Volcanic-Trench-1500m/49-51.png, row 3."""
KIND = "Fish"
m = StudModel("Cinderback", [("Night", "49374F", True), ("NightLight", "5B4562", True), ("Cream", "EBCFB0", True), ("Lava", "FF9A14", False), ("Gold", "FFC840", True),
    ("Slit", "24182E", False), ("Mouth", "6E1923", False), ("Tooth", "FFF4E2", False), ("EyeGlow", "FFD81E", False)], OUT)
W, L, H = 2.1, 1.7, 1.7; NOSE, LOW = 11.6, -3.2; NAMES = {"n": "Night", "l": "NightLight", "c": "Cream", "m": "Mouth", "v": "Lava", "g": "Gold", "e": "EyeGlow"}
m.part("Head", (0, 5.8, 0)); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, -9, .9))

# body: dark on top, cream below, with the mouth open under the snout
body = slices([("0300", "l"), ("3333", "nnmc"), ("3333", "nnmc"), ("3333", "nncc"), ("3333", "nncc"), ("3333", "nncc"), ("3333", "nncc"), ("3330", "nncc"), ("3330", "nncc"), ("0330", "nnnc"), ("0110", "n"), ("0110", "n")], NAMES)
for j, k in ((4, 3), (5, 3), (6, 3), (6, 2), (7, 2), (8, 2), (9, 2), (10, 2), (11, 2), (12, 2)):    # one line of lava along each side. It starts on the back and steps down
    for i in (-1, 1): body[i if j < 11 else 0, -j, k] = "Lava"
body[0, -2, 3] = "Gold"
m.grid("Torso", body, (W, L, H), at_middle(W, NOSE, LOW))


def pair_of(part, name, size, at, f=None):
    """One block on each side."""
    f = f or Matrix.Identity(4)
    for g in (f, MIRROR @ f): m.grid(part, {(0, 0, 0): name}, size, g @ Matrix.Translation(Vector(at) - Vector(size) / 2))
EYE = LOW + 2.5 * H; EX, EY = 1.5 * W + .75, NOSE - L - .1                      # the eyes stand out, so they show from the front too
pair_of("Head", "EyeGlow", (1.2, 2.2, 1.5), (EX - .6, EY - 1.1, EYE)); pair_of("Head", "Slit", (.45, .45, 1.2), (EX - .15, EY - .15, EYE - .05))
pair_of("Head", "NightLight", (1.1, 3, .65), (0, 0, 0), frame((EX - .55, NOSE - 1.65 * L, EYE + .9), (1, .25, 0), (-.25, .95, -.3)))      # angry brow
for x, y, z, up in ((.8, .6, 2, -1), (2.4, .6, 2, -1), (1.65, 2.2, 1, 1)): pair_of("Head", "Tooth", (.85, .85, 1.2), (x, NOSE - y, LOW + z * H + up * .5))
for y, z in ((-2.3, -.65),): pair_of("Torso", "Gold", (.2, .8, .8), (1.5 * W, y, z))                                          # gold spots

# solid fins, one block thick
def fin(name, pivot, rows, front, top): m.part(name, pivot); m.grid(name, drawn(rows, NAMES), (1.6, L, H), at_middle(1.6, front, top))
fin("DorsalFin", (0, -1.4, 3.1), ["..nn", ".ngn", "nnnn"], 2.4, LOW + 7 * H - .03)
fin("Tail", (0, -9, .9), ["..nn", ".nn.", "nn..", ".nn.", "..nn"], 11.6 - 12 * L + .05, LOW + 5 * H)
fin("BellyFin", (0, 0, -3), ["n"], .6, LOW + .3)
both_sides(m, "Fin", (2.9, 1.3, -1.75), drawn_flat(["nnn.", "nngn", "..nn"], NAMES), (1.8, 1.6, .9), frame((2.6, 1.6, -1.9), (.76, -.42, -.42), (-.04, .7, -.55)) @ Matrix.Translation((0, -.8, -.45)))
