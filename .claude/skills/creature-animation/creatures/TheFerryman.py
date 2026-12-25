"""The Ferryman, a ghostly white whale with a lighthouse on its back. Sheet 09-Secret-and-Forgotten/79-81-Secret.png, row 2."""
BEATS = 4
TAIL, TAIL_TIP, STEM_END = -6.5, -10., -13.5      # where the last two spine bones start and end
CHAIN = [(.42, -.3, -.85), (.12, -.35, -.9), (0, -.45, -.9), (0, -.75, -.65), (0, -1, -.05), (0, -.8, .55)]      # the way each link points


def KIND(r):
    """It swims like a real whale: slow, heavy tail beats up and down, with long side fins. The lighthouse beam sweeps around once per loop and
    lingers in front, and that is when the huge mouth slowly opens. The chains swing late, link by link."""
    X, Y, Z, path, hinge, limb = r["X"], r["Y"], r["Z"], r["path"], r["hinge"], r["limb"]
    def sweep(x): t = x / math.tau / BEATS % 1; return t + .45 * math.sin(math.tau * t) / math.tau
    sweep.steady = True
    gape = path(BEATS, (.9, 0), (1.25, -.06), (2.0, 1), (2.45, .94), (3.3, 0))
    fins = [hinge("Skull", "Head", Y, [(X, 11, 0, gape), (Z, 1.5, .5)]), hinge("Jaw", "Skull", Y, [(X, -40, 0, gape), (X, 1.2, .8)]), hinge("Island", "Spine1", Z, []), hinge("Lamp", "Island", Z, [(Z, 360, 0, sweep)]),
            *r["pair"](limb, "Fin", "Body", X, [(Y, 9, 6, .3), (X, 7, 2, 1.7), (Z, 5, 3, 1)], bones=4, lag=.6),
            *r["pair"](limb, "Fluke", "TailTip", -Y, [(X, 5, 4, 4.8), (Y, 2, 2, 5.2)], bones=4, lag=.45)]
    for side, k, late in (("Right", 1, 0), ("Left", -1, .7)):
        for j, d in enumerate(CHAIN):
            n = f"{side}Chain{j + 1}"; fins.append(hinge(n, f"{side}Chain{j}" if j else "Spine1", Vector((d[0] * k, d[1], d[2])), [(X, 6 if j else 7, 1 + late + .6 * j), (Y, -(3 if j else 4) * k, 2 + late + .55 * j)]))
    rig = r["SeaRig"]; fit = rig._fit
    def _fit(self):
        """The last two spine bones end where the flukes start, so the stem and the flukes bend as one curve."""
        fit(self); move = self.parts["Tail"].location.y - TAIL; tip, end = TAIL_TIP + move, STEM_END + move; self.cuts[-2:] = [tip, end]; out = []
        for n, parent, at, face, size in self.bones:
            if n == "Tail": size = self.cuts[-3] - tip
            if n == "TailTip": at, size = Vector((0, tip, at.z)), tip - end
            out.append((n, parent, at, face, size))
        self.bones = out
    rig._fit = _fit                                                               # only for this creature
    return dict(spine=["Head", "Body", "Spine1", "Spine2", "Tail", "TailTip"], axis=X, wave=.75, turn=(2, 3, 20), lobes=None, seconds=2.2, beats=BEATS, bob=.7, roll=1.5, fins=fins)


m = StudModel("TheFerryman", [("Bone", "F4EFF1", True), ("BoneDeep", "D9D3E3", True), ("Lilac", "B5AECB", True), ("Slate", "6F6B8C", True), ("Mist", "BDEAF3", True), ("Cyan", "3FE0F2", True), ("Rock", "3A3947", True),
    ("RockDeep", "26252F", True), ("RockLight", "555366", True), ("Glow", "35EAF7", False), ("Light", "D6FDFF", False), ("Ink", "14152B", False), ("Maw", "173A5C", False)], OUT)
c, long = 1.7, 1.96; s = (c, long, c); NOSE, BOTTOM = 21.8, -5.9; I4 = Matrix.Identity(4)
NAMES = {"b": "Bone", "d": "BoneDeep", "l": "Lilac", "s": "Slate", "m": "Mist", "k": "Rock", "K": "RockLight"}
def box(part, at, size, name, f=I4): m.grid(part, {(0, 0, 0): name}, size, f @ Matrix.Translation([a - b / 2 for a, b in zip(at, size)]))
for part, at in (("Head", (0, 8.5, 1.4)), ("Skull", (0, 8.5, 1.4)), ("Jaw", (0, 9.6, .4)), ("Torso", (0, 0, 0)), ("Tail", (0, TAIL, .9))): m.part(part, at)

# ---- body: one long arc, highest behind the head, that thins out into the tail stem. The throat folds are columns in two colors
place = lambda n: at_middle(c, NOSE - n * long, BOTTOM)
skull = slices([("003", "b"), ("005", "b"), ("035", "b"), ("035", "b"), ("055", "b"), ("057", "b"), ("157", "b")], NAMES, 4)
jaw = slices([("3000", "b"), ("5300", "b"), ("5530", "b"), ("5530", "b"), ("5553", "b"), ("7553", "b"), ("7753", "b")], NAMES)
torso = slices([("3577753", "b"), ("3577753", "b"), ("3577750", "b"), ("3577530", "b"), ("3575500", "b"), ("3555300", "b"), ("0355300", "b"), ("0353000", "b"), ("0333000", "b"), ("0033000", "b")], NAMES)
for cells, first in ((skull, 0), (jaw, 0), (torso, 7)):
    for i, j, k in cells:                                                                  # white ridge, lilac sides, grooved belly
        n, x = first - j - 1, abs(i)
        cells[i, j, k] = ("Lilac" if x % 2 else "Bone" if k > 1 else "Mist") if k < 3 + (n < 7) and n < 11 else "BoneDeep" if k == 6 and x else ("Bone", "Bone", "BoneDeep", "Lilac")[x] if k > 3 else ("BoneDeep", "BoneDeep", "Lilac", "Lilac")[x]
def paint(cells, name, *spots): cells.update({(i * x, j, k): name for x, j, k in spots for i in (-1, 1) if (i * x, j, k) in cells})
paint(torso, "Cyan", (2, -2, 5), (3, -4, 3), (2, -7, 4)); paint(torso, "Slate", (2, -3, 5), (3, -3, 3), (2, -8, 4)); paint(torso, "Rock", (2, -5, 5), (2, -6, 5))      # three glowing holes on each side, each with one dark edge, and the edge of the rock
paint(skull, "Slate", (1, -4, 5), (3, -7, 4)); paint(skull, "Ink", (3, -6, 4))
torso.update({(i, -1 - j, 6): "RockLight" if (i + j) % 3 == 0 else "Rock" for j in range(3, 7) for i in (-1, 0, 1)})
m.grid("Skull", skull, s, place(0)); m.grid("Jaw", jaw, s, place(0)); m.grid("Torso", torso, s, place(7)); m.grid("Tail", slices([("33", "d")], NAMES, 3), s, place(17))

# ---- the mouth: a dark line around the jaw that steps down to the corners. It is the floor of the open mouth too
for n, half, z in ((0, 1.5, .85), (1, 2.5, .45), (5, 3.5, -.25)): front = NOSE - n * long + .1; box("Jaw", (0, (front + 8.4) / 2, z), (half * 2 * c + .2, front - 8.4, .55), "Maw")
box("Skull", (0, 14.2, 1.25), (4.6, 11, .9), "Maw"); box("Head", (0, 8.8, 0), (8, 1.2, 3), "Maw")

# ---- glowing eyes on the corners of the head that look ahead and out, each in a dark socket under a heavy brow
for g in (I4, MIRROR):
    f = g @ frame((5.75, 12., 1.85), (.72, -.72, .16), (-.1, .1, 1))                       # x runs outward, -z looks out
    box("Skull", (0, 0, 0), (3.6, 1.9, .9), "Ink", f); box("Skull", (0, -.15, -.25), (2.9, 1.4, .9), "Glow", f)
    box("Skull", (0, 0, 0), (4.6, 1.2, 1.9), "Bone", f @ Matrix.Translation((-.3, 1.45, -.3)) @ Matrix.Rotation(math.radians(5), 4, "Z"))

# ---- the island: a little rock on the back, with a fence and the lighthouse on it
LX, LY, G = 0, -1.7, 5.9; LAMP = G + 7.
m.part("Island", (0, LY, G - 2)); m.part("Lamp", (0, LY, LAMP + 1.2))
R45 = Matrix.Translation((0, LY, 0)) @ Matrix.Rotation(math.radians(45), 4, "Z") @ Matrix.Translation((0, -LY, 0))
for z, w, h, name in ((G + .5, 4.6, 1.2, "RockDeep"), (G + 2.3, 3.5, 2.8, "Rock"), (G + 4.8, 2.9, 2.6, "Rock"), (LAMP + 2.75, 4.2, .7, "Rock"), (LAMP + 3.5, 2.4, 1, "RockDeep"), (LAMP + 4.4, 1.3, 1, "Rock"), (LAMP + 5.5, .6, 1.6, "RockDeep")): box("Island", (0, LY, z), (w, w, h), name)
for z, w, h, name in ((LAMP - .35, 4.4, .7, "RockDeep"), (LAMP - .8, 3.6, .6, "Rock")): box("Island", (0, LY, z), (w, w, h), name, R45 if z < LAMP else I4)
for z, w, d, h in ((G + 2.4, 1.2, 3.8, 1.8), (G + 4.9, .9, 3.2, 1.4)): box("Island", (0, LY, z), (w, d, h), "Glow"); box("Island", (0, LY, z), (d, w, h), "Glow")
for x in (-1.25, 1.25):
    for y in (-1.25, 1.25): box("Island", (x, LY + y, LAMP + 1.2), (.5, .5, 2.6), "RockDeep")
for x in (-3.4, 3.4):
    for y in (2.7, -2.7): box("Island", (x, LY + y, G + .5), (.65, .65, 4.2), "RockLight"); box("Island", (x, LY + y, G + 2.5), (1.15, 1.15, .7), "RockDeep")
    box("Island", (x, LY, G + 1.2), (.4, 5.4, .4), "Rock")
box("Lamp", (0, LY, LAMP + 1.2), (2., 2., 2.2), "Light")
for y, long, w, name in ((-2.6, 3.4, 1.2, "Light"), (-6, 3.6, 1.8, "Light"), (-9.9, 4.4, 2.5, "Light")): box("Lamp", (0, LY + y, LAMP + 1.2), (w, long, w * .8), name)
box("Lamp", (0, LY + 2.2, LAMP + 1.2), (1.1, 2.4, .9), "Glow")

# ---- long pointed flippers and wide flukes: bone at the root, ghost light at the torn tips
GHOST = {"b": "Bone", "d": "BoneDeep", "m": "Mist", "c": "Cyan", "s": "Slate"}; q = 1.75
at = (5., 6.6, -1.6); both_sides(m, "Fin", at, drawn_flat(["bbbbm.....", "bbsbbmmc..", ".bbdsmmccc", ".....mcc.."], GHOST), (2.05, q, 1.2), frame(at, (.60, -.64, -.47), (.12, .62, -.72)) @ Matrix.Translation((-1.2, -.5 * q, -.6)))
at = (.6, -12.8, .6); q = 1.8; f = frame(at, (.80, -.57, .17), (.57, .80, 0)); fluke = drawn_flat(["bbm......", "bbmmmcc..", "..mmmcccc", "....c..cc"], GHOST)
for part, g in (("RightFluke", I4), ("LeftFluke", MIRROR)):
    m.part(part, g @ Vector(at))
    for a, b, thick in ((0, 2, 3.6), (2, 4, 2.2), (4, 9, 1.3)): m.grid(part, {k: v for k, v in fluke.items() if a <= k[0] < b}, (q, q, thick), g @ f @ Matrix.Translation((.2, -1.45 * q, -thick / 2)))      # as thick as the stem at the root, thin at the tips

# ---- chains: links that lie flat and stand up in turn
for side, g in (("Right", I4), ("Left", MIRROR)):
    p = Vector((3.9, -4., 4.))
    for j, d in enumerate(CHAIN):
        d = Vector(d).normalized(); part = f"{side}Chain{j + 1}"; m.part(part, g @ p); f = g @ frame(p, d, (1, 0, 0) if j else (0, 1, 0))
        box(part, (.95, 0, 0), (2.4, *((.55, 1.25) if j % 2 else (1.25, .55))), "Rock" if j % 2 else "RockLight", f)
        p = p + d * 1.9
