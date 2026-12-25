"""Paper Tiger, a shark folded from cream paper with tiger stripes and a red stamp. Sheet 09-Secret-and-Forgotten/82-84-Secret.png, row 3."""
BEATS = 5


def KIND(r):
    """A stiff-nosed shark swim. Once per loop it folds itself: from front to back every fin creases and lies down flat on its facet and the mouth
    shuts, until only a flat paper dart is left. It holds that for a moment. Then the fins snap open one by one, and the jaw bites."""
    X, Y, Z, path, hinge = r["X"], r["Y"], r["Z"], r["path"], r["hinge"]; sin = math.sin
    def fold(late, tip=False):
        """0 is open, 1 is folded flat. The outer half creases first and opens last, like a real fold."""
        a = .75 + late * .7 + (0 if tip else .16); b = 2.75 + late * 1.0 + (.1 if tip else 0)
        return path(BEATS, (0, 0), (a, 0), (a + .1, -.05), (a + .42, 1), (b, 1), (b + .07, 1.02), (b + .25, -.13), (b + .42, .05), (b + .58, 0))
    fins = [hinge("DorsalFin", "Spine1", Z, [(Y, 5, 1.2, sin), (Y, 118, 0, fold(.15))]), hinge("DorsalTip", "DorsalFin", Z, [(Y, 8, 1.9, sin), (Y, -171, 0, fold(.15, True))]),
            hinge("BackFin", "Spine2", Z, [(Y, 8, 2.2, sin), (Y, -116, 0, fold(.55))]), hinge("AnalFin", "Spine2", -Z, [(Y, -8, 2.4, sin), (Y, -124, 0, fold(.6))]), hinge("ChinFin", "Body", -Z, [(Y, -6, .8, sin), (Y, 124, 0, fold(0))]),
            hinge("TailUpper", "Tail", -Y, [(Z, 13, 5.6, sin), (Y, 86, 0, fold(.75))]), hinge("TailLower", "Tail", -Y, [(Z, 15, 6.0, sin), (Y, 86, 0, fold(.75))])]
    for side, k, late in (("Right", 1, 0), ("Left", -1, .08)):
        fins += [hinge(side + "Fin", "Body", X * k, [(Y, 7 * k, .4 + late, sin), (X, 4, 1.4, sin), (Y, 120 * k, 0, fold(.02 + late))]),
                 hinge(side + "FinTip", side + "Fin", X * k, [(Y, 8 * k, 1.2 + late, sin), (Y, -173 * k, 0, fold(.02 + late, True))]),
                 hinge(side + "Pelvic", "Spine1", X * k, [(Y, 8 * k, 1.8 + late, sin), (Y, 112 * k, 0, fold(.35 + late))])]
    nod = path(BEATS, (0, 0), (3.5, 0), (3.72, -.25), (3.95, 1), (4.1, -.55), (4.28, .5), (4.43, -.35), (4.8, 0))
    bite = path(BEATS, (0, 0), (.75, 0), (1.2, -1), (2.75, -1), (3.1, 0), (3.6, 0), (3.95, .8), (4.08, -1), (4.28, .65), (4.42, -1), (4.8, 0))
    return dict(spine=["Head", "Body", "Spine1", "Spine2", "Tail", "TailTip"], wave=.8, turn=(2, 5, 30), lobes=None, seconds=1.5, beats=BEATS, bob=.16, roll=3,
        fins=[dict(part="Head", shape="hinge", facing=Y, wave=sin, bones=[dict(name="Face", parent="Head", moves=[(X, 8, 0, nod), (Z, 1.2, .5)])]),
              hinge("Jaw", "Face", Y, [(X, -19, 0, bite), (X, 1.5, 1, sin)]), *fins])


m = StudModel("PaperTiger", [("PaperLight", "FFF4DE", True), ("Paper", "FBDFB2", True), ("PaperDeep", "DDB483", True), ("Black", "3A3038", True), ("Orange", "FF7F0A", True), ("OrangeDeep", "E5640A", True),
    ("Mouth", "8C1C20", False), ("Tooth", "FFFAEE", False), ("Ink", "2A222A", False), ("Yellow", "FFD60A", False), ("Red", "E2302B", False), ("Page", "FFF4DE", False)], OUT)
S = 41.4; T = Matrix.Translation; I = Matrix.Identity(4)
Y, Z = lambda px: (320 - px) / S, lambda py: (885 - py) / S            # sheet pixels to studs, side view
NAMES = {"l": "PaperLight", "p": "Paper", "d": "PaperDeep", "b": "Black", "o": "Orange", "O": "OrangeDeep"}
def box(part, at, size, name, f=I): m.grid(part, {(0, 0, 0): name}, size, f @ T([a - b / 2 for a, b in zip(at, size)]))
for part, at in (("Torso", (0, 0, 0)), ("Head", (0, Y(190), 0)), ("Jaw", (0, 3.4, -.7)), ("Tail", (0, Y(480), .3))): m.part(part, at)

# ---- body: a paper dart with a sharp ridge
W, L, H = .76, 1.0, .82; NOSE, BOTTOM = 7.15, -1.8; place = lambda n: T((-W / 2, NOSE - n * L, BOTTOM))
head = slices([("010", "lll"), ("033", "llp"), ("155", "llp"), ("155", "llp")], NAMES, 1)
torso = slices([("1553", "llpd"), ("1553", "llpd"), ("1553", "llpd"), ("0333", "lldd"), ("0330", "llpd"), ("0110", "llpd")], NAMES)
m.grid("Head", head, (W, L, H), place(0)); m.grid("Torso", torso, (W, L * 7 / 6, H), place(4))
# the stripes: one slanted slab each, right through the body, so it shows on both sides and over the back. A second slab carries it over the ridge
DECK, LEAN = BOTTOM + 3 * H, .55
def stripe(part, y, wide, low, ridge=True, thick=.56):
    """`y` is where it crosses the edge of the back. Going down it leans toward the tail."""
    lean = Matrix(((1, 0, 0, 0), (0, 1, LEAN, y - LEAN * DECK), (0, 0, 1, 0), (0, 0, 0, 1)))
    def slab(w, z0, z1): m.grid(part, {(0, 0, 0): "Black"}, (w, thick, z1 - z0), lean @ T((-w / 2, -thick / 2, z0)))
    slab(wide * W + .12, low, DECK + .06)
    if ridge: slab(W + .12, DECK - .1, DECK + H + .06)
stripe("Head", 4.05, 5, -.6); stripe("Torso", 1.38, 5, -.85); stripe("Torso", .42, 5, -.25); stripe("Torso", -.72, 3, -.9, False); stripe("Torso", -1.7, 3, -.5, False)
OPEN = T((0, 3.4, -.7)) @ Matrix.Rotation(math.radians(-17), 4, "X") @ T((0, -3.4, .7))
m.grid("Jaw", slices([("1", "l"), ("3", "p"), ("3", "d")], NAMES), (W, L, H), OPEN @ place(1))
box("Jaw", (0, 4.4, -.95), (1.9, 2.6, .2), "Mouth", OPEN); box("Head", (0, 4.5, -.95), (2.0, 3, .24), "Mouth")
for g in (I, MIRROR):
    for y, x, h in ((5.85, .85, .75), (4.6, 1.5, .65)): box("Head", (x, y, -.95 - h / 2), (.3, .42, h + .2), "Tooth", g)
    box("Jaw", (.85, 5.2, -.65), (.3, .42, .8), "Tooth", g @ OPEN)
    # angry yellow eyes around the corners of the head, under heavy black brows
    box("Head", (0, 0, 0), (1.75, .6, .36), "Ink", g @ frame((1.56, 4.72, .56), (.42, -.85, .2), (0, 0, 1)))
# the eyes and the red stamp go right through, so each block shows on both sides. The stamp is the mark of the king that tigers wear
box("Head", (0, 4.76, .1), (3.92, .9, .68), "Yellow"); box("Head", (0, 4.84, .12), (4.0, .34, .44), "Ink")
for y, z, w, h, d, name in ((0, 0, 1.3, 1.3, .08, "Red"), (0, 0, .98, .98, .14, "Page"), (0, 0, .17, .7, .2, "Red"), (0, .3, .62, .15, .24, "Red"), (0, 0, .5, .15, .24, "Red"), (0, -.3, .7, .15, .24, "Red")): box("Torso", (0, 2.32 + y, -.04 + z), (5 * W + d, w, h), name)

# ---- fins: paper at the foot, orange at the tip. The big ones are cut in two along their crease
t = .5
def upright_fin(part, pivot, rows, y, z, g=.95, h=None): m.part(part, pivot); m.grid(part, drawn(rows, NAMES), (t, g, h or g), T((-t / 2, y, z)))
CREASE = Z(772)
upright_fin("DorsalFin", (0, Y(325), Z(822)), ["lll"], 2.4, CREASE, h=1.35); upright_fin("DorsalTip", (0, Y(345), CREASE), ["..o", ".oo", "llo"], 1.45, CREASE + 2.76, h=.92)
upright_fin("BackFin", (0, Y(432), .72), [".o", "lo"], -2.4, 1.6, .85); upright_fin("AnalFin", (0, Y(438), Z(898)), ["lo", ".o"], -2.4, -.75, .85); upright_fin("ChinFin", (0, Y(222), Z(954)), ["pp", ".o"], 3.0, -1.7, .75)
m.grid("Tail", drawn(["p"], NAMES), (t, 1, .9), T((-t / 2, -3.7, .75)))
upright_fin("TailUpper", (0, Y(500), Z(874)), ["...o", "..oo", ".llo", "ll.."], -4.1, 3.55, .85); upright_fin("TailLower", (0, Y(500), Z(876)), ["ll..", ".llo", "..oo"], -4.1, .15, .85)
q = .96; f = frame((1.72, Y(240), Z(906)), (.84, -.06, -.54), (0, 1, 0)); out = f.to_3x3() @ Vector((1, 0, 0)); HALF = 2 * q - .1
wing = drawn_flat(["l...", "llo.", "lloo"], NAMES)
both_sides(m, "Fin", f.translation, {b: v for b, v in wing.items() if b[0] < 2}, (q, q, .36), f @ T((-.1, -q / 2, -.18)))
both_sides(m, "FinTip", f.translation + out * HALF, {b: v for b, v in wing.items() if b[0] > 1}, (q, q, .36), f @ T((-.1, -q / 2, -.18)))
at = (1.1, Y(370), Z(890)); both_sides(m, "Pelvic", at, drawn_flat(["lo"], NAMES), (.9, .9, .36), frame(at, (.6, -.4, -.7), (0, 1, 0)) @ T((-.1, -.45, -.18)))
