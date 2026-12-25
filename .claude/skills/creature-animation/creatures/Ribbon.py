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


m = StudModel("Ribbon", [("Yellow", "FFCF0C", True), ("YellowDeep", "F0B400", True), ("Cream", "FEECC3", True), ("CreamDeep", "EFCF94", True), ("Lime", "B2DE1C", True), ("LimeDeep", "8CC21A", True),
    ("Teal", "3FBE88", True), ("TealDeep", "269B68", True), ("Cheek", "FF7F78", True), ("Throat", "713801", False), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .22; s = (c, c, c); S = 35
Y = lambda px: (360 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (560 - py) / S
PX = lambda y: 360 - y * S
PY = lambda z: 560 - z * S
def lerp(rows, q, n):
    for a, b in zip(rows, rows[1:]):
        if a[0] <= q <= b[0]: t = (q - a[0]) / (b[0] - a[0]); return a[n] + (b[n] - a[n]) * t

SPOTS = [(394, 490, 11, 15), (404, 534, 13, 11), (382, 560, 9, 9), (414, 628, 11, 11), (412, 664, 9, 11), (396, 694, 10, 7)]
def skin(x, y, z):
    px, py = PX(y), PY(z)
    if any(((px - a) / u) ** 2 + ((py - b) / v) ** 2 < 1 for a, b, u, v in SPOTS) and abs(x) > .2: return "Teal" if py < 600 else "LimeDeep"
    return "Yellow"

# head: a round ball and a long snout with a flared end
def head_in(x, y, z):
    px, py = PX(y), PY(z); X = abs(x) * S
    return (X / 49) ** 2.1 + (abs(px - 352) / 57) ** 2.2 + (abs(py - 499) / 49) ** 2.1 <= 1
head = solid(head_in, (-1.5, Y(410), Z(550)), (1.5, Y(290), Z(445)), c, lambda x, y, z: "Cheek" if (PX(y) - 350) ** 2 + (PY(z) - 519) ** 2 < 14 ** 2 and abs(x) > .7 else skin(x, y, z))
m.part("Head", (0, Y(385), Z(505)))
eyes(m, "Head", head, c, at=(1.1, Y(322), Z(492)), out=(.82, .56, .06), size=1.35)
m.grid("Head", head, s)
def snout(x, y, z):
    px, py = PX(y), PY(z); q = max(abs(x) * S, abs(py - 521)); r = math.hypot(x * S, py - 521)
    return 239 < px < 312 and r < (20 if px < 254 else 14.5 + max(0, px - 285) * .3) and not (px < 247 and r < 9)
m.grid("Head", solid(snout, (-.7, Y(312), Z(545)), (.7, Y(238), Z(498)), .15, lambda x, y, z: "Throat" if PX(y) < 253 and math.hypot(x * S, PY(z) - 521) < 9 else "YellowDeep" if PX(y) < 247 or 254 < PX(y) < 260 else "Yellow"), (.15,) * 3)

# trunk: rows of (height on the sheet, front, back, half width)
TRUNK = [(498, 350, 408, 27), (530, 332, 420, 32), (552, 313, 421, 35), (580, 306, 418, 36), (606, 311, 416, 34), (626, 332, 421, 30), (646, 374, 424, 25), (668, 377, 424, 23)]
def trunk(x, y, z):
    py = PY(z); f = lerp(TRUNK, py, 1)
    if f is None: return False
    b, w = lerp(TRUNK, py, 2), lerp(TRUNK, py, 3); return (abs(x) * S / w) ** 2.6 + (abs(PX(y) - (f + b) / 2) / ((b - f) / 2)) ** 2.6 <= 1
def belly(x, y, z):
    px, py = PX(y), PY(z)
    if 540 < py < 634 and px < 349 - (abs(py - 586) / 48) ** 2 * 10 and abs(x) * S < 30: return "CreamDeep" if math.floor(z / c) % 3 == 0 else "Cream"
    return skin(x, y, z)
m.part("Torso", (0, Y(385), Z(515))); m.grid("Torso", solid(trunk, (-1.3, Y(430), Z(668)), (1.3, Y(300), Z(498)), c, belly), s)

# the curled tail, in three pieces that each turn at their own joint
def tail(name, points, stop=None):
    m.part(name, (0, Y(points[0][0]), Z(points[0][1])))
    m.grid(name, tube([(0, Y(a), Z(b), q / S) for a, b, q in points], c, lambda x, y, z: "YellowDeep" if int(math.degrees(math.atan2(PY(z) - 672, PX(y) - 342)) // 24) % 2 and PX(y) < 385 else skin(x, y, z)), s)
tail("TailBase", [(400, 650, 21), (400, 674, 22), (382, 700, 20)])
tail("TailCurl", [(382, 700, 20), (350, 710, 17), (318, 694, 15), (307, 664, 13)])
tail("TailTip", [(307, 664, 13), (320, 641, 12), (343, 640, 11), (356, 657, 9.5), (347, 674, 9.5)])

# kelp leaves: one pointed leaf on top and three on each side, then the leaf fins
def leaf(length, wide, a, b, bend=0.):
    """A pointed leaf in (along, up), with a darker lower half and a tip that droops by bend."""
    top = [(0, .12), (.18, .62), (.42, 1), (.66, .82), (.86, .4), (1, 0)]; q = lambda t, k: (length * t, wide * k - bend * t * t)
    return flat([q(t, k) for t, k in top] + [q(t, -k) for t, k in top[-2::-1]], c * .86, lambda u, v: a if v > -bend * (u / length) ** 2 else b)
flatc = (c * .86, c * .86, .15)
m.part("TopLeaf", (0, Y(338), Z(462)))
def bud(x, y, z):
    t = (470 - PY(z)) / 62; lean = PX(y) - 330 - (t - .2) * 24
    return 0 <= t <= 1 and ((abs(x) * S / 18) ** 1.4 + (abs(lean) / 17) ** 1.4) ** .7 <= math.sin(math.pi * (.2 + .8 * t)) ** .9
m.grid("TopLeaf", solid(bud, (-.6, Y(380), Z(470)), (.6, Y(300), Z(408)), .16, lambda x, y, z: "Lime" if abs(x) > .16 else "LimeDeep"), (.16,) * 3)
def mane(cells, at, along, up):
    f = frame(at, along, up); m.grid("RightMane", cells, flatc, f); m.grid("LeftMane", cells, flatc, MIRROR @ f)
for q, k in (("Right", 1), ("Left", -1)): m.part(q + "Mane", (.35 * k, Y(372), Z(466)))
m.grid("Head", leaf(2.7, .75, "Teal", "TealDeep"), flatc, frame((0, Y(352), Z(452)), (0, -1, .1), (1, 0, 0)))
mane(leaf(3.5, .72, "Lime", "LimeDeep", .5), (.2, Y(350), Z(456)), (.45, -1, .36), (-1, 0, .8))
mane(leaf(3.1, .68, "Teal", "TealDeep", .4), (.45, Y(376), Z(470)), (.7, -1, -.02), (-.8, 0, 1))
mane(leaf(2.7, .66, "Lime", "LimeDeep", .3), (.5, Y(392), Z(492)), (.72, -.85, -.55), (-.3, 0, 1))
both_sides(m, "Fin", (.95, Y(378), Z(582)), leaf(2.5, .85, "Lime", "TealDeep"), flatc, frame((.8, Y(374), Z(582)), (.8, -.62, .04), (-.15, 0, 1)))
