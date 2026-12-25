"""Ribbon, a yellow seahorse with a mane of kelp leaves. Sheet 02-Kelp-Forest-50m/10-12.png, row 2."""
flutter = lambda x: math.sin(5 * x)       # the leaf fins beat 5 times while the body sways once


def KIND(r):
    """An upright seahorse. The face stays still and the body hangs from it: a slow sway travels down to the curled tail."""
    X, Y, Z = r["X"], r["Y"], r["Z"]; limb = r["limb"]; fins = []
    for side, k, late in (("Right", 1, 0), ("Left", -1, .1)):            # like paddles, but a fast ripple from the top edge to the bottom edge
        n = side + "Fin"; fins.append(dict(part=n, shape="paddle", facing=X * k, wave=flutter, bones=[dict(name=n + "1", parent="Torso1", moves=[(Z, 13 * k, late)]),
            dict(name=n + "Top", parent=n + "1", moves=[(Z, 10 * k, late + .16)]), dict(name=n + "Bottom", parent=n + "1", moves=[(Z, 12 * k, late + .32)])]))
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=2, bob=.16, roll=2, fins=[
        limb("Torso", "Body", -Z, [(Y, 3, 2, .5), (X, 2, 1, 0)], bones=2),
        limb("TailBase", "Torso2", -Z, [(Y, 4, 0, 1.9), (X, 3, 0, 1.0)], bones=1), limb("TailCurl", "TailBase1", Y, [(X, 8, 0, 1.6)], bones=1), limb("TailTip", "TailCurl1", Z, [(X, 12, 0, 2.2)], bones=1),
        limb("TopLeaf", "Head", Z, [(X, 6, 0, .8), (Y, 5, 0, 1.4)], bones=1),
        *r["pair"](limb, "Mane", "Head", -Y, [(X, 5, 5, .8), (Z, 5, 5, .4)], bones=2, lag=.8), *fins])


m = StudModel("Ribbon", [("Yellow", "FFCF0C", True), ("YellowDeep", "F0B400", True), ("Cream", "FEECC3", True), ("Lime", "B2DE1C", True), ("LimeDeep", "8CC21A", True),
    ("Teal", "3FBE88", True), ("TealDeep", "269B68", True), ("Cheek", "FF7F78", True), ("Throat", "713801", False), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
S = 35; Y = lambda px: (360 - px) / S; Z = lambda py: (560 - py) / S      # sheet pixels to studs, side view
c = .66; s = (c, c, c); NAMES = {"y": "Yellow", "d": "YellowDeep", "c": "Cream", "l": "Lime", "m": "LimeDeep", "t": "Teal", "k": "TealDeep"}

# head: eyes on the front corners, pink cheeks behind them, and a long snout with a wide end
NOSE, LOW = 1.85, 1.62
m.part("Head", (0, Y(385), Z(505)))
head = slices([("0330", "y"), ("3553", "y"), ("3553", "y"), ("3553", "y"), ("0330", "y")], NAMES)
for i in (-2, 2): head.update({(i, j, k): "Ink" for j in (-2, -3) for k in (1, 2)}); head[i, -4, 1] = "Cheek"
for i in (-1, 1): head[i, -5, 2] = "Teal"
m.grid("Head", head, s, at_middle(c, NOSE, LOW))
e = .32; f = Matrix.Translation((2.5 * c + .05 - e, NOSE - c + .05 - e, LOW + 3 * c - .06 - e))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (e, e, e), g)
n = .56; z = LOW + 1.1 * c; m.grid("Head", {(0, j, 0): "Yellow" for j in range(2)}, (n, n, n), Matrix.Translation((-n / 2, NOSE - .02, z - n / 2)))
m.grid("Head", {(0, 0, 0): "YellowDeep"}, (.92, .42, .92), Matrix.Translation((-.46, NOSE + 2 * n - .06, z - .46)))
m.grid("Head", {(0, 0, 0): "Throat"}, (.44, .1, .44), Matrix.Translation((-.22, NOSE + 2 * n + .32, z - .22)))

# trunk with a cream belly. Rows from the neck down, front block first
BACK = Y(402) - c / 2
def drawing(rows, top): return {(i, -j, -r): NAMES[ch] for r, row in enumerate(rows) for j, ch in enumerate(row) if ch != "." for i in (-1, 0, 1)}, Matrix.Translation((-c / 2, BACK + (len(rows[0]) - 1) * c, top - c))
m.part("Torso", (0, Y(385), Z(515))); trunk, f = drawing(["..cyt", ".cyyy", ".cyyt", "...yy"], LOW + .02); m.grid("Torso", trunk, s, f)

# the curled tail, in three pieces that each turn at their own joint. Blocks are (columns in front of the back, rows down)
low = LOW + .02 - 4 * c; w = .8; mid = lambda a, b: (0, BACK + (a + .5) * c, low - (b + .5) * c)
def tail(name, joint, cells):
    m.part(name, joint); m.grid(name, {(0, a, -1 - b): "YellowDeep" if (a + b) % 2 else "Yellow" for a, b in cells}, (w, c, c), Matrix.Translation((-w / 2, BACK, low)))
tail("TailBase", (0, BACK + c / 2, low + .1), [(0, 0), (0, 1), (0, 2), (0, 3)])
tail("TailCurl", (0, BACK + c, mid(0, 3)[2]), [(1, 3), (2, 3), (3, 3), (4, 3), (4, 2)])
tail("TailTip", (0, mid(4, 1)[1], low - 2 * c), [(4, 1), (3, 1), (2, 1), (2, 2)])

# kelp leaves: one on top and three on each side, then the leaf fins
def leaf(rows): return drawn_flat(rows, NAMES)
t = (.62, .62, .3); lay = Matrix.Translation((-.1, -.31, -.15))
m.part("TopLeaf", (0, .5, LOW + 4 * c)); m.grid("TopLeaf", {(0, 0, 0): "LimeDeep", (0, 0, 1): "Lime"}, (.4, .55, .7), Matrix.Translation((-.2, -.25, LOW + 4 * c - .1)) @ Matrix.Rotation(math.radians(-8), 4, "X"))
for q, k in (("Right", 1), ("Left", -1)): m.part(q + "Mane", (.35 * k, Y(372), Z(466)))
for rows, at, along, up in ((["ll..", "lmmm"], (.35, -.3, LOW + 4 * c - .1), (.45, -1, .32), (-1, 0, .8)), (["tt..", "tkkk"], (.75, -.9, LOW + 3 * c), (.6, -1, -.05), (-.8, 0, 1)), (["l.", "lmm"], (.75, -1.0, LOW + 1.7 * c), (.65, -.9, -.45), (-.3, 0, 1))):
    f = frame(at, along, up) @ lay; m.grid("RightMane", leaf(rows), t, f); m.grid("LeftMane", leaf(rows), t, MIRROR @ f)
both_sides(m, "Fin", (.95, Y(378), Z(576)), leaf(["ll.", "llk", "kk."]), t, frame((.9, Y(374), Z(576)), (.8, -.62, .04), (-.15, 0, 1)) @ lay)
