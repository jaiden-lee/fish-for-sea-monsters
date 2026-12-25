"""Last Cast, the rarest catch of all: a black dragon with a skull mask, an eclipse behind its horns and a fish hook on its chain tail.
Sheet 09-Secret-and-Forgotten/85-87-Forgotten.png, row 3."""
# ---- the cast: plain numbers, so its shape can be tried without Blender
BEATS = 4
# which way each piece points, from the shoulders to the hook, in degrees: 0 is straight back, 90 is up, 180 is forward over the back, 270 hangs down again
SPINE = 7
RESTING = [0] * SPINE + [50, 67, 78, 68, 44, 7, -30, -57, -75, -86, -90]
WOUND = [2, 4, 9, 20, 40, 62, 82, 86, 78, 62, 37, 10, -17, -42, -62, -76, -84, -88]
THROWN = [6, 17, 32, 56, 88, 112, 130, 138, 146, 152, 160, 167, 174, 183, 193, 211, 246, 270]
N = len(RESTING)
def even(k): return k if k < SPINE else SPINE + (k - SPINE) * 1.5         # the chain has fewer, longer pieces than the wave was made for
def ease(t): t = min(1, max(0, t)); return t * t * t * (t * (6 * t - 15) + 10)
def stops(t, *s):
    """Eases from stop to stop: (beat, value). Before the first and after the last it holds still."""
    if t <= s[0][0]: return s[0][1]
    for (a, v), (b, w) in zip(s, s[1:]):
        if t <= b: return v + (w - v) * ease((t - a) / (b - a))
    return s[-1][1]
def lift(k, t):
    """How far piece k has turned up from its rest, in degrees. Every piece starts a little later than the one before it."""
    if k < 0: return 0
    f = k / (N - 1); w, c = WOUND[k] - RESTING[k], THROWN[k] - RESTING[k]; t = t % BEATS
    if t < .4: t += BEATS
    out = stops(t, (.95 + .15 * f, 0), (1.8 + .15 * f, w), (1.88 + .2 * f, w), (2.36 + .36 * f, c), (3.2 + .1 * f, c), (4.1 + .28 * f, 0))
    since = t - (2.36 + .36 * f)                                       # after the throw the chain swings on, less and less
    if since > 0: out += 8 * f * math.sin(since * 9) * math.exp(-since * 3.2) * ease(since * 5) * (1 - ease((t - 3.6) / .6))
    return out + (1 + 3 * f) * math.sin(math.tau * t - 1.2 - .42 * even(k))
def sway(k, t):
    """The slow serpent wave from side to side. It calms down during the throw."""
    if k < 0: return 0
    return (2.5 + 15 * (k / (N - 1)) ** .8) * math.sin(math.tau * t - .52 * min(k, SPINE) - .3 * max(0, even(k) - SPINE)) * (1 - .8 * stops(t % BEATS, (.9, 0), (1.7, 1), (3.0, 1), (3.9, 0)))
def pay(k, t):
    """The line pays out during the throw: how far piece k slides away from the one before it, 0 to 1. The reel pulls it back in."""
    f = k / (N - 1); return stops(t % BEATS, (2.1 + .1 * f, 0), (2.5 + .25 * f, 1), (3.2, 1), (3.8, 0))
# ---- end of the cast


def KIND(r):
    """A slow serpent whose tail is a fishing rod. Once per loop it winds its tail up over its back and throws the hook over its own head, roars with
    its wings wide open while the hook dangles, and reels it back in. The corona never stops turning."""
    X, Y, Z, hinge, limb = r["X"], r["Y"], r["Z"], r["hinge"], r["limb"]
    def when(f): g = lambda x: f(x / math.tau % BEATS); g.steady = True; return g
    def follow(k): return [(X, 1, 0, when(lambda t: lift(k - 1, t))), (Z, 1, 0, when(lambda t: sway(k, t) - sway(k - 1, t))), (X, -1, 0, when(lambda t: lift(k, t)))]
    def chain(part, parent, facing, names, moves): return dict(part=part, shape="limb", facing=facing, wave=math.sin, bones=[dict(name=n, parent=names[j - 1] if j else parent, moves=moves(j)) for j, n in enumerate(names)])
    act = lambda late, *s: when(lambda t: stops((t - late) % BEATS, *s))
    lunge = act(0, (.95, 0), (1.85, -1), (1.95, -1), (2.45, 1), (3.2, .85), (3.95, 0))
    fins = [hinge("Heart", "Body", Y, [(X, 5, 0, lunge)], [(Y, 2.2, 0, lunge), (Z, .8, 0, lunge)]),
            chain("Torso", "Heart", -Y, [f"Spine{i + 1}" for i in range(SPINE)], follow),
            chain("Neck", "Heart", Y, ["Neck1", "Neck2"], lambda j: [(Z, 3, .5 - .4 * j), (X, 2, .9 - .3 * j), (X, 1, 0, act(.05, (.9, 0), (1.8, 8 - 3 * j), (1.95, 8 - 3 * j), (2.4, 7), (3.2, 6), (3.9, 0)))]),
            dict(part="Head", shape="hinge", facing=Y, wave=math.sin, bones=[dict(name="Face", parent="Neck2", moves=[(Z, -4, .1), (X, 2.5, 0), (Y, 2, 1.3), (X, 1, 0, act(.05, (.9, 0), (1.8, -20), (1.95, -20), (2.45, 3), (3.2, 2), (3.9, 0)))])]),
            hinge("Jaw", "Face", Y, [(X, 3, 1), (X, 1, 0, act(.05, (.9, 0), (1.7, 17), (1.95, 17), (2.4, -20), (3.2, -18), (3.7, 0))), (X, 1, 0, when(lambda t: 1.6 * math.sin(math.tau * 5 * t) * stops(t, (2.4, 0), (2.6, 1), (3.1, 1), (3.4, 0))))]),
            hinge("Halo", "Neck1", Z, [(X, 2, 1.4), (Y, 2.5, .6), (X, 1, 0, act(.1, (1, 0), (1.85, -4), (2.0, -4), (2.5, 5), (3.2, 4), (3.95, 0)))]),
            hinge("Corona", "Halo", Y, [(HALO_N, 360, 0, r["spin"](BEATS, 1))])]
    beat = lambda t: math.sin(t + .35 * math.sin(t))
    for name, parent, size, late in (("Wing1", "Heart", 1, 0), ("Wing2", "Spine4", .9, .7), ("Low1", "Heart", .7, 1.7), ("Low2", "Spine4", .7, 2.5)):
        for side, m in (("Right", 1), ("Left", -1)):
            q = lambda v: Vector((v[0], v[1] * m, v[2] * m)); n = WINGS[name][3]; up = -1 if name[0] == "W" else 1; bones = 3 if name[0] == "W" else 2
            def moves(j, name=name, size=size, late=late, q=q, n=n, up=up, parent=parent):
                lag = late + .7 * j; hold = late * .05 + .09 * j
                flap = when(lambda t: (11 - 2 * j if name[0] == "W" else 13 + 6 * j) * size * beat(math.tau * t - lag) * (1 - .8 * stops(t, (1.1, 0), (1.8, 1), (3.0, 1), (3.9, 0))))
                fold = act(hold, (1.0, 0), (1.8, 1), (1.95, 1), (2.4, -.3), (2.65, -.1), (3.2, -.16), (3.95, 0)); hoist = act(hold, (1.0, 0), (1.8, 1), (1.95, 1), (2.4, .3), (2.62, .8), (3.2, .7), (3.95, 0))
                level = [(X, 1, 0, when(lambda t: (1 if name == "Wing2" else .45) * lift(3, t)))] if parent != "Heart" and j == 0 else []      # the rear wings stay level while the tail rises
                return level + [(q((0, up, 0)), 1, 0, flap), (q(n), 3, lag + 1.3), (q(n), -((11, 10, 9) if name == "Wing2" else (15, 12, 10))[j] * size, 0, fold), (q((0, up, 0)), ((3, 4, 4) if name == "Wing2" else (7, 7, 7))[j] * size, 0, hoist)]
            fins.append(chain(side + name, parent, Vector((m, 0, 0)), [f"{side}{name}{'ABC'[j]}" for j in range(bones)], moves))
    for i, (part, parent) in enumerate(LOOPS):
        late = 1.6 + .3 * i; fins.append(hinge(part, parent, -Z, [(Y, 11, late), (Y, 3, 2 * late, lambda x: math.sin(2 * x)), (X, 1, 0, act(.12 + .02 * i, (1, 0), (1.9, -6), (2.0, -6), (2.5, 8), (2.8, -4), (3.1, 2), (3.6, 0)))]))
    for k in range(SPINE, N):
        a = math.radians(RESTING[k - 1]); out = [(Vector((0, -math.cos(a), math.sin(a))), .85 * G, 0, when(lambda t, k=k: pay(k, t)))] if k > SPINE else []
        fins.append(hinge(LINKS[k - SPINE], LINKS[k - SPINE - 1] if k > SPINE else f"Spine{SPINE}", -Y, follow(k), out))
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=2.1, beats=BEATS, bob=.5, roll=3, fins=fins)


m = StudModel("LastCast", [("Black", "262230", True), ("BlackLight", "3F384C", True), ("Plum", "5E3D5A", True), ("Red", "F2222F", True), ("RedDeep", "B9142A", True), ("RedLight", "FF6A5E", True), ("Bone", "FBF1E3", True),
    ("BoneDeep", "CDB29C", True), ("Gold", "FFC234", True), ("GoldDeep", "C98412", True), ("Ink", "0B0810", False), ("Eye", "FF2B2B", False), ("Sun", "FFE788", False), ("Flame", "FF9A1C", True), ("Mouth", "6B0F20", False)], OUT)
T = Matrix.Translation; I = Matrix.Identity(4); BOTH = (I, MIRROR)
def box(part, at, size, name, f=I): m.grid(part, {(0, 0, 0): name}, size, f @ T([a - b / 2 for a, b in zip(at, size)]))
def bar(part, a, b, up, wide, thick, name, more=.6, sides=(I,)):
    """A long block from a to b, and a little further at both ends."""
    a, b = Vector(a), Vector(b); d = b - a
    for g in sides: box(part, (d.length / 2, 0, 0), (d.length + more, wide, thick), name, g @ frame(a, d, up))
def turned(f, degrees): return f @ Matrix.Rotation(math.radians(degrees), 4, "Z")

# ---- body: black plates that get smaller toward the tail, with a gold rim behind each one
SHOULDER = 5.0; MID = -.4
for part, y in (("Torso", SHOULDER), ("Neck", SHOULDER), ("Heart", SHOULDER)): m.part(part, (0, y, -.3))
STEP = 23 / 6
for i in range(6):
    w = 5.9 - .62 * i; y = SHOULDER - STEP * i; box("Torso", (0, y - STEP / 2, MID), (w, STEP + .3, w), "BlackLight" if i % 2 else "Black"); box("Torso", (0, y - STEP + .2, MID), (w + .75, .7, w + .75), "Gold")
box("Neck", (0, 7.4, MID), (5.4, 5, 5.4), "BlackLight"); box("Neck", (0, 12, MID), (4.6, 5, 4.6), "Black")

box("Heart", (0, 3.6, -3.4), (2.4, 2.4, 1.4), "Gold")                                # the clasp where the big chain hangs

# ---- skull mask, with a beak that hooks down
q = (2.25, 3, 2.4); m.part("Head", (0, 13.7, .8)); m.part("Jaw", (0, 17.4, -1.3)); NAMES = {"b": "Bone", "d": "BoneDeep"}
m.grid("Head", slices([("011", "b"), ("110", "b"), ("330", "bbd"), ("300", "d")], NAMES), q, at_middle(q[0], 26.2, -3.4))
for g in BOTH:
    box("Head", (2.55, 19.4, 0), (2, 2.2, 2.1), "Ink", g); box("Head", (2.6, 19.5, -.1), (2.16, 2.3, 1.15), "Eye", g)
    bar("Head", (.9, 21.6, 1.0), (4.2, 17.4, 2.7), (0, 0, 1), 1.5, 1.1, "Bone", .4, (g,))
    bar("Head", (2.4, 17, 2.8), (5.0, 12.2, 6.6), (0, 0, 1), 1.7, 1.3, "Bone", .4, (g,)); box("Head", (.9, 22, -1.7), (.8, .9, 2.2), "Bone", g)

bar("Head", (0, 17.6, 3.4), (0, 13.6, 8.8), (0, 1, 1), 2, 1.6, "Bone", .4)
box("Head", (0, 0, 0), (1.5, 1.5, .4), "Gold", turned(T((0, 18.7, 3.85)), 45))
bar("Jaw", (0, 16.4, -1.8), (0, 24.2, -4), (0, 0, 1), 3.4, 1.5, "Black", 0); bar("Jaw", (0, 16.4, -1.3), (0, 23.6, -3.3), (0, 0, 1), 2.4, 1.2, "Mouth", 0); bar("Jaw", (0, 23.6, -3.6), (0, 24.6, -7), (0, 1, 0), 1.7, 1.6, "Plum")

# ---- horns: out, back, then curling up and forward
HORN = [(2.2, 13.8, 2.6), (7.8, 11.8, 4.6), (11.1, 11.2, 9.0), (9.4, 13.4, 13.0), (5.8, 17.0, 13)]
for i, (a, b) in enumerate(zip(HORN, HORN[1:])): w = (2.5, 2.7, 2.2, 1.5)[i]; bar("Head", a, b, (0, 1, 0), w, w, ("RedDeep", "Red", "Red", "RedLight")[i], w * .6, BOTH)

# ---- eclipse: a black moon in a turning corona, on a gold mount that stands on the neck
LEAN = math.radians(20); HALO = Vector((0, 6.4, 9.8)); HALO_N = Vector((0, math.cos(LEAN), math.sin(LEAN)))
f = frame(HALO, (-1, 0, 0), (0, -math.sin(LEAN), math.cos(LEAN))); m.part("Halo", (0, 6.2, 2.4)); m.part("Corona", HALO)
for turn in (0, 45): box("Halo", (0, 0, 0), (6, 6, 2 + turn / 200), "Ink", turned(f, turn))
for turn, name, thick in ((0, "Flame", .8), (30, "Gold", 1.0), (60, "Sun", 1.2)): box("Corona", (0, 0, 0), (9.2, 9.2, thick), name, turned(f, turn))
bar("Halo", (0, 5.6, 1.6), (0, 5.2, 7), (0, 1, 0), 1.6, 1.4, "GoldDeep")

# ---- wings: a black arm in front, and red skin behind it that ends in ragged points
WINGS = {"Wing1": ((2.2, .8, 1.4), 29, 33, 1.15), "Wing2": ((1.8, -8.0, .2), -9, 22, 1.06), "Low1": ((2.0, -1.0, -2.0), -52, -20, .56), "Low2": ((1.7, -10.4, -1.6), -50, -16, .48)}
SKIN = {"k": "Black", "p": "Plum", "r": "Red", "R": "RedDeep"}
for name, (at, tilt, rise, k) in list(WINGS.items()):                               # degrees up toward the tip, degrees up toward the back, size
    a = math.radians(tilt); out = Vector((math.cos(a), 0, math.sin(a))); a = math.radians(rise); rear = Vector((0, -math.cos(a), math.sin(a))); WINGS[name] = (at, tilt, k, rear.cross(out).normalized())
    big = name[0] == "W"; w = (4.7 if big else 5.4) * k; both_sides(m, name, at, drawn_flat([".R.R", ".rRr", "kkp."] if big else ["r", "k"], SKIN), (w, w * .92, 1.1), frame(at, out, rear) @ T((-1.2, -w * (1.3 if big else .5), -.55)))

# ---- the big chain that hangs below the neck
LOOPS = []; line = [Vector((0, 11.4 - 8.2 * t, -2.6 - 5.6 * (1 - (2 * t - 1) ** 2) ** .8)) for t in (0, .2, .5, .8, 1)]
for i, (a, b) in enumerate(zip(line, line[1:])):
    part = f"Loop{i + 1}"; m.part(part, (0, a.y, -2.6)); LOOPS.append((part, ("Neck1", "Heart", "Heart", "Heart")[i])); w, h = (1.5, .6) if i % 2 else (.6, 1.5); bar(part, a, b, (1, 0, 0), w, h, "Gold" if i % 2 else "GoldDeep", .7)

# ---- tail: links that lie flat and stand up in turn, a gold lantern, and the hook
LINKS = [f"Link{i + 1}" for i in range(N - SPINE - 1)] + ["Hook"]; P = 1.5 * 15 / (N - SPINE - 1)
p = Vector((0, -17.6, MID))
for i, name in enumerate(LINKS[:-1]):
    a = math.radians(RESTING[SPINE + i]); d = Vector((0, -math.cos(a), math.sin(a))); m.part(name, p); w, h = (1.9, .8) if i % 2 else (.8, 1.9); bar(name, p, p + d * P, (1, 0, 0), w, h, "Gold" if i % 2 else "GoldDeep", 1); p = p + d * P
m.part("Hook", p); TURN = T(p) @ Matrix.Rotation(math.radians(28), 4, "Z")
box("Hook", (0, 0, -1.8), (2.2, 2.2, 3.4), "Gold", TURN); box("Hook", (0, 0, -1.8), (1.2, 2.5, 1.8), "Eye", TURN)
e = 2.2; m.grid("Hook", drawn(["..r", "l.r", "rrr"], {"r": "Red", "l": "RedLight"}), (1.7, e, e), TURN @ T((-.85, 2 * e + e / 2, -3.4)))

# ---- final size
G = .86
for name, (at, grids) in m.parts.items(): m.parts[name] = (at * G, [(cells, scale, Matrix.Diagonal((G, G, G, 1)) @ f) for cells, scale, f in grids])
