"""Compass, a nautilus with a compass star on its striped shell. Sheet 03-Sunken-City-150m/19-21.png, row 2."""
def KIND(r):
    """A stiff shell that rocks at the neck, a head that nods against it, and four pairs of tentacles that wave from base to tip."""
    X, Y, Z = r["X"], r["Y"], r["Z"]; arms = []
    for i in range(4):
        for side, k, late in (("Right", 1, 0), ("Left", -1, .5)):
            arms.append(r["limb"](f"{side}Tentacle{i + 1}", "Head", Y, [(X, 6, 6, 0), (Z, 4 * k, (3 if i == 0 else 5) * k, 1.4)], bones=3, lag=.95, delay=.6 + i * .75 + late))
    return dict(spine=["Head", "Body"], axis=X, wave=.35, turn=(3, 3, 2), lobes=None, seconds=2.4, bob=.18, roll=2.5, fins=[r["hinge"]("Shell", "Body", -Y, [(X, 3.5, .9)]), *arms])


m = StudModel("Compass", [("Orange", "FF7A14", True), ("OrangeDeep", "E85A05", True), ("Cream", "FFE6BC", True), ("CreamDeep", "F0CC96", True), ("Red", "A92A0C", True), ("Sun", "FFC830", True), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
NAMES = {"o": "Orange", "d": "OrangeDeep", "c": "Cream", "k": "CreamDeep", "r": "Red", "s": "Sun", "I": "Ink"}
m.part("Head", (0, -.65, 0)); m.part("Shell", (0, -.6, 0))
def shaped(wide, skin):
    """A symmetric body seen from the side, nose to the left: how wide each column of blocks is, then its color."""
    return {(i, -1 - j, len(wide) - 1 - r): NAMES[skin[r][j]] for r, row in enumerate(wide) for j, w in enumerate(row) for i in range(-(int(w) // 2), int(w) // 2 + 1) if w != "0"}

# shell: the star fills its side, stripes run around the rim, and the coil stands out low in front
c = .84
shell = shaped(["0033300", "0355530", "3555553", "3555555", "3555555", "3555553", "0555530", "0033300"],
               ["..oco..", ".ccrcc.", "ccrrrco", "orrsrrc", "ccrrrco", "dccrccc", "dddccd.", "dddkdk."])
shell.update({(i, -1 - j, 2 - r): NAMES[ch] for i in (-3, 3) for r, row in enumerate(["ddd", "dcd", "dcc"]) for j, ch in enumerate(row)})
m.grid("Shell", shell, (c, c, c), at_middle(c, .3, -3.4))

# head: a cream face under a spotted hood
h = .76
head = shaped(["0333", "3555", "0555", "0555", "0033"], ["oooo", "oooo", "kkkk", "kkkk", "kkkk"])
for i in (-2, 2): head.update({(i, -j, k): "Ink" for j in (2, 3) for k in (1, 2)}); head[i, -3, 3] = "Cream"
head[0, -3, 4] = head[0, -1, 3] = "Cream"
m.grid("Head", head, (h, h, h), at_middle(h, 2.7, -1.9))
e = .38; f = Matrix.Translation((2.5 * h + .05 - e, 2.7 - h + .05 - e, -1.9 + 2.9 * h - e))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), g)

# tentacles: one picture each, that curls at the end
t = .62
for i, (at, along, up, rows) in enumerate((((.55, 1.7, -.75), (.32, 1, .02), (0, 0, 1), ["x....", "xxxxx"]), ((1.45, 1.5, -.95), (.9, 1, -.12), (0, 0, 1), ["x....", "xxxxx"]),
                                           ((.45, 1.7, -1.3), (.12, 1, -.5), (0, 0, 1), ["x....", "xxxxx"]), ((1.2, 1.4, -1.45), (.6, 1, -.65), (0, 0, 1), ["x....", "xxxxx"]))):
    cells = {(len(row) - 1 - q, -r, 0): "Cream" for r, row in enumerate(rows) for q, ch in enumerate(row) if ch == "x"}
    both_sides(m, f"Tentacle{i + 1}", at, cells, (t, t, t), frame(at, along, up) @ Matrix.Translation((-.2, t / 2, -t / 2)))
