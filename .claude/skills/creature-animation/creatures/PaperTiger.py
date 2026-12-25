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
              hinge("Jaw", "Face", Y, [(X, -23, 0, bite), (X, 1.5, 1, sin)]), *fins])


m = StudModel("PaperTiger", [("PaperLight", "FFF4DE", True), ("Paper", "FBDFB2", True), ("PaperDeep", "DDB483", True), ("Black", "3A3038", True), ("Orange", "FF7F0A", True),
    ("Mouth", "8C1C20", False), ("Tooth", "FFFAEE", False), ("Ink", "2A222A", False), ("Yellow", "FFD60A", False), ("Red", "E2302B", False), ("Page", "FFF4DE", False)], OUT)
S = 41.4; T = Matrix.Translation; I = Matrix.Identity(4)
Y, Z = lambda px: (320 - px) / S, lambda py: (885 - py) / S            # sheet pixels to studs, side view
NAMES = {"l": "PaperLight", "p": "Paper", "d": "PaperDeep", "b": "Black", "o": "Orange"}
def box(part, at, size, name, f=I): m.grid(part, {(0, 0, 0): name}, size, f @ T([a - b / 2 for a, b in zip(at, size)]))
for part, at in (("Torso", (0, 0, 0)), ("Head", (0, Y(190), 0)), ("Jaw", (0, 3.4, -.7)), ("Tail", (0, Y(480), .3))): m.part(part, at)

# ---- body: folded to a sharp ridge on top, with its widest crease on the side
W, L, H = .74, .8, .72; NOSE, BOTTOM = 7.15, -2.1; LONG = 1.2
m.grid("Head", slices([("010", "l"), ("013", "llp"), ("013", "llp"), ("035", "llp"), ("135", "llp")], NAMES), (W, L, H), T((-W / 2, NOSE, BOTTOM + 2 * H)))
# tallest and widest behind the head, then the back and the belly step in to a thin tail stem
FOLD, SLICE = .62, .9
m.grid("Torso", slices([("035773", "llllpd"), ("135773", "llllpd"), ("135771", "llllpd"), ("135550", "llllpd"), ("135530", "llllpd"), ("013310", "llllpd"), ("003300", "llllpd"), ("001100", "llllpd")], NAMES), (FOLD, SLICE, H), T((-FOLD / 2, NOSE - 5 * L, BOTTOM)))
# the stripes: slanted slabs that lie on the folds. The two sides meet in a V on the ridge that points at the nose
def stripe(part, y, *slabs, thick=.75, back=.45):
    """y: its middle on the very top of the ridge. It leans toward the tail going out and down. slabs: (half width of the body there, bottom z, top z)."""
    slant = Matrix(((1, 0, 0, 0), (-back, 1, back, y - back * 2.22), (0, 0, 1, 0), (0, 0, 0, 1)))
    for g in (I, MIRROR):
        for half, low, top in slabs: m.grid(part, {(0, 0, 0): "Black"}, (half + .05, thick, top - low), g @ slant @ T((0, -thick / 2, low)))
stripe("Head", 5.0, (1.11, .02, .83), (1.85, -.4, .11), thick=.5)
stripe("Torso", 3.0, (.93, .74, 1.55), (1.55, .02, .83)); stripe("Torso", .8, (.31, 1.46, 2.27), (.93, .74, 1.55), (1.55, -.2, .83)); stripe("Torso", -1.15, (.31, .74, 1.55), (.93, -.25, .83))

# ---- the grin: a jaw that hangs open, a red mouth, and teeth that are paper corners
OPEN = T((0, 3.4, -.7)) @ Matrix.Rotation(math.radians(-17), 4, "X") @ T((0, -3.4, .7))
m.grid("Jaw", slices([("1", "l"), ("3", "p"), ("5", "p"), ("5", "p")], NAMES), (W, L, .72), OPEN @ T((-W / 2, 6.3, -2.07)))
box("Jaw", (0, 4.3, -1.33), (2.1, 2.5, .2), "Mouth", OPEN); box("Head", (0, 4.35, -.7), (2.1, 2.9, .24), "Mouth"); box("Head", (0, 3.3, -1.2), (3.6, .7, 1.2), "Mouth")
def tooth(part, at, wide, long, f=I):
    """One block that stands on its corner, half sunk in, so it ends in a sharp point. On both sides."""
    spin = T(at) @ Matrix.Diagonal((1, 1, long / wide, 1)) @ Vector((1, 1, 1)).rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4()
    for g in (I, MIRROR): box(part, (0, 0, 0), (wide,) * 3, "Tooth", g @ f @ spin)
for x, y, l in ((.42, 5.85, .92), (1.4, 4.45, .92)): tooth("Head", (x, y, -.76), .46, l)
for x, y, l in ((.92, 4.75, .85), (1.5, 3.7, .8)): tooth("Jaw", (x, y, -1.45), .42, l, OPEN)

# ---- fierce yellow eyes around the corners of the head, under heavy black brows
for g in (I, MIRROR):
    box("Head", (.76, 4.36, .44), (.82, .92, .74), "Yellow", g); box("Head", (.96, 4.56, .38), (.46, .58, .46), "Ink", g)
    box("Head", (0, 0, 0), (1.5, .5, .3), "Ink", g @ frame((.84, 4.5, .88), (.62, -.85, .24), (.3, .3, 1)))
# the red stamp goes right through, so each block shows on both sides. It is the mark of the king that tigers wear
for y, z, w, h, d, name in ((0, 0, 1.4, 1.36, .08, "Red"), (0, 0, 1.06, 1.02, .14, "Page"), (0, 0, .18, .74, .2, "Red"), (0, .31, .66, .16, .24, "Red"), (0, 0, .54, .16, .24, "Red"), (0, -.31, .74, .16, .24, "Red")): box("Torso", (0, 1.6 + y, -.66 + z), (7 * FOLD + d, w, h), name)

# ---- fins: paper at the foot, orange at the tip. The big ones are cut in two along their crease
t = .46
def upright_fin(part, pivot, rows, y, z, g=.7, h=None): m.part(part, pivot); m.grid(part, drawn(rows, NAMES), (t, g, h or g), T((-t / 2, y, z)))
CREASE = 3.38
upright_fin("DorsalFin", (0, .3, 2.1), [".llll", "lllll"], 2.1, CREASE); upright_fin("DorsalTip", (0, -.1, CREASE), ["....o", "...oo", "..ooo"], 2.1, CREASE + 2.1)
upright_fin("BackFin", (0, -2.6, .72), [".o", "oo"], -2.4, 2.1, .75); upright_fin("AnalFin", (0, -2.6, -.5), ["lo", ".o"], -2.35, -.5, .75); upright_fin("ChinFin", (0, 2.4, -1.9), ["loo", "..o"], 3.0, -1.95, .75)
m.grid("Tail", drawn(["l"], NAMES), (.74, 1.1, .8), T((-.37, -3.7, -.1)))
upright_fin("TailUpper", (0, -4.35, .27), ["....o", "...oo", "..ooo", ".lll.", "lll.."], -4.1, 4.1, .75, .77); upright_fin("TailLower", (0, -4.35, .27), ["lll..", ".llo.", "..ooo", "....o"], -4.1, .25, .75, .77)
q = .88; f = frame((1.7, 1.6, -1.15), (.84, -.3, -.5), (0, 1, 0)); out = f.to_3x3() @ Vector((1, 0, 0)); HALF = 2 * q - .1
wing = drawn_flat(["ll...", "lll..", "lllo.", "llloo"], NAMES)
both_sides(m, "Fin", f.translation, {b: v for b, v in wing.items() if b[0] < 2}, (q, q, .36), f @ T((-.1, -q / 2, -.18)))
both_sides(m, "FinTip", f.translation + out * HALF, {b: v for b, v in wing.items() if b[0] > 1}, (q, q, .36), f @ T((-.1, -q / 2, -.18)))
at = (.8, -1.0, -1.0); both_sides(m, "Pelvic", at, drawn_flat(["l.", "lo", ".o"], NAMES), (.75, .75, .34), frame(at, (.6, -.3, -.7), (0, 1, 0)) @ T((-.1, -.4, -.17)))
