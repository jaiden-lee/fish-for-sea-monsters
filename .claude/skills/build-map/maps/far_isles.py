"""Mountains and islands on the horizon around Beacon Falls. Only for looks: nobody can reach them, so they have no hitboxes.

Everything is modeled small, then made SCALE times bigger, so its studs are too, and you can still see them from the island.
All of it becomes ONE mesh around the whole map. On low graphics Roblox hides parts that are far away, but never one that goes around the camera.
Center of the hole is 0, 0, 0. North is -Z. The water surface is Y 0. A mesh can be 2,048 studs wide at most.
"""
PALETTE = [("Grass", "#8EE03C", "studs"), ("GrassDark", "#57BD38", "studs"), ("Leaf", "#48D05A", "studs"), ("LeafDark", "#12A56E", "studs"), ("Rock", "#4C80AB", "studs"),
           ("RockLight", "#66A0C8", "studs"), ("RockDark", "#38658F", "studs"), ("Snow", "#F5FFFA", "studs"), ("SnowShade", "#C9E4F2", "studs"), ("Sand", "#FFDC82", "studs"),
           ("SandSide", "#F2B552", "studs"), ("Trunk", "#CF7D3C", "studs"), ("Falls", "#4FE6F5", "studs"), ("Shallows", "#2BE8E0", "studs"), ("Foam", "#F5FFFA", "plain")]
SCALE, CELL = 4, 4                          # one drawn stud is 8 studs wide. Land is made of columns of CELL
kit = Kit("FarIsles", PALETTE, OUT); kit.far = True
def mid(v): return math.floor(v / CELL) * CELL + CELL / 2
def step(h, s=2): return max(s, round(h / s) * s)

def isle(name, reach, height, color, bands):
    """height(x, z) gives the height of a column or None, color(x, z, h) its top, bands its sides from the top down. Shallow water and foam go around it."""
    g = Ground(reach, -3.); tall = lambda x, z: height(x, z) if abs(x) < reach and abs(z) < reach else None
    def rule(x, z, h, c):
        x, z = mid(x), mid(z); h = tall(x, z)
        if h is not None: return step(h), color(x, z, step(h))
        if any(tall(x + a, z + b) is not None for a, b in ((CELL, 0), (-CELL, 0), (0, CELL), (0, -CELL))): return .2, "Foam" if noise("foam", name, x, z) > .6 else "Shallows"
    def side(x, z, h, c): return [(9, c)] if h < 1 else bands(mid(x), mid(z), h, c)
    g.fill(rule); g.cut(kit, lambda x, z: name, side)

def rocky(name, lip):
    def bands(x, z, h, c):
        n = lambda i: ("Rock", "Rock", "RockLight", "RockDark")[int(noise("side", name, x, z, i) * 4)]
        if c == "Snow": return [(4, "Snow"), (10, "SnowShade" if noise("ice", name, x, z) > .45 else "Snow")] + [(d, n(d)) for d in (20, 80)]       # snow covers the sides too
        return [(2, lip.get(c, c))] + [(d, n(d)) for d in (6, 12, 20, 80)]
    return bands
LIP = {"Grass": "GrassDark", "Leaf": "LeafDark", "Snow": "SnowShade", "Sand": "SandSide"}
def rough(name, x, z, by): return (noise("rough", name, x, z) - .5) * by
def cone(x, z, cx, cz, r, h, power=1.3): return h * max(0, 1 - math.hypot(x - cx, z - cz) / r) ** power

# ---- mountains
def peak(name, tops, reach, snow):
    """tops: (x, z, radius, height). Above snow it's white, and the foot is green."""
    def height(x, z): h = max(cone(x, z, *t) for t in tops); return h + rough(name, x, z, 3 + h * .1) if h > 1.2 else None
    def color(x, z, h): return "Snow" if h > snow + rough(name + "s", x, z, 6) else ("RockLight" if noise(name, x, z) > .6 else "Rock") if h > snow * .55 else "Leaf" if noise(name, x, z) > .7 else "Grass"
    isle(name, reach, height, color, rocky(name, LIP))
peak("SnowPeak", [(-2, 0, 34, 50), (14, 8, 24, 30), (-20, -6, 20, 24)], 40, 26)
peak("SnowRange", [(-20, 2, 26, 36), (4, -4, 30, 46), (27, 4, 21, 28)], 48, 23)

# ---- a table mountain with a waterfall at its south side
def mesa(x, z):
    r = math.hypot(x * .85, z); r += rough("mesa", x, z, 5)
    return 26 + (6 if math.hypot(x + 8, z + 6) < 11 else 0) if r < 19 else 14 if r < 24 and z < 6 else 5 if r < 30 else None
isle("Mesa", 40, mesa, lambda x, z, h: "Leaf" if noise("m", x, z) > .7 else "Grass", rocky("Mesa", LIP))

# ---- low, round and green
def hills(x, z):
    h = max(cone(x, z, -12, 2, 24, 20, .8), cone(x, z, 13, -2, 20, 14, .8)); return h + rough("hills", x, z, 1.5) if h > 1 else 2 if math.hypot(x, z * 1.3) < 31 else None
isle("Hills", 36, hills, lambda x, z, h: "Sand" if h <= 2 else "Leaf" if noise("h", x, z) > .65 else "Grass", rocky("Hills", LIP))
def beach(x, z):
    r = math.hypot(x, z * 1.4) + rough("beach", x, z, 3); return (6 if r < 8 else 4) if r < 13 else 2 if r < 21 else None
isle("PalmIsle", 28, beach, lambda x, z, h: "Sand" if h <= 2 else "Grass", rocky("PalmIsle", LIP))

# ---- rock needles
NEEDLES = [(-12, -2, 4.5, 24), (0, 2, 5, 34), (2, 6, 7, 16), (14, -6, 4.5, 15), (-14, 10, 3.5, 9)]
def needles(x, z):
    tops = [h + (4 if noise("n", x, z) > .5 else 0) for a, b, r, h in NEEDLES if math.hypot(x - a, z - b) < r]
    if tops: return max(tops)
    return 3 if math.hypot(x, z) < 19 and noise("n2", x, z) > .35 else None
isle("Needles", 28, needles, lambda x, z, h: "Rock" if h < 5 else "Leaf" if noise("n", x, z) > .5 else "Grass", rocky("Needles", LIP))

# ---- things that stand on them, as blocks
def on(name): return kit.pieces[name].setdefault("adder", Piece(kit, name))
def pine(name, x, z, y, s=1.):
    p = on(name); p.block("Trunk", (x, y + 1 * s, z), (1.4 * s, 2.4 * s, 1.4 * s))
    for w, h, at in ((6, 2.6, 3), (4.4, 2.4, 5.3), (2.6, 2.4, 7.5)): p.block("LeafDark", (x, y + at * s, z), (w * s, h * s, w * s))
def palm(name, x, z, y, lean):
    p = on(name); r = rad(lean); a = Vector((cos(r), 0, sin(r)))
    for i, k in enumerate((0, .8, 2.2)): p.block("Trunk", Vector((x, y + 1.6 + i * 3, z)) + a * k, (1.6, 3.4, 1.6), -lean)
    for i in range(5):
        way = Vector((cos(r + i * 1.257), 0, sin(r + i * 1.257))); top = Vector((x, y + 9.4, z)) + a * 2.4
        p.block("Leaf" if i % 2 else "LeafDark", top + way * 3 - Vector((0, .5, 0)), (5.6, 1, 2.2), -math.degrees(r + i * 1.257), 0, -18)
sin, cos, rad = math.sin, math.cos, math.radians
for x, z, l in ((-6, 2, 200), (2, -2, 330), (6, 2, 20)): palm("PalmIsle", x, z, step(beach(mid(x), mid(z)) or 2), l)
for x, z in ((-22, 10), (-14, 14), (2, 10), (18, 6), (22, -6), (-10, 2), (12, -2)): h = hills(mid(x), mid(z)); pine("Hills", mid(x), mid(z), step(h), 1 + .3 * noise("p", x))
for x, z in ((-10, 6), (6, -10), (10, 6), (-2, 10)): pine("Mesa", mid(x), mid(z), step(mesa(mid(x), mid(z))), 1.1)
p = on("Mesa"); front = max(z for z in range(-38, 40, CELL) if (mesa(2, z) or 0) >= 26) + CELL / 2          # the edge the water falls from
p.block("Falls", (2, 26.2, front - 5), (4, 1, 10)); p.block("Falls", (2, 13.2, front + .4), (4, 27, 1)); p.block("Foam", (2, 1, front + 1.6), (7, 2.4, 4))
p = kit.piece("Arch")                       # a gate of rock in the sea
for color, at, size in (("Rock", (-13, 9, 0), (8, 24, 9)), ("RockDark", (-14, 2, 1), (13, 10, 13)), ("Rock", (12, 8, 0), (7, 22, 8)), ("RockDark", (13, 1.5, -1), (12, 9, 12)), ("RockLight", (0, 22, 0), (34, 7, 9)),
                        ("GrassDark", (0, 26, 0), (36, 2, 10)), ("Grass", (-6, 27.5, 0), (20, 2, 8)), ("RockLight", (-7, 16.5, 0), (6, 6, 7)), ("RockDark", (7, 17, 0), (5, 5, 6)), ("Shallows", (0, -1.3, 0), (44, 3, 20)), ("Foam", (0, -1.4, 0), (50, 3, 12))): p.block(color, at, size)
pine("Arch", 6, 0, 27, 1); pine("Arch", -9, 0, 28.5, .8)

# ---- the ring: piece, direction in degrees from the east, clockwise (270 is north), distance, its own turn. Gaps leave open sea
RING = [("SnowPeak", 247, 810, 20), ("PalmIsle", 262, 560, 40), ("Hills", 277, 830, 0), ("SnowRange", 300, 800, 200), ("Needles", 319, 610, 90), ("PalmIsle", 340, 580, 150), ("Hills", 352, 800, 120), ("Arch", 10, 620, 75),
        ("SnowPeak", 32, 840, 250), ("Hills", 56, 760, 200), ("Needles", 73, 640, 0), ("Mesa", 95, 780, 180), ("PalmIsle", 112, 560, 80), ("SnowRange", 134, 800, 45), ("Arch", 155, 640, 280),
        ("SnowPeak", 193, 830, 130), ("PalmIsle", 208, 570, 220), ("Mesa", 224, 760, 60)]
kit.finish(); parts, kit.pieces = kit.pieces, {}; kit.piece("FarIsles"); every = kit.pieces["FarIsles"]["faces"]
import sys; sys.path.insert(0, os.path.join(HERE, "..", "..", "stud-modeling", "scripts")); from no_flicker import lift
for part in parts.values():
    fs = part["faces"]
    for n, q in lift([(f[0], f[2]) for f in fs], .1).items(): fs[n] = (q, *fs[n][1:])
def seen(q):
    """Can anyone within SEEN studs of the middle, and up to 250 high, see this face? The back sides are left out."""
    n = (q[1] - q[0]).cross(q[2] - q[0]).normalized(); return n.x * -q[0].x + n.z * -q[0].z + SEEN * math.hypot(n.x, n.z) + max(0, n.y * (250 - q[0].y), n.y * -q[0].y) > 0
SEEN = 430
for name, a, r, yaw in RING:
    at, rot = Vector((r * cos(rad(a)), 0, r * sin(rad(a)))), turn(yaw)
    every += [f for f in (([at + rot @ v * SCALE for v in q], st, color) for q, st, color in parts[name]["faces"]) if seen(f[0])]
kit.isles = {n: 2 * len(p["faces"]) for n, p in parts.items()}; print("ISLES", kit.isles, 2 * len(every))
kit.place("FarIsles"); kit.native("Sea", (4000, 1, 4000), (0, -1, 0), "#0A93D6")            # the sea is only for the pictures
VIEWS = [dict(file="spawn.png", eye=(0, 30, 118), at=(0, 60, -300), fov=80), dict(file="above.png", eye=(0, 240, 300), at=(0, 0, -400), fov=90),
         dict(file="mountain.png", eye=(-100, 90, -350), at=(-316, 60, -746), fov=60), dict(file="east.png", eye=(0, 30, -118), at=(-60, 60, 500), fov=80)]
