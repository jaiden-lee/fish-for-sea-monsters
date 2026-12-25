"""Last Cast, the rarest catch of all: a black dragon with a skull mask, an eclipse behind its horns and a fish hook on its chain tail.
Sheet 09-Secret-and-Forgotten/85-87-Forgotten.png, row 3."""
# ---- the cast: plain numbers, so its shape can be tried without Blender
BEATS = 4
# which way each piece points, from the shoulders to the hook, in degrees: 0 is straight back, 90 is up, 180 is forward over the back, 270 hangs down again
SPINE = 7
RESTING = [0] * SPINE + [50, 67, 78, 68, 44, 7, -30, -57, -75, -86, -90]
WOUND = [2, 4, 9, 20, 40, 62, 82, 86, 78, 62, 37, 10, -17, -42, -62, -76, -84, -88]
THROWN = [6, 16, 28, 46, 68, 88, 104, 114, 124, 136, 150, 163, 174, 184, 194, 212, 246, 270]      # high enough to clear the eclipse and the nose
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
            for i, (root, flat) in enumerate(BLADES[name]):                       # the fingers: they shut like a fan and snap open one after the other
                j = min(bones - 1, int(root / 15 * bones)); hold = late * .05 + .06 * i
                shut = act(hold, (1.0, 0), (1.8, 1), (1.95, 1), (2.42, -.45), (2.7, -.15), (3.2, -.2), (3.95, 0))
                fins.append(hinge(f"{side}{name}Blade{i + 1}", f"{side}{name}{'ABC'[j]}", -Y, [(q(n), -(4 + 7 * i), 0, shut), (q(n), 2.2, late + 2.2 + .4 * i), (q(flat), 5.5 * up, late + 1.2 + .45 * i)]))
    for i, (part, parent) in enumerate(LOOPS):
        late = 1.6 + .3 * i; fins.append(hinge(part, parent, -Z, [(Y, 11, late), (Y, 3, 2 * late, lambda x: math.sin(2 * x)), (X, 1, 0, act(.12 + .02 * i, (1, 0), (1.9, -6), (2.0, -6), (2.5, 8), (2.8, -4), (3.1, 2), (3.6, 0)))]))
    for k in range(SPINE, N):
        a = math.radians(RESTING[k - 1]); out = [(Vector((0, -math.cos(a), math.sin(a))), 1.5 * G, 0, when(lambda t, k=k: pay(k, t)))] if k > SPINE else []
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

# ---- body: black plates that get smaller toward the tail, in a slow S. Each has a gold rim and spikes that lie back
SHOULDER = 5.0; MID = -.4; LONG = 23; COUNT = 8
def spine(y): return Vector((0, y, MID + 1.3 * math.sin(math.tau * (SHOULDER - y) / LONG)))
def thick(y): t = (SHOULDER - y) / LONG; return 5.3 - 3.5 * max(0, t) ** .9
for part in ("Torso", "Neck", "Heart"): m.part(part, (0, SHOULDER, -.3))
def plate(part, a, b, w, rim=True, side=True):
    d = b - a; f = frame(a, d, (1, 0, 0)); long = d.length; r = w * .76
    box(part, (long / 2, 0, 0), (long + .5, w, w * .84), "Black", f); box(part, (long / 2 - .2, 0, 0), (long + .1, r, r), "BlackLight", f @ Matrix.Rotation(math.pi / 4, 4, "X"))
    if rim: box(part, (long - .1, 0, 0), (.5, w + .5, w * .84 + .5), "Gold", f)
    back = d.normalized(); top = a + Vector((0, 0, w * .4)); bar(part, top - back * .3, top + back * (long * .8 + .5) + Vector((0, 0, w * .36 + .5)), (1, 0, 0), w * .34, .9, "Plum", .3)
    if side: s = a + Vector((w * .44, 0, 0)); bar(part, s - back * .2, s + back * (long * .8 + .5) + Vector((w * .32 + .5, 0, -.3)), (0, 0, 1), w * .36, .8, "Plum", .3, BOTH)
for i in range(COUNT): y = SHOULDER - LONG / COUNT * i; plate("Torso", spine(y), spine(y - LONG / COUNT), thick(y), True, i not in (1, 2, 4))
plate("Neck", Vector((0, 11.6, .4)), Vector((0, 8, 0)), 5.0); plate("Neck", Vector((0, 15, .6)), Vector((0, 11.6, .4)), 4.4, False)
box("Neck", (0, 6.6, -.3), (5.2, 4, 4.4), "Black"); box("Heart", (0, 3.8, -3.1), (2.2, 2.2, 1.6), "Gold")      # the clasp where the big chain hangs

# ---- skull mask: long sharp planks of bone that meet in a hooked beak, with spikes that sweep back
m.part("Head", (0, 13.7, .8)); m.part("Jaw", (0, 17.4, -1.3))
box("Head", (0, 16.3, 1.2), (4.4, 4.6, 4), "BoneDeep")
bar("Head", (0, 16, 3.5), (0, 25.6, .7), (1, 0, 0), 2.5, 1.5, "Bone"); bar("Head", (0, 25.2, .5), (0, 27.6, -2.6), (1, 0, 0), 1.3, 1.5, "Bone")
bar("Head", (0, 18.4, 3.6), (0, 14.2, 7), (1, 0, 0), 1.7, 1.4, "Bone"); bar("Head", (0, 14.6, 6.6), (0, 12, 10), (1, 0, 0), .9, .9, "Bone")
bar("Head", (2.7, 16, .3), (.75, 26, -.5), (0, 0, 1), 2.1, 1.3, "Bone", .4, BOTH)                              # upper jaw
bar("Head", (.7, 23.6, 1.7), (3.7, 17, 3.2), (0, 0, 1), 1.5, 1.2, "Bone", .4, BOTH); bar("Head", (3.5, 17.4, 3.2), (5.7, 12.4, 5.6), (0, 0, 1), 1.2, 1, "Bone", .4, BOTH)      # brow, ending in a spike
bar("Head", (2.9, 17.6, .2), (5.6, 11.8, -.6), (0, 0, 1), 1.7, 1, "Bone", .4, BOTH)                             # cheek spike
bar("Head", (2.95, 17.5, 2.2), (1.9, 21.6, 1.1), (0, 0, 1), 1.9, 1.3, "Ink", 0, BOTH); bar("Head", (3.05, 17.9, 2.05), (2.12, 21.3, 1.05), (0, 0, 1), .95, 1.5, "Eye", 0, BOTH)      # a slanted, glowing eye
bar("Head", (2.9, 19, 1.75), (2.45, 20.4, 1.35), (0, 0, 1), .5, 1.75, "Sun", 0, BOTH)
for x, y, h in ((1.05, 24.6, 2.2), (1.6, 22, 1.8), (2.1, 19.6, 1.5)): bar("Head", (x, y, -1.1), (x - .1, y - .4, -1.4 - h), (0, 1, 0), .8, .7, "Bone", .2, BOTH)
box("Head", (0, 0, 0), (1.3, 1.3, .5), "Gold", turned(frame((0, 20.4, 3.05), (1, 0, 0), (0, 1, -.29)), 45))
bar("Jaw", (1.9, 16.4, -2.1), (.6, 24, -5), (0, 0, 1), 1.7, 1.2, "Black", .4, BOTH); bar("Jaw", (0, 16.6, -1.9), (0, 23.4, -4.5), (1, 0, 0), 2.4, .9, "Mouth", 0); bar("Jaw", (0, 23.4, -4.8), (0, 25.4, -8.4), (1, 0, 0), 1.2, 1.4, "Plum")
for x, y, z in ((.75, 23.7, -4), (1.35, 20.6, -2.9)): box("Jaw", (x, y, z), (.65, .7, 1.7), "Bone", MIRROR); box("Jaw", (x, y, z), (.65, .7, 1.7), "Bone")

# ---- horns: out and back, then curling up and in to a point
HORN = [(2.0, 15, 2.9), (5.2, 13.2, 3.0), (8.6, 11.8, 4.4), (11, 11.2, 7.3), (11.4, 11.6, 10.6), (9.9, 12.8, 13.4), (7.3, 14.4, 14.6), (4.9, 16, 14)]
for i, (a, b) in enumerate(zip(HORN, HORN[1:])): w = (2.5, 2.8, 2.8, 2.5, 2.1, 1.6, 1.0)[i]; bar("Head", a, b, (0, 1, 0), w, w * .9, ("RedDeep", "Red")[i % 2] if i < 6 else "RedLight", w * .4, BOTH)

# ---- eclipse: a black moon in a turning corona with long rays, on a gold mount that stands on the neck
LEAN = math.radians(20); HALO = Vector((0, 6.4, 10.6)); HALO_N = Vector((0, math.cos(LEAN), math.sin(LEAN)))
f = frame(HALO, (-1, 0, 0), (0, -math.sin(LEAN), math.cos(LEAN))); m.part("Halo", (0, 6.2, 2.4)); m.part("Corona", HALO)
for n in range(3): box("Halo", (0, 0, 0), (7.3, 7.3, 2.7 + .16 * n), "Ink", turned(f, 30 * n)); box("Corona", (0, 0, 0), (9.2, 9.2, 1.7 + .16 * n), ("Gold", "Sun", "Gold")[n], turned(f, 30 * n + 15))
for n in range(6): box("Corona", (0, 0, 0), ((20.5, 16.5)[n % 2], (1.0, .8)[n % 2], 1.5 - .16 * n), "Sun" if n % 2 == 0 else "Flame", turned(f, 30 * n))
bar("Halo", (0, 5.8, 1.4), (0, 5.0, 7), (1, 0, 0), 1.8, 1.4, "GoldDeep")

# ---- wings: a black arm in front, and long fingers behind it, each with its own red skin. Together they end in ragged points
WINGS = {"Wing1": ((2.0, 1.4, 1.3), 30, 30, .98), "Wing2": ((1.6, -7.2, .6), 8, 24, .86), "Low1": ((1.9, -1.2, -1.6), -46, -24, .66), "Low2": ((1.4, -10.4, -1.7), -40, -18, .56)}
# where a finger grows on the arm (along, back), its angle back from the arm, length and width
FINGERS = {"W": [((3, -.4), 92, 10, 4.0), ((6.6, -.8), 70, 13, 4.6), ((10.4, .2), 50, 14.5, 4.6), ((13.6, 1.8), 29, 13.5, 4.2)],
    "M": [((4, -.4), 86, 11, 4.6), ((8.6, -.4), 60, 14, 5.2), ((13, 1.4), 34, 14, 4.6)], "L": [((4, -.4), 82, 11, 4.8), ((8.6, -.4), 57, 14, 5.2), ((13, 1.4), 32, 14, 4.6)]}
BLADES = {}
for name, (at, tilt, rise, k) in list(WINGS.items()):                               # degrees up toward the tip, degrees up toward the back, size
    a = math.radians(tilt); out = Vector((math.cos(a), 0, math.sin(a))); a = math.radians(rise); rear = Vector((0, -math.cos(a), math.sin(a))); WINGS[name] = (at, tilt, k, rear.cross(out).normalized()); BLADES[name] = []
    f = frame(at, out, rear); fingers = FINGERS["M" if name == "Wing2" else name[0]]
    for side, g in (("Right", I), ("Left", MIRROR)):
        m.part(side + name, g @ Vector(at)); arm = [(-1, .3), (7.4, -1), (14.6, 2.4)]
        for j, (a, b) in enumerate(zip(arm, arm[1:])): d = Vector((b[0] - a[0], b[1] - a[1], 0)) * k; box(side + name, (d.length / 2, 0, 0), (d.length + .6, (2.1 - .6 * j) * k, 1.7 - .3 * j), "Black" if j == 0 else "BlackLight", turned(g @ f @ T((a[0] * k, a[1] * k, 0)), math.degrees(math.atan2(d.y, d.x))))
        for i, ((c, u), angle, long, wide) in enumerate(fingers):
            part = f"{side}{name}Blade{i + 1}"; h = turned(f @ T((c * k, u * k, .1 - .16 * i)), angle); m.part(part, g @ h.translation); h = g @ h; l, w = long * k, wide * k
            box(part, (l * .33, w * .5, 0), (l * .72, w, .7), "Red" if i % 2 else "RedDeep", h)                 # skin, behind its bone
            if name[0] == "W" or i: box(part, (l * .79, w * .3, 0), (l * .36, w * .58, .6), "RedLight" if i % 2 else "Red", h)
            box(part, (l * .52, 0, 0), (l * 1.04, .62 * k ** .5, 1.15), "Plum" if i % 2 else "BlackLight", h)
            if side == "Right": BLADES[name].append((c, out))

# ---- gold chain that winds around the body
for i in range(12):
    a, b = ((spine(y) + Vector((math.sin(q), 0, math.cos(q))) * (thick(y) / 2 + .75)) for t in (i, i + 1) for y, q in ((2.6 - 1.55 * t, .9 + .78 * t),))
    w, h = (1.25, .5) if i % 2 else (.5, 1.25); bar("Torso", a, b, (a + b) / 2 - spine((a.y + b.y) / 2), w, h, "Gold" if i % 2 else "GoldDeep", .5)

# ---- the big chain that hangs below the neck
LOOPS = []; line = [Vector((0, 12 - 8.4 * t, -2.2 - 6.4 * (1 - (2 * t - 1) ** 2) ** .8)) for t in (0, .08, .27, .5, .73, .92, 1)]
for i, (a, b) in enumerate(zip(line, line[1:])):
    part = f"Loop{i + 1}"; m.part(part, (0, a.y, -2.2)); LOOPS.append((part, ("Neck1", "Neck1", "Heart", "Heart", "Heart", "Heart")[i])); w, h = (1.5, .6) if i % 2 else (.6, 1.5); bar(part, a, b, (1, 0, 0), w, h, "Gold" if i % 2 else "GoldDeep", .7)

# ---- tail: links that lie flat and stand up in turn, a gold lantern with a red gem, and the great hook
LINKS = [f"Link{i + 1}" for i in range(N - SPINE - 1)] + ["Hook"]; P = 1.5 * 15 / (N - SPINE - 1)
p = Vector((0, -17.6, MID))
for i, name in enumerate(LINKS[:-1]):
    a = math.radians(RESTING[SPINE + i]); d = Vector((0, -math.cos(a), math.sin(a))); m.part(name, p); w, h = (1.9, .8) if i % 2 else (.8, 1.9); bar(name, p, p + d * P, (1, 0, 0), w, h, "Gold" if i % 2 else "GoldDeep", 1.75); p = p + d * P
m.part("Hook", p); TURN = T(p) @ Matrix.Rotation(math.radians(28), 4, "Z")
box("Hook", (0, 0, -.5), (2.1, 2.1, 1), "Gold", TURN); box("Hook", (0, 0, -3.3), (2.3, 2.3, .9), "Gold", TURN); box("Hook", (0, 0, -1.9), (1.7, 1.7, 2.2), "Eye", TURN @ T((0, 0, 0)))
CURVE = [(0, -3.4), (-.9, -6), (-.6, -8.8), (1.4, -10.9), (4.2, -11.2), (6.4, -9.4), (6.9, -6.6), (6.2, -3.8)]
for i, ((a, b), (c, d)) in enumerate(zip(CURVE, CURVE[1:])): w = (1.5, 1.9, 2.3, 2.4, 2.1, 1.7, 1.0)[i]; bar("Hook", (0, a, b), (0, c, d), (1, 0, 0), w * .8, w, "RedLight" if i in (2, 6) else "Red" if i % 2 else "Eye", w * .35, (TURN,))
bar("Hook", (0, 6.5, -5), (0, 4.4, -6.9), (1, 0, 0), .8, .9, "RedLight", .2, (TURN,))

# ---- final size
G = .84
for name, (at, grids) in m.parts.items(): m.parts[name] = (at * G, [(cells, scale, Matrix.Diagonal((G, G, G, 1)) @ f) for cells, scale, f in grids])
