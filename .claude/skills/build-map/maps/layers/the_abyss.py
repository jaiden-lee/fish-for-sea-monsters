"""The Abyss, 800 to 1500 m. Dark, still and lonely: the skeleton of a sea monster curls around the whole cave, above a whale fall. Violet crystals and a few lures are the only light."""
layer = Layer("TheAbyss", [
    ("Rock", "#3F4A9C", "rock"), ("RockLight", "#5362BC", "rock"), ("RockDark", "#3D3189", "rock"), ("Far", "#222960", "rock"), ("Silt", "#8893DA", "studs"), ("SiltDark", "#6673C4", "studs"),
    ("Bone", "#EADFCB", "faint"), ("BoneLight", "#FFF6E2", "faint"), ("BoneDark", "#B3A6BC", "faint"), ("Crystal", "#9A4DF2", "plain"), ("CrystalLight", "#C58BFF", "plain"), ("CrystalDark", "#6A2CC4", "plain"),
    ("Ice", "#58D6FF", "plain"), ("IceDark", "#2E93DC", "plain"), ("Iron", "#7A86B8", "studs"), ("IronDark", "#56608F", "studs"), ("Rust", "#94745F", "studs"), ("Angler", "#6A58C8", "studs"), ("AnglerDark", "#4A3BA0", "studs"), ("Ink", "#0E1136", "plain"), ("Worm", "#F0A6D8", "plain")], OUT)
H, R = layer.H, layer.radius; GLOW = dict(Violet="#CFA0FF", Ice="#9CF2FF")
def glow(size, pos, color, rot=None, tag="LayerPulse", see=0., **more): layer.native("Glow", size, pos, GLOW[color], rot, material="Neon", transparency=see, group="Glow", tag=tag, shadow=False, **more)
def path(p, points, wide, color, thick=1.):
    """Blocks along a line of points that get thinner."""
    n = len(points) - 1
    for i, (a, b) in enumerate(zip(points, points[1:])):
        d = b - a; w = wide[0] + (wide[1] - wide[0]) * i / max(1, n - 1); p.data["blocks"].append((color, (a + b) / 2, Vector((w, d.length + w * .4, w * thick)), Vector((0, 1, 0)).rotation_difference(d).to_matrix(), False))
def around(angle, far, y): return turn(-angle) @ Vector((0, 0, -far)) + Vector((0, y, 0))              # 0 is the back, -90 the left, 90 the right

# ---- rock: broken basalt columns, 12 wide, with pale silt on the wide steps
rock = Rock(layer, cell=4); r = np.hypot(rock.x, rock.z); qx, qz = (np.floor(a / 12) * 12 + 6 for a in (rock.x, rock.z)); rq = np.hypot(qx, qz); column = lambda seed: value_noise(qx * 1.37 + 5, qx * 0, qz * 1.37 + 5, 9, seed)
calm = np.clip(np.minimum(-rock.y, H + rock.y) / H / .1 - .35, 0, 1)                                 # near the openings the rock keeps its plain round shape, so the layers fit
rock.fill(np.where(calm > 0, rq, r) > R(np.where(calm > 0, np.floor((rock.y + 60 * column(1)) / 28) * 28, rock.y)) + calm * (6 + 26 * (column(2) - .5) + 18 * (rock.noise(40, 3, (1, 2.5, 1)) - .5)), "Rock")
def ledge(y0, a0, spread, out, seed, thick=8):
    d = (np.degrees(np.arctan2(qx, -qz)) - a0) / spread; edge = np.maximum(R(y0) - out * np.sqrt(np.clip(1 - d * d, 0, 1)), layer.clear + 5); deep = rq - edge
    rock.fill((np.abs(d) < 1) & (deep > 0) & (r > layer.clear + 5) & (rock.y < y0 + 4 * np.floor(np.clip(deep / 14, 0, 3) + 1.6 * column(seed) - .5)) & (rock.y > y0 - thick - deep * .5 - 24 * column(seed + 30)), "Rock")
for i, (y0, a0, spread, out) in enumerate(((-34, -82, 40, 50), (-76, -98, 42, 58), (-112, 98, 44, 56), (-158, 84, 36, 52), (-184, -62, 50, 60), (-212, 104, 44, 60), (-232, -104, 40, 60), (-256, 14, 70, 46), (-264, -92, 46, 54), (-266, 104, 40, 50))): ledge(y0, a0, spread, out, i + 4)
n = np.pad((rock.v > 0).astype(int), 1, mode="edge")                                                  # round off single cubes
for a in range(3): n = sum(np.take(n, np.arange(1, n.shape[a] - 1) + d, a) for d in (-1, 0, 1))
rock.fill((n > 16) & (rock.v == 0) & (r > layer.clear + 5), "Rock"); rock.carve(n < 10); rock.prune()
def wide(where, need=12):
    """Only the cubes that are part of a wide floor."""
    n = np.pad(where.astype(int), ((2, 2), (0, 0), (2, 2)))
    for a in (0, 2): n = sum(np.take(n, np.arange(2, n.shape[a] - 2) + d, a) for d in range(-2, 3))
    return where & (n >= need)
floor = wide(rock.open_above())
rock.paint(column(20) > .66, "RockLight"); rock.paint(column(21) < .34, "RockDark"); rock.paint((r > R(rock.y) - 6) & (column(22) < .7), "Far"); rock.paint(floor, "SiltDark"); rock.paint(floor & (column(23) > .4), "Silt")
def build_seen(rock, name):
    """Like rock.build, without the walls beside the camera that not even a wide phone shows. The rims around both openings stay whole."""
    old, start = set(layer.pieces), len(layer.placed); rock.build(name); quads = [q for n in list(layer.pieces) if n not in old for q in layer.pieces.pop(n)["faces"]]; del layer.placed[start:]
    def seen(q): m = sum(q[0], Vector()) / 4; return m.z < layer.camera - abs(m.x) / 2.4 or not -H * .93 < m.y < -H * .07
    parts = [[q for q in quads if seen(q)]]
    while len(parts[0]) * 2 > MAX_TRIANGLES: parts = [h for part in parts for mids in [np.array([sum(q[0], Vector()) / 4 for q in part])] for order in [np.argsort(mids[:, int(np.argmax(np.ptp(mids, axis=0)))], kind="stable")] for h in ([part[i] for i in order[:len(part) // 2]], [part[i] for i in order[len(part) // 2:]])]
    for n, part in enumerate(parts): layer.piece(f"{name}{n + 1:02}").data["faces"].extend(part); layer.place(f"{name}{n + 1:02}", group="Rock")
build_seen(rock, "Wall")

# ---- the sea monster: a spine that curls down around the back, from its tail at the top right to its skull at the left
p = layer.piece("Vertebra"); p.block("Bone", (0, 0, 0), (7, 7, 5.4), solid=False).block("BoneLight", (0, 7, -1), (2, 9, 3.6), pitch=-14, solid=False).block("BoneDark", (0, -.4, 0), (14, 2.4, 3), solid=False)
p = layer.piece("TailBone"); p.block("Bone", (0, 0, 0), (3.6, 3.6, 5), solid=False).block("BoneLight", (0, 3.4, -.6), (1.4, 4.6, 2.4), pitch=-14, solid=False).block("BoneDark", (0, 0, 0), (7, 1.4, 1.8), solid=False)
def rib(name, tall, out):
    for side in (-1, 1): path(layer.piece(name + "LR"[side > 0]), [Vector((side * out * x, -tall * y, 0)) for x, y in ((.08, .02), (.55, .02), (.88, .16), (1, .38), (.96, .6), (.78, .8), (.46, .96))], (4.2, 2), "Bone")
rib("RibBig", 46, 21); rib("RibMid", 34, 16)
def body(t): return around(104 - 141 * t, 84 - 6 * math.sin(math.pi * t), -44 - 96 * t ** 1.15 + 12 * math.sin(t * 7))
at = 0; k = 0
while at < 1:
    here = body(at); T = (body(at + .004) - here).normalized(); S = Vector((0, 1, 0)).cross(T).normalized(); U = T.cross(S); rot = Matrix((S, U, T)).transposed(); small = at < .3
    layer.place("TailBone" if small else "Vertebra", here, rot=rot, group="Monster")
    if .36 < at < .9 and k % 2 == 0:
        for s in "LR": layer.place(("RibBig" if .48 < at < .8 else "RibMid") + s, here, rot=rot, group="Monster")
    at += (5.6 if small else 6.6) / 245; k += 1
skull = layer.piece("Skull"); jaw = layer.piece("Jaw"); B = lambda color, mid, size, **t: skull.block(color, mid, size, solid=False, **t); J = lambda color, mid, size, **t: jaw.block(color, mid, size, solid=False, **t)      # looks toward +Z
B("Bone", (0, 4, 0), (28, 18, 22)); B("BoneLight", (0, 13.5, -1), (20, 5, 20)); B("BoneLight", (0, 17, -5), (6, 5, 16)); B("BoneDark", (0, -4, -2), (22, 6, 18)); B("Bone", (0, 5, 17), (20, 11, 16)); B("Bone", (0, 3.4, 31), (15, 8.4, 16)); B("BoneLight", (0, 3, 40), (11, 7, 6)); B("BoneLight", (0, 10, 20), (7, 4, 24), pitch=8)
for s in (-1, 1):
    B("BoneLight", (s * 11, 10.5, 8), (10, 4, 12), roll=-s * 14); B("Ink", (s * 13.2, 4.6, 6), (3, 7, 8)); B("Ink", (s * 9, 5, 10.6), (7, 6.4, 3)); B("BoneDark", (s * 14, -2, 2), (4, 6, 20)); B("Ink", (s * 3, 6.7, 41), (2.4, 1.6, 4))
    for i, z in enumerate((14, 19, 24, 29, 34, 39)): B("BoneLight", (s * (9.4 - max(0, i - 1) * 1.05), -2.6 - (i % 2), z), (2.6, 7 + 2 * (i % 2), 2.6))
    J("BoneDark", (s * 11, 2, 0), (4, 11, 7)); J("Bone", (s * 9.4, -2, 15), (4, 6, 30), yaw=-s * 7)
    for i, z in enumerate((10, 16, 22, 28)): J("BoneLight", (s * (9.6 - i * .8), 3, z), (2.4, 6 + 2 * (i % 2), 2.4))
J("Bone", (0, -2, 31), (14, 6, 6))
for x in (-3, 3): J("BoneLight", (x, 3, 32), (2.4, 7, 2.4))
P, face = around(-43, 78, -146), turn(60, 5, 4); layer.place("Skull", P, rot=face, group="Monster"); layer.place("Jaw", P + face @ Vector((0, -9, 3)), rot=face @ turn(0, 20), group="Monster")
glow((1, 3, 3.4), P + face @ Vector((-14.8, 4.6, 6)), "Violet", face)

# ---- the whale fall on the lowest ledge: ribs that stand up like the arches of a hall
F = -258
for i in range(7):
    at, rot = around(4, 90, F).lerp(around(39, 82, F), i / 6), turn(52)
    for s in "LR": layer.place(("RibMid" if i in (0, 6) else "RibBig") + s, at, rot=rot @ turn(0, 0, 180), group="WhaleFall")
    layer.place("Vertebra", at + Vector((0, 2, 0)), rot=rot, group="WhaleFall")
p = layer.piece("BoneChunk"); p.block("Bone", (0, 1.2, 0), (9, 2, 2), yaw=20, solid=False).block("BoneLight", (4.2, 1.4, -1.4), (2.8, 2.8, 3), yaw=20, solid=False).block("BoneLight", (-4.2, 1.4, 1.4), (2.8, 2.8, 3), yaw=20, solid=False).block("BoneDark", (1, 1, 4), (6, 1.6, 1.6), yaw=-35, solid=False)

# ---- crystals: long square shards, and a glowing tip on the tallest one
lights = {}
def shard(p, foot, tall, w, yaw, lean, light, mid, dark):
    rot = turn(yaw) @ turn(0, 0, -lean) @ turn(45 + yaw)
    for y, t, s, c in ((0, .3, 1, dark), (.3, .78, .999, mid), (.78, .88, .72, light), (.88, .96, .42, light)): p.data["blocks"].append((c, foot + rot @ Vector((0, tall * (y + t) / 2, 0)), Vector((w * s, tall * (t - y), w * s)), rot, False))
def crystals(name, colors, shine, tall, w, n, seed, spread=17):
    """The first shard is the tallest and carries the light, the others get shorter around it."""
    p = layer.piece(name); lights[name] = (w * .3, tall * .97, shine)
    for i in range(n): a = i * 360 / max(1, n - 1) + 40 * noise(seed, i); h = tall * ((.74, .4, .6, .34, .5)[i % 5] if i else 1); shard(p, turn(a) @ Vector((w * .75 if i else 0, 0, 0)), h, w * (.5 + .5 * h / tall), a, spread * (.7 + .7 * noise(seed, i, 1)) if i else 5, *colors)
violet, ice = ("CrystalLight", "Crystal", "CrystalDark"), ("Ice", "IceDark", "IceDark")
crystals("CrystalHuge", violet, "Violet", 38, 6.6, 6, 1, 24); crystals("CrystalBig", violet, "Violet", 23, 4.4, 5, 2, 24); crystals("CrystalSmall", violet, "Violet", 11, 2.4, 4, 3, 26); crystals("IceCrystal", ice, "Ice", 14, 2.4, 5, 4, 22); crystals("CrystalHang", violet, "Violet", 30, 5, 5, 5, 6)
LEAN = {n: turn(40 * noise(k, 0)) @ turn(0, 0, -5) @ turn(45 + 40 * noise(k, 0)) for n, k in (("CrystalHuge", 1), ("CrystalBig", 2), ("CrystalSmall", 3), ("IceCrystal", 4), ("CrystalHang", 5))}
def crystal(name, at, yaw, down=False):
    """down: hangs from a ceiling."""
    rot = turn(yaw, 0, 180 if down else 0); at = Vector(at) - rot @ Vector((0, 1.5, 0)); layer.place(name, at, rot=rot, group="Crystals"); size, tall, shine = lights[name]; lean = rot @ LEAN[name]
    glow((size, size, size), at + lean @ Vector((0, tall, 0)), shine, lean)
def room(tall, side, up=1):
    """Cubes with this many cubes of open water above them (up=-1: below), and beside that, so nothing grows into a wall."""
    s = rock.v > 0
    for a in (0, 2): s = np.logical_or.reduce([np.roll(s, d, a) for d in range(-side, side + 1)])
    return ~np.logical_or.reduce([np.roll(s, -d * up, 1) for d in range(4, tall + 1)])
near = (r < R(rock.y) - 3) & (rock.z < layer.camera - np.abs(rock.x) / 1.7) & (np.abs(rock.x) > 9); side = np.abs(rock.x) > 30; taken = [around(4, 90, F).lerp(around(39, 82, F), t) for t in (0, .33, .66, 1)] + [P + face @ Vector((0, -14, z)) for z in (0, 14, 28)]
def free(spots, gap): out = [s for s in spots if all((s - t).length > gap for t in taken)]; taken.extend(out); return out
for i, s in enumerate(free(rock.spots(12, 40, near & side & floor & room(7, 1), 5), 20)): crystal(("CrystalHuge", "CrystalBig")[i % 2], s, 360 * noise("c", i))
for i, s in enumerate(free(rock.spots(14, 34, near & side & (r > layer.clear + 11) & room(6, 1, -1), 8, below=True), 20)): crystal(("CrystalHang", "IceCrystal")[i % 2], s, 360 * noise("d", i), True)
for i, s in enumerate(free(rock.spots(30, 18, near & floor & room(4, 1), 11), 13)): n = ("CrystalSmall", "BoneChunk", "IceCrystal", "BoneChunk")[i % 4]; layer.place(n, s, 360 * noise("e", i), "WhaleFall") if n == "BoneChunk" else crystal(n, s, 360 * noise("e", i))
p = layer.piece("BoneWorms")                                                                          # soft pink plumes that only live on old bones
for i in range(6): a = i * 60; q = turn(a) @ Vector((1.4 + 2 * noise("w", i), 0, 0)); h = 3 + 3 * noise("w", i, 1); p.block("BoneDark", q + Vector((0, h / 2, 0)), (.9, h, .9), solid=False).block("Worm", q + Vector((0, h + .8, 0)), (2, 1.8, 2), yaw=a, solid=False)
low = rock.spots(4000, 0, floor & (np.abs(rock.y - F) < 14), 1)
for i, a in enumerate((-14, -2, 10, 25, 38, 52)): layer.place("BoneWorms", min(low, key=lambda q: (q - around(a, 62 + 8 * (i % 2), F)).length), 50 * i, "WhaleFall", tag="LayerSway")

# ---- an anchor from a ship that never came back, on a chain from far above. All parts with the same Together number must move as one
C = Vector((50, 0, -24)); foot = -206; p = layer.piece("ChainLink")
for x in (-3, 3): p.block("Iron", (x, 0, 0), (1.8, 11, 1.8), solid=False)
for y in (-6, 6): p.block("IronDark", (0, y, 0), (6, 1.8, 1.8), solid=False)
for i in range(16): layer.place("ChainLink", C + Vector((0, foot + 45 + 10.2 * i, 0)), 90 * (i % 2) + 20, "Anchor", tag="LayerHang", Together=100)
p = layer.piece("Anchor"); p.block("Iron", (0, 17, 0), (5, 34, 5), solid=False).block("IronDark", (0, 27, 0), (20, 4, 4), solid=False).block("Rust", (0, 1, 0), (9, 6, 6.6), solid=False).block("IronDark", (0, 40, 0), (9, 2.4, 2.6), solid=False)
for s in (-1, 1): p.block("IronDark", (s * 3.4, 36.4, 0), (2.4, 7, 2.6), solid=False).block("Iron", (s * 7.5, 2.6, 0), (12, 5, 5), roll=s * 24, solid=False).block("Iron", (s * 14.6, 8, 0), (5, 11, 5), roll=-s * 14, solid=False).block("IronDark", (s * 15.6, 13.6, 0), (9, 3, 7), roll=-s * 40, solid=False).block("Rust", (s * 10, 27, 0), (3, 5, 5), solid=False)
layer.place("Anchor", C + Vector((0, foot, 0)), rot=turn(20), group="Anchor", tag="LayerHang", Together=100)

# ---- a few anglers in the dark
p = layer.piece("AnglerFish"); q = lambda c, m, s, **t: p.block(c, m, s, solid=False, **t)              # looks toward -Z
q("Angler", (0, 0, 0), (8, 9, 10)); q("AnglerDark", (0, 1, 7), (5, 6, 6)); q("AnglerDark", (0, 1.4, 12), (1.6, 9, 5)); q("Ink", (0, -1.6, -4.6), (6.6, 3.4, 1.4)); q("Angler", (0, -4.6, -3.4), (8.6, 2.6, 7)); q("AnglerDark", (0, 6, 2), (1.4, 4, 6)); q("AnglerDark", (0, 7, -3), (1, 6, 1), pitch=30); q("AnglerDark", (0, 9.4, -7), (1, 1, 6), pitch=10)
for s in (-1, 1):
    q("AnglerDark", (s * 5, -1, 2), (3.4, 1.2, 4), yaw=s * 30); q("BoneLight", (s * 3.2, 2.2, -4.8), (1.8, 1.8, 1)); q("Ink", (s * 3.2, 2.2, -5.4), (.8, .9, .3))
    for x, y in ((.9, -.8), (2.6, -.8), (1.7, -2.6)): q("BoneLight", (s * x, y, -5.6), (1, 2, 1))
for i, (x, y, z, yaw) in enumerate(((-26, -48, -62, 242), (-46, -98, -24, 242), (24, -186, -66, 110), (-15, -230, -62, 245))):
    at, rot = Vector((x, y, z)), turn(yaw); more = dict(tag="LayerFloat", Together=i + 1); layer.place("AnglerFish", at, rot=rot, group="Anglers", **more); q = at + rot @ Vector((0, 8.4, -10.4)); glow((2, 2, 2), q, "Ice", rot, **more); glow((3.8, 3.8, 3.8), q, "Ice", rot, see=.75, **more)
