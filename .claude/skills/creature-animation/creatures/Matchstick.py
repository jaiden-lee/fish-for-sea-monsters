"""Matchstick, a silver oarfish with a flame crest and long fiery streamers. Sheet 06-Volcanic-Trench-1500m/46-48.png, row 1."""


def KIND(r):
    """Serpent, plus streamers from the crest and the chin that trail late in long, flowing waves."""
    X, Y, Z, limb = r["X"], r["Y"], r["Z"], r["limb"]; back = (0, -1, 0); fins = []
    # moves: a side sway and a rise and fall. Each bone moves later than the one before, so the wave runs to the tip
    fins.append(limb("TopStreamer", "Spine2", back, [(Z, 5, 1.5, 0), (X, 4, 1.5, .9)], bones=5, lag=.85, delay=3.0))
    for side, k, late in (("Right", 1, 0), ("Left", -1, .5)):
        fins.append(limb(side + "Streamer", "Spine2", back, [(Z, 5, 1.5, 0), (X, 4, 1.5, 1.2)], bones=5, lag=.85, delay=3.7 + late))
        for n in range(2): fins.append(limb(f"{side}Whisker{n + 1}", "Head", back, [(Z, 6, 2, 0), (X, 6, 2, 1.1)], bones=4, lag=.85, delay=.8 + .6 * n + late))
    return {**r["KINDS"]["Serpent"], "turn": (6, 17, 36), "seconds": 2.0, "bob": .15, "fins": fins}


m = StudModel("Matchstick", [("Silver", "D3D1E2", True), ("SilverLight", "ECEAF5", True), ("Cream", "FDE0B4", True), ("Red", "EA1719", True), ("RedDeep", "B80E18", True), ("Orange", "FE6A10", True),
    ("Yellow", "FFBE22", True), ("Ink", "1C1018", False), ("Amber", "FFA800", False)], OUT)
c, long = 1.1, 1.4; NOSE = 10.9; NAMES = {"s": "Silver", "l": "SilverLight", "c": "Cream", "r": "Red", "d": "RedDeep", "o": "Orange", "y": "Yellow", "a": "Amber"}
m.part("Head", (0, 7.4, 0)); m.part("Torso", (0, 0, 0)); m.part("Tail", (0, -7.9, 0))

# a long silver body with a cream belly, red marks on each side, and a red mane that sweeps back from the head
body = slices([("010", "l"), ("133", "rac"), ("333", "rac")] + [("333", "ssc")] * 8 + [("331", "ssc"), ("130", "ssc"), ("110", "rrr")], NAMES, -1)
for j in (-5, -8, -11): body.update({(i, j, 0): "Red" for i in (-1, 1)})
mane = drawn(["....rroy", "..rrro..", "drrro...", "dddddddddd"], NAMES)
body.update({(i, j - 2, k + 6): v for (i, j, k), v in mane.items()})
m.grid("Torso", body, (c, long, c), at_middle(c, NOSE, -c / 2))

# angry eyes: a slit on the amber block, under a slanted brow
for g in (Matrix.Identity(4), MIRROR):
    m.grid("Head", {(0, 0, 0): "Ink"}, (.34, .34, .9), g @ Matrix.Translation((1.5 * c - .27, NOSE - long - .27, -.45)))
    m.grid("Head", {(0, 0, 0): "Red"}, (.8, 2.6, .5), g @ frame((1.5, NOSE - long + .2, .74), (1, .2, 0), (-.2, .95, -.3)) @ Matrix.Translation((-.3, -2.2, -.1)))


def ribbon(name, start, levels, colors, to, e=.75, long=1.7):
    """A thin streamer that runs from start toward `to`, one block per level, with an extra block wherever it steps up or down."""
    cells = {}
    for n, z in enumerate(levels):
        for k in range(min(z, levels[n - 1] if n else z), max(z, levels[n - 1] if n else z) + 1): cells[n, k, 0] = NAMES[colors[n]]
    m.part(name, start); m.grid(name, cells, (long, e, e), frame(start, to, (0, 0, 1)) @ Matrix.Translation((0, -e / 2, -e / 2)))
ribbon("TopStreamer", (0, 1.2, 4.3), [0, 0, 0, -1, -1, 0], "rrrooy", (0, -1, .16))
for side, k in (("Right", 1), ("Left", -1)):
    ribbon(side + "Streamer", (k * .3, 3.6, 3.4), [0, 0, 0, 0, -1, -1], "rrrooy", (k * .36, -1, .12))
    for n, (at, to) in enumerate([((1.2, 7.0, -1.3), (.55, -1, -.12)), ((.8, 7.4, -1.4), (.35, -.8, -.72))]):
        part = f"{side}Whisker{n + 1}"; at = (k * at[0], at[1], at[2]); m.part(part, at)
        f = frame(at, (k * to[0], to[1], to[2]), (0, 0, 1)); m.grid(part, {(i, 0, 0): NAMES["rroy"[i]] for i in range(4)}, (1.4, .65, .65), f @ Matrix.Translation((-.3, -.32, -.32)))

m.grid("Tail", drawn(["..oy", "rro.", "..oy"], NAMES), (c, 1.1, c), at_middle(c, NOSE - 14 * long + .3, 1.5 * c))
