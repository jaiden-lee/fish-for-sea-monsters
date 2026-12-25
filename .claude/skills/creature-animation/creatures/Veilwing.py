"""Veilwing, a purple cosmic manta with crescent moons on its wings, back spikes and twin whip tails. Sheet 07-The-Void-3000m/58-60.png, row 1."""


def KIND(r):
    """A Ray with two whips instead of one tail. The wings beat in slow, wide waves that run out to the tips and a little back."""
    X, Y, Z = r["X"], r["Y"], r["Z"]; wings = r["pair"](r["limb"], "Wing", "Body", X, [(Y, 10, 3.5, 0), (X, 2.5, 1.5, 1.5)], bones=4, lag=.7)
    for w in wings:                       # modeled hanging down, so the beat leans upward: the tips curl above the back
        up = -1 if w["part"] == "RightWing" else 1
        for b in w["bones"]: b["moves"] = [(*q, lambda x, up=up: math.sin(x) + up * .45) if i == 0 and up < 0 else (*q, lambda x: math.sin(x) - .45) if i == 0 else q for i, q in enumerate(b["moves"])]
    whips = [r["limb"](f"{side}Whip", "Body", -Y, [(X, 5, 4, 1.6 + late), (Z, 4, 2.5, late)], bones=4, lag=.8) for side, late in (("Right", 0), ("Left", .35))]
    return dict(spine=["Head", "Body"], axis=X, wave=.25, turn=(3, 2, 2), lobes=None, seconds=3.2, bob=.45, roll=1, fins=[*wings, *whips, r["ripple"]("DorsalFin", "Body", Z, (2, 4, 7))])


m = StudModel("Veilwing", [("Purple", "662199", True), ("PurpleDeep", "551A84", True), ("Dark", "431468", True), ("Violet", "A63DD6", True), ("VioletDeep", "8C30BE", True), ("Cream", "F6E6D8", True), ("CreamDeep", "DEC4B4", True),
    ("Magenta", "FF35D0", True), ("MagentaDeep", "DB1FB4", True), ("Glow", "FF2FA8", False), ("Hot", "FFD6F2", False)], OUT)
c = 1.6; s = (c, c, c); NOSE, LOW = 10.8, -3.6
NAMES = {"p": "Purple", "q": "PurpleDeep", "d": "Dark", "v": "Violet", "w": "VioletDeep", "c": "Cream", "e": "CreamDeep"}
m.part("Head", (0, 5.1, -.7)); m.part("Torso", (0, 0, 0))

# body: a cream beak, a wide head and a violet ridge down the back
body = slices([("0010", "c"), ("0130", "vvcc"), ("0553", "vvpc"), ("0553", "vppc"), ("1553", "wppe"), ("1330", "vppd"), ("1330", "wppd"), ("1330", "vppd"), ("0330", "vppd"), ("0310", "vppd")], NAMES)
for i, j, k in body:
    if k == 2 and i == 0 and j < -2: body[i, j, k] = "Violet"
    if abs(i) == 2 and (j, k) in ((-3, 2), (-4, 2)): body[i, j, k] = "Glow"
m.grid("Torso", body, s, at_middle(c, NOSE, LOW))
def box(part, size, f, color): m.grid(part, {(0, 0, 0): color}, size, f @ Matrix.Translation([-q / 2 for q in size]))
box("Head", (1.0, 1.3, 1.5), Matrix.Translation((0, NOSE - .4, LOW + .75 * c)) @ Matrix.Rotation(.3, 4, "X"), "Cream")      # the hook of the beak
for k in (1, -1):                         # a slanted horn over each eye, a glint and a cheek fang
    m.grid("Head", {(0, i, 0): "Violet" for i in range(3)}, (1.3, 1.9, 1.0), Matrix.Translation((k * 3.6, NOSE - 1.7 * c, LOW + 2.75 * c)) @ Matrix.Rotation(-.36, 4, "X") @ Matrix.Translation((-.6, -5.7, -.3)))
    box("Head", (.7, .7, .7), Matrix.Translation((k * (2.5 * c - .2), NOSE - 2 * c - .2, LOW + 2.45 * c)), "Hot"); box("Head", (1, 1.1, 1.8), Matrix.Translation((k * 2.3, NOSE - 4 * c, LOW - .3)), "Cream")

# wings: flat sheets that hang down a little, with a crescent moon on each
WING = ["pp.....", "pppp...", "ppccp..", "pccppp.", "pccppc.", "ppccppp", "vvppppp", ".vv.ppv", ".....vv", "......v"]
both_sides(m, "Wing", (1.5, -.8, -.4), drawn_flat(WING, NAMES), (1.45, c, 1.1), frame((1.4, -1.0 - c / 2, -.4), (.92, 0, -.38), (0, 1, 0)) @ Matrix.Translation((0, 0, -1.0)))
m.part("DorsalFin", (0, 1.5, LOW + 4 * c)); m.grid("DorsalFin", drawn(["..vv...", ".wv..vv", "wwvwwv."], NAMES), s, at_middle(c, 4.2, LOW + 6 * c))

# two whip tails with pearl blocks and a magenta crystal at the end
for k, part in ((1, "RightWhip"), (-1, "LeftWhip")):
    m.part(part, (k * .8, -4.6, -.6)); f = frame((k * .8, -4.2, -.6), (k * .12, -1, .1), (0, 0, 1))
    m.grid(part, {(i, 0, 0): "Cream" if i in (2, 4) else "Purple" for i in range(6)}, (1.55, 1.05, 1.05), f @ Matrix.Translation((0, -.52, -.52)))
    box(part, (2.0, 2.0, 2.0), f @ Matrix.Translation((10.2, 0, 0)), "Magenta"); box(part, (4.2, 1.2, 1.2), f @ Matrix.Translation((10.4, 0, 0)), "MagentaDeep")
