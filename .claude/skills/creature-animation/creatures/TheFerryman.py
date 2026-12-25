"""The Ferryman, a ghostly white whale with a lighthouse on its back. Sheet 09-Secret-and-Forgotten/79-81-Secret.png, row 2."""
BEATS = 4
CHAIN = [(.18, -.35, -.9), (.05, -.45, -.9), (0, -.6, -.8), (0, -1, -.1), (0, -.8, .6)]      # the way each link points


def KIND(r):
    """It swims like a real whale: slow, heavy tail beats up and down, with long side fins. The lighthouse beam sweeps around once per loop and
    lingers in front, and that is when the huge mouth slowly opens. The chains swing late, link by link."""
    X, Y, Z, path, hinge, limb = r["X"], r["Y"], r["Z"], r["path"], r["hinge"], r["limb"]
    def sweep(x): t = x / math.tau / BEATS % 1; return t + .45 * math.sin(math.tau * t) / math.tau
    sweep.steady = True
    gape = path(BEATS, (.9, 0), (1.25, -.06), (2.0, 1), (2.45, .94), (3.3, 0))
    fins = [hinge("Skull", "Head", Y, [(X, 11, 0, gape), (Z, 1.5, .5)]), hinge("Jaw", "Skull", Y, [(X, -40, 0, gape), (X, 1.2, .8)]), hinge("Island", "Spine1", Z, []), hinge("Lamp", "Island", Z, [(Z, 360, 0, sweep)]),
            *r["pair"](limb, "Fin", "Body", X, [(Y, 9, 6, .3), (X, 7, 2, 1.7), (Z, 5, 3, 1)], bones=4, lag=.6),
            *r["pair"](limb, "Fluke", "TailTip", -Y, [(X, 5, 7, 3.6), (Y, 4, 5, 3.9)], bones=3, lag=.6)]
    for side, k, late in (("Right", 1, 0), ("Left", -1, .7)):
        for j, d in enumerate(CHAIN):
            n = f"{side}Chain{j + 1}"; fins.append(hinge(n, f"{side}Chain{j}" if j else "Spine1", Vector((d[0] * k, d[1], d[2])), [(X, 7 if j else 8, 1 + late + .75 * j), (Y, -(4 if j else 5) * k, 2 + late + .7 * j)]))
    return dict(spine=["Head", "Body", "Spine1", "Spine2", "Tail", "TailTip"], axis=X, wave=.75, turn=(2, 3, 17), lobes=None, seconds=2.2, beats=BEATS, bob=.7, roll=1.5, fins=fins)


m = StudModel("TheFerryman", [("Bone", "F4EFF1", True), ("BoneDeep", "D9D3E3", True), ("Lilac", "B5AECB", True), ("Slate", "6F6B8C", True), ("Mist", "BDEAF3", True), ("Cyan", "3FE0F2", True), ("Rock", "3A3947", True),
    ("RockDeep", "26252F", True), ("RockLight", "555366", True), ("Glow", "35EAF7", False), ("Light", "D6FDFF", False), ("Ink", "14152B", False), ("Maw", "173A5C", False)], OUT)
c = 2.8; s = (c, c, c); NOSE, BOTTOM = 19.9, -5.9
NAMES = {"b": "Bone", "d": "BoneDeep", "l": "Lilac", "s": "Slate", "m": "Mist", "k": "Rock", "K": "RockLight"}
def box(part, at, size, name, f=Matrix.Identity(4)): m.grid(part, {(0, 0, 0): name}, size, f @ Matrix.Translation([a - b / 2 for a, b in zip(at, size)]))
for part, at in (("Head", (0, 8.5, 1.4)), ("Skull", (0, 8.5, 1.4)), ("Jaw", (0, 9.6, .4)), ("Torso", (0, 0, 0)), ("Tail", (0, -11.3, 2.6))): m.part(part, at)

# ---- body. The throat folds are columns of blocks in two colors
place = lambda n: at_middle(c, NOSE - n * c, BOTTOM)
skull = slices([("03", "b"), ("33", "b"), ("35", "b"), ("35", "b")], NAMES, 2)
jaw = slices([("30", "lm"), ("53", "lm"), ("53", "lm"), ("53", "lm")], NAMES)
torso = slices([("3553", "bblm"), ("3553", "kblm"), ("3553", "kblm"), ("3553", "kblm"), ("3530", "kbll"), ("3330", "bdll"), ("3000", "d"), ("3000", "d")], NAMES)
jaw.update({(i, j, k): "Mist" if abs(i) == 1 else "Lilac" for i, j, k in jaw}); jaw.update({(i, -3, 1): "Slate" for i in (-2, 2)})
for i in (-2, 2): skull[i, -3, 2] = "Ink"; torso.update({(i, -2, 2): "Slate", (i, -3, 2): "Cyan", (i, -4, 1): "Cyan", (i, -5, 1): "Slate"})
m.grid("Skull", skull, s, place(0)); m.grid("Jaw", jaw, s, place(0)); m.grid("Torso", torso, s, place(4)); m.grid("Tail", slices([("10", "d")], NAMES, 2), s, place(12))
box("Jaw", (0, 14, -.9), (8.2, 9, 1.4), "Maw"); box("Skull", (0, 14, .3), (8.2, 9, 1.4), "Maw"); box("Head", (0, 8.4, -.6), (12.6, 1, 5), "Maw")

# ---- angry eyes on the sides of the head, each under a heavy brow
for g in (Matrix.Identity(4), MIRROR):
    box("Skull", (6.2, 13.4, .75), (1.9, 2, 1.3), "Glow", g)
    box("Skull", (0, 0, 0), (5.2, 1.5, 1.3), "Bone", g @ frame((6.3, 13.6, 2.2), (.6, -.72, .36), (0, 0, 1)))

# ---- the island: the back is painted like rock. A lighthouse and four iron posts stand on it
LX, LY, G = 0, -2.9, BOTTOM + 4 * c; LAMP = G + 5.2
m.part("Island", (0, LY, G - 1)); m.part("Lamp", (0, LY, LAMP + 1.2))
m.grid("Island", {(0, 0, k): "Rock" for k in range(2)}, (3.6, 3.6, 2.4), Matrix.Translation((-1.8, LY - 1.8, G - .1)))
box("Island", (0, LY, G + 2.7), (1, 3.9, 2), "Glow"); box("Island", (0, LY, G + 2.7), (3.9, 1, 2), "Glow")
box("Island", (0, LY, LAMP), (5, 5, .9), "RockDeep")
for z, w, h in ((3, 5, 1), (3.9, 3.2, 1), (5.1, 1, 1.8)): box("Island", (0, LY, LAMP + z), (w, w, h), "RockDeep" if w > 4 else "Rock")
for x in (-3.4, 3.4):
    box("Island", (x, LY + 3.4, G + 1.1), (1.1, 1.1, 3.4), "RockLight")
box("Lamp", (0, LY, LAMP + 1.45), (2.6, 2.6, 2.3), "Light")
for y, long, w in ((-2.6, 3, 1.8), (-5.6, 3.4, 3), (-9.2, 4, 4.4)): box("Lamp", (0, LY + y, LAMP + 1.45), (w, long, .8 + w * .25), "Glow" if w != 3 else "Light")
box("Lamp", (0, LY + 2.2, LAMP + 1.45), (1.6, 2, 1.2), "Glow")

# ---- fins and flukes: bone at the root, ghost light at the tips
GHOST = {"b": "Bone", "d": "BoneDeep", "m": "Mist", "c": "Cyan", "s": "Slate"}; q = 2.7
at = (5.6, 5.8, -2.4); both_sides(m, "Fin", at, drawn_flat(["bbbm..", ".bsmcc", "....cc"], GHOST), (q, q, 1.3), frame(at, (.56, -.62, -.50), (.12, .62, -.72)) @ Matrix.Translation((-1, -q, -.65)))
at = (.7, -14.8, 3.9); q = 3; both_sides(m, "Fluke", at, drawn_flat(["bmc.", ".mcc"], GHOST), (q, q, 1.3), frame(at, (.62, -.76, .2), (.76, .62, 0)) @ Matrix.Translation((-1, -q, -.65)))

# ---- chains: links that lie flat and stand up in turn
for side, g in (("Right", Matrix.Identity(4)), ("Left", MIRROR)):
    p = Vector((5.7, -4.5, 4.6))
    for j, d in enumerate(CHAIN):
        d = Vector(d).normalized(); part = f"{side}Chain{j + 1}"; m.part(part, g @ p); w, h = (1.7, .7) if j % 2 else (.7, 1.7)
        box(part, (1.2, 0, 0), (2.9, w, h), "Rock" if j % 2 else "RockLight", g @ frame(p, d, (1, 0, 0))); p = p + d * 2.4
