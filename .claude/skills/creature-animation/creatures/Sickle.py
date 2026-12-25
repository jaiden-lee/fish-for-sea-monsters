"""Sickle, a midnight blue thresher shark with a huge purple sickle for a tail. Sheet 05-The-Abyss-800m/40-42.png, row 3."""
def KIND(r):
    """The stock Fish, but the long upper tail blade is its own whip: five bones that each follow the one before a little later."""
    k = dict(r["KINDS"]["Fish"]); Z = r["Z"]
    k.update(turn=(5, 10, 24), lobes=None, seconds=1.5)
    k["fins"] = [*k["fins"], r["limb"]("Blade", "Tail", (0, -1, 0), [(Z, 7, 1.5, math.tau * .8 + .5)], bones=5, lag=.5)]
    return k


m = StudModel("Sickle", [("Navy", "262C7E", True), ("NavyLight", "343B9A", True), ("NavyDeep", "1B2061", True), ("Grey", "C6C8DE", True),
    ("Violet", "4B2AA8", True), ("Purple", "A524FF", True), ("Orchid", "C45CFF", True), ("Glow", "46F5F5", True), ("Dark", "0E1138", False), ("Cyan", "46F5F5", False)], OUT)
c = 1.1; FRONT, LOW = 8.7, -1.65; T = Matrix.Translation
NAMES = {"n": "Navy", "l": "NavyLight", "d": "NavyDeep", "g": "Glow", "w": "Grey", "v": "Violet", "p": "Purple", "o": "Orchid"}
m.part("Head", (0, 4.55, .15)); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, -1.7, .24)); m.part("DorsalFin", (0, 1.3, 1.18)); m.part("AnalFin", (0, -.65, -.44)); m.part("BellyFin", (0, 3.4, -1.3))

# body: three layers, dark on top with a silver belly
body = slices([("030", "l"), ("033", "lnw"), ("333", "lnw"), ("333", "lnw"), ("333", "lnw"), ("333", "lnw"), ("333", "lnw"), ("333", "lnw"), ("131", "lnw"), ("030", "n"), ("010", "n")], NAMES)
m.grid("Torso", body, (c, c, c), at_middle(c, FRONT, LOW))


def lump(part, name, at, size, turn=0):
    """One block with its middle at `at`, and its mirror image. turn: degrees it leans, seen from the side."""
    for g in (Matrix.Identity(4), MIRROR): m.grid(part, {(0, 0, 0): name}, size, g @ T(at) @ Matrix.Rotation(math.radians(turn), 4, "X") @ T(-Vector(size) / 2))


# slanted glowing eyes, glowing gills and pale bars on the flank
x = 1.5 * c
lump("Head", "Dark", (x - .1, 6.15, .4), (.5, 1.9, 1.0), -20); lump("Head", "Cyan", (x - .02, 6.2, .35), (.5, 1.35, .6), -20);
for y in (4.5, 4.0, 3.5): lump("Head", "Cyan", (x - .1, y, .05), (.32, .24, 1.35))
for y in (1.6, .9): lump("Torso", "Grey", (x - .1, y, .75), (.32, .28, .9), 25)

# fins: a lighter front edge and one glowing slash
for part, rows, front, top, s in (("DorsalFin", ["..l", ".lg", "lgn"], 2.5, 4.85, 1.1), ("AnalFin", ["ln"], -.9, -.45, .85), ("BellyFin", ["ln", ".d"], 4.3, -1.55, .9), ("Tail", ["nn.", ".nn", "..d"], -1.7, .5, .95)):
    m.grid(part, drawn(rows, NAMES), (s * .9, s, s), T((-s * .45, front, top)))
# the blade: navy at the root, then violet, with a bright purple cutting edge
s = .95; m.part("Blade", (0, -2.2, .88)); m.grid("Blade", drawn(["...voooop", "..vvpp...", ".nvp.....", "nnp......", "n........"], NAMES), (s, s, s), T((-s / 2, -1.7, 4.95)))
s = 1.2; both_sides(m, "Fin", (1.3, 2.5, -.73), drawn_flat(["lll.", "nggl"], NAMES), (s, s, s * .5), frame((1.2, 2.6, -.8), (.76, -.47, -.46), (0, .4, 1)) @ T((0, -s, -s * .25)))
