"""Charybdis, a teal whirlpool beast with a round mouth full of curved fangs. Sheet 07-The-Void-3000m/61-63.png, row 1."""


def KIND(r):
    """A stiff shell. The flippers beat like wings, front pair first, the head nods, and the whirlpool in its throat never stops turning."""
    X, Y, Z = r["X"], r["Y"], r["Z"]; limb = r["limb"]
    spin = lambda x: x / math.tau / (1 + .08 * math.sin(x / 2))         # one even turn per loop: this cancels the uneven beat in sea_rig
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), head=[(X, 2.5, 1.2), (Z, 2, .4)], lobes=None, seconds=2.4, bob=.35, roll=2.5,
        fins=[*r["pair"](limb, "Flipper", "Body", X, [(Y, -15, -8, 0), (X, 9, 3, 1.4), (Z, 7, 3, .8)], lag=.7),
              *r["pair"](limb, "BackFlipper", "Body", X, [(Y, -11, -7, 0), (X, 7, 3, 1.4), (Z, 6, 4, .8)], lag=.7, delay=1.3),
              limb("Tail", "Body", -Y, [(Z, 9, 9, .5)], bones=2), r["hinge"]("Whirl", "Head", Y, [(Y, 180, 0, spin)])])


m = StudModel("Charybdis", [("Teal", "0B8286", True), ("TealDeep", "056A72", True), ("TealLight", "15A099", True), ("Mint", "4FCDB9", True), ("Cream", "FBE6C0", True), ("CreamDeep", "E3C797", True), ("Sun", "F8D283", True), ("Mark", "FBE6C0", False),
    ("Tooth", "FCEBCB", False), ("Navy", "1A2540", False), ("Ink", "0C1022", False), ("Gold", "FFCB1F", False), ("GoldDeep", "F29F05", False), ("Gum", "0A2430", False)], OUT)
c = .75; s = (c, c, c); R0, R1 = 5.1, 6.6        # the mouth's opening and the outside of its lip. Its middle is at x 0, z 0
lip = lambda x: 8.6 - 6.4 * min(1, abs(x) / R1) ** 2          # the lip curls back at the corners, so the mouth shows from the side too

# ---- shell and head
ROWS = [(8.6, -6.6, 6.4, 6.6), (5, -6.8, 7.5, 6.9), (1.5, -6.6, 8.8, 7.0), (-1.5, -6.6, 9.0, 7.0), (-4.5, -5.9, 8.0, 6.2), (-7, -4.3, 6.0, 4.5), (-9, -2.2, 3.6, 2.5), (-10.5, -.8, 2.0, 1.2)]
def swirl(u, v, start, turns, pitch, thin, thick, way=1):
    """A spiral that gets wider as it winds out. start: the angle where it begins, in degrees."""
    r = math.hypot(u, v); q = (way * math.atan2(v, u) - math.radians(start)) / math.tau % 1
    return any(abs(r - pitch * (n + q) - thin * .5) < (thin + (thick - thin) * (n + q) / turns) / 2 for n in range(4) if n + q < turns)
def skin(x, y, z):
    """The big swirl colors whole blocks, so it looks the same from every side."""
    if math.hypot(x, z) > R0 - .4 and y > lip(x) - 1.4: return "Mint"
    if math.hypot(x, z) < R0 + 1.2 and y > -1.6: return "Gum"           # the walls of the hole
    if y < 3 and z > 5.0 and swirl(x, y + 3.2, 200, 1.9, 3.0, 1.25, 1.7): return "Cream"
    if z < 3.6 and y < -3 and abs(y + 6.4 + .07 * (z + 1) ** 2) < 1.0 - .13 * abs(z + 1): return "Sun"
    if z < -2.6 - .25 * y * (y < 0): return "TealDeep"
    return "TealLight" if z > 6.6 - .5 * abs(x) and abs(x) < 3.4 else "Teal"
body = {b: v for b, v in hull(ROWS, c, skin, power=2.15).items() if (b[1] + .5) * c < lip((b[0] + .5) * c)}
body = {b: v for b, v in body.items() if not (math.hypot((b[0] + .5) * c, (b[2] + .5) * c) < R0 and (b[1] + .5) * c > -.7)}
for (i, j, k), v in list(body.items()):      # where the wall of the hole is also the outside, it stays teal
    if v == "Gum" and any(q not in body and math.hypot(q[0] + .5, q[2] + .5) > math.hypot(i + .5, k + .5) for q in ((i - 1, j, k), (i + 1, j, k), (i, j, k - 1), (i, j, k + 1))): body[i, j, k] = "TealDeep" if k < -3 else "Teal"
# the snout hangs over the mouth, and a hood of plates runs back from it to a point
SNOUT = [(13, 3.0, 4.5, .7), (11.6, 3.3, 5.8, 1.9), (9.6, 3.8, 7.3, 3.5), (7.6, 4.0, 8.4, 4.8), (5.2, 3.6, 9.0, 5.7), (2.6, 4.0, 9.9, 6.0), (.5, 4.0, 10.1, 5.6)]
def hood_skin(x, y, z): return "Mint" if abs(x) < c else "TealLight" if z > 6.8 - .45 * (y - 5) - .5 * abs(x) else "Teal" if z > 3.6 else "TealDeep"
snout = {b: v for b, v in hull(SNOUT, c, hood_skin, power=2.0).items() if (b[1] + .5) * c > 1.0 + .62 * abs(b[0] + .5) * c and ((b[1] + .5) * c > 6.8 or (b[2] + .5) * c > 4.6)}
snout = {b: v for b, v in snout.items() if not (math.hypot((b[0] + .5) * c, (b[2] + .5) * c) < R0 - .3)}
for b in snout: body.pop(b, None)
head = {**{b: v for b, v in body.items() if (b[1] + .5) * c > 1.4}, **snout}; torso = {b: v for b, v in body.items() if b not in head}
m.part("Head", (0, 1.5, 1)); m.part("Torso", (0, 0, 0))

EYEBALL = [". D D D . . . . . . .", "D G G G D D . . . . .", "D Y Y Y K Y D D D . .", "D Y Y Y K K Y Y Y D D", ". D Y Y K K Y Y Y D .", ". . D D Y Y Y D D . .", ". . . . D D D . . . ."]
eyes(m, "Head", head, c, at=(2.9, 9.4, 5.5), out=(.74, .66, .12), size=2.1, pattern=EYEBALL, colors={"D": "Ink", "K": "Ink", "Y": "Gold", "G": "GoldDeep"}, skin="Ink")
for q in (Matrix.Identity(4), MIRROR): m.grid("Head", {(i, j, k): "Mint" if j == 1 else "TealLight" for i in range(8) for j in (0, 1) for k in (0, 1)}, (.6, .4, .6), q @ frame((1.35, 11.2, 5.7), (.62, -.72, .42), (0, .1, 1)))
crest = {**upright([(7.6, 6.5), (4.2, 10.5), (3.4, 9), (3.4, 6.5)], c, "Mint", half=2), **upright([(4.6, 8), (.1, 11.6), (-.7, 8)], c, "Mint", half=2)}
head.update({b: v for b, v in crest.items() if b not in head and b not in torso})
m.grid("Head", head, s); m.grid("Torso", torso, s)


# ---- small swirls: flat drawings set into the body, like the eyes
def decal(part, at, out, test, half, both=True, q=.36, deep=1.1):
    n = Vector(out).normalized(); up = Z_UP - n * n.z; up.normalize(); side = up.cross(n); w = math.ceil(half / q)
    f = Matrix((side, up, n)).transposed().to_4x4(); f.translation = Vector(at)
    for j in range(-w, w):                                  # one long block per run, which saves a lot of triangles
        on = [i for i in range(-w, w) if test((i + .5) * q, (j + .5) * q)]
        for a in [i for i in on if i - 1 not in on]:
            b = a
            while b in on: b += 1
            for g in ((Matrix.Identity(4), MIRROR) if both else (Matrix.Identity(4),)): m.grid(part, {(0, 0, 0): "Mark"}, ((b - a) * q, q, deep), g @ f @ Matrix.Translation((a * q, j * q, -deep)))
decal("Torso", (7.3, -2.7, 2.0), (1, -.1, .22), lambda u, v: swirl(u, v, 200, 1.75, 1.55, .6, 1.0), 3.2)
decal("Head", (5.3, 3.4, 7.95), (.75, .1, .7), lambda u, v: swirl(u, v, 200, 1.35, 1.25, .5, .75), 2)
decal("Head", (0, 7.6, 8.6), (0, .5, .86), lambda u, v: swirl(u, v, 300, 1.35, 1.3, .5, .75), 2, False)

# ---- mouth: a deep black hole, with separate fangs all around the lip that reach inward and forward
def fang(turn, long, width=1.6, curl=16, steps=4):
    """turn: where on the ring, in degrees. The ones at the corners reach forward more, so they show from the side."""
    a = math.radians(turn); side = math.cos(a) ** 2; at = Vector((4.9 * math.cos(a), lip(4.9 * math.cos(a)) - .55, 4.9 * math.sin(a))); lean = .5 + .45 * side; h = long / steps
    for i in range(steps):
        go = a + math.pi + math.radians(curl) * i / steps; d = Vector((math.cos(go) * math.cos(lean), math.sin(lean), math.sin(go) * math.cos(lean))); w = width * (1, .8, .54, .27)[i]
        m.grid("Head", {(0, 0, 0): "Tooth"}, (h + .15, w, w), frame(at, d, Vector((-math.sin(go), 0, math.cos(go)))) @ Matrix.Translation((-.15, -w / 2, -w / 2))); at += d * h
for q in (48, 76, 104, 132): fang(q, 4.0, 1.7)
for n in range(8): fang(132 + 276 / 9 * (n + 1), 3.1)
m.part("Whirl", (0, -.4, 0))              # the dark swirl at the back of the hole, which turns
m.grid("Whirl", solid(lambda x, y, z: math.hypot(x, z) < 5.4, (-6, -.7, -6), (6, -.05, 6), c, lambda x, y, z: "Navy" if math.hypot(x, z) > 2 and (math.atan2(z, x) / math.tau * 5 + math.hypot(x, z) * .3) % 1 < .3 else "Ink"), s)

# ---- flippers: a teal arm along the front edge and a cream sail behind it
e = .65; WING = [(-1.2, -1.0), (-1.2, 1.2), (1.4, 2.2), (3.8, 2.4), (6.2, 1.7), (8.2, .2), (9.4, -1.8), (7.4, -1.8), (5, -2.6), (2.4, -2.6)]
edge = lambda a: 1.0 if a < 3.8 else 1.0 - (a - 3.8) * .38
def wing(a, b): return "TealDeep" if a < .8 else ("TealLight" if b > edge(a) + .5 else "Teal") if b > edge(a) - .5 else "CreamDeep" if abs((a + b * .5) % 2.4 - 1.2) < .25 else "Cream"
sail = flat(WING, e, wing, thick=1)
both_sides(m, "Flipper", (5.4, -.6, -4.0), sail, (e, e, .8), frame((5.4, -.6, -4.0), (.8, .16, -.52), (-.1, .75, .65)))
both_sides(m, "BackFlipper", (4.5, -5.6, 1.6), sail, (e, e, .8), frame((4.5, -5.6, 1.6), (.66, -.6, .45), (.3, .3, .9)))
m.part("Tail", (0, -9.4, .6)); m.grid("Tail", upright([(-9, -.6), (-9, 1.8), (-10.6, 1.5), (-11.6, 2.8), (-14.6, .6), (-11.6, -1.6), (-10.6, -.4)], c, lambda y, z: "TealLight" if z > .6 else "TealDeep", half=2), s)
