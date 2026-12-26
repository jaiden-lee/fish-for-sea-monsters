"""The Void, 3000 to 5000 m. The walls fall away and the sea turns into space: floating islands, black monoliths, stars and an eclipse. Read layer_kit.py first."""
layer = Layer("TheVoid", [
    ("Rock", "#50366F", "rock"), ("RockLight", "#69498C", "rock"), ("RockDark", "#33224E", "rock"), ("Ember", "#4C2A3E", "rock"), ("EmberLight", "#5C3448", "rock"), ("Deep", "#2C3A5E", "rock"), ("Dust", "#BC98E6", "faint"), ("DustDark", "#8E6CBE", "faint"),
    ("Mono", "#171026", "plain"), ("MonoLight", "#2C2144", "plain"), ("Gold", "#FFC94A", "plain"), ("Black", "#07040E", "plain"), ("Bone", "#F1E2CF", "studs"), ("BoneDark", "#C7B0A6", "studs"),
    ("Leaf", "#8FEBF2", "studs"), ("LeafDark", "#56BBDD", "studs"), ("LeafPink", "#E9A2F0", "studs"), ("Planet", "#B07BE0", "studs"), ("PlanetPink", "#E08CC8", "studs"), ("PlanetPale", "#F0CDE6", "studs"), ("Star", "#FFF3D6", "plain"), ("StarBlue", "#B9ECFF", "plain"),
    ("NebulaBlue", "#3A2360", "plain"), ("NebulaViolet", "#512C80", "plain"), ("NebulaPink", "#66349A", "plain"), ("NebulaCore", "#8046B8", "plain")], OUT)
H, R = layer.H, layer.radius; IVORY, GOLD, BLUE = "#FFF3D6", "#FFC94A", "#B9ECFF"

# ---- rock: a solid collar at the top and the bottom that breaks off into nothing
rock = Rock(layer, cell=4); x, y, z = rock.x, rock.y, rock.z; cx, cz = np.floor(x / 8) * 8 + 4, np.floor(z / 8) * 8 + 4; r, rc = np.hypot(x, z), np.hypot(cx, cz)
column = lambda seed: value_noise(cx, np.full_like(x, seed * 8.), cz, 8, seed); soft = lambda size, seed: value_noise(cx, np.full_like(x, seed * 90.), cz, size, seed)
upper = -40 - np.floor(2.5 * column(1) + 6 * soft(38, 2)) * 8; lower = -H + 32 + np.floor(2 * column(3) + 4 * soft(30, 4)) * 8                       # where the walls end, per column
rock.fill((rc > R(np.floor(y / 16) * 16) + 14 * (column(5) - .5)) & ((y > upper) | (y < lower)), "Rock")
rock.fill((y < -H + 28 + np.floor(2.4 * column(6)) * 4) & (rc > np.maximum(R(y), 76) + 7 * column(7)), "Rock"); rock.prune()
rock.paint(y > upper.min(), "Ember"); rock.paint((y > -130) & (column(8) > .62), "EmberLight"); rock.paint((y > -130) & (y < upper + 16), "Rock"); rock.paint((y < -240) & (y < lower - 12) & (y < -H + 34), "Deep")

# islands: (x, z, top, how wide, how deep). A negative depth is an island that stands on its head
ISLANDS = ((-62, -34, -84, 25, 44), (74, -46, -112, 26, 40), (-84, -64, -196, 34, 62), (60, -30, -262, 24, 42), (-30, -92, -262, 18, -34), (-60, -16, -292, 15, 24), (104, -44, -166, 11, 20), (22, -100, -86, 13, 24), (96, -84, -214, 18, 34),
           (56, 62, -138, 25, 44), (-66, 58, -176, 27, 48), (12, 94, -96, 17, 28), (-22, 88, -240, 24, 34), (78, 44, -262, 18, 26), (-96, 30, -108, 14, 22), (40, 100, -216, 15, -28))      # the last seven are behind the camera
isle = np.zeros_like(r, bool)
for n, (a, b, top, w, deep) in enumerate(ISLANDS):
    d = np.hypot(cx - a, (cz - b) / .85) / w + .35 * (column(20 + n) - .5); out = abs(deep) * np.clip(1 - d ** 1.6, 0, 1) * (.65 + .7 * column(30 + n)); up = np.where(d < .55, np.floor(1.7 * column(40 + n)) * 4, 0)
    m = (d < 1) & (r > layer.clear + 5) & ((y < top + up) & (y > top - 7 - out) if deep > 0 else (y > top) & (y < top + 7 + out)); rock.fill(m, "Rock"); isle |= m
rock.paint(isle & (column(9) > .6), "RockLight"); rock.paint(isle & (column(9) < .3), "RockDark"); rock.under("RockDark", 1); head = (np.abs(x + 30) < 26) & (np.abs(z + 92) < 26) & (y > -264) & (y < -210)
rock.top("DustDark", 1, ~head); rock.top("Dust", 1, ~head & (isle | (column(8) > .35))); rock.under("Dust", 1, head); rock.build("Wall")

# ---- the eclipse: a black disc with a broken ring. Off to one side, so the fish behind the hook isn't black on black
EX, EY, EZ, ER = 66, -178, -120, 42; p = layer.piece("Eclipse")
for i in range(-10, 11): w = math.sqrt(max(0, 10.6 ** 2 - i * i)); w = 2 * round(w) * 4; p.block("Black", (0, i * 4, 0), (w, 4, 4), solid=False)
layer.place("Eclipse", (EX, EY, EZ), 0, "Eclipse")
shine = lambda size, a, d, color, dz=0., **k: layer.native("Corona", size, Vector((EX, EY, EZ + dz)) + turn(0, 0, a) @ Vector((0, d, 0)), color, turn(0, 0, a), material="Neon", group="Eclipse", tag="LayerPulse", shadow=False, **k)
for i in range(40):
    a = i * 9; big = max(0, math.cos(math.radians(a - 40)));
    if i in (13, 14, 21, 27, 28, 35): shine((4, 2, 2), a + 3, ER + 9 + 5 * noise("off", i), GOLD); continue
    shine((7.6, 2.2 + 4.5 * big ** 3, 3), a, ER + 3 + 2 * big ** 3, IVORY, 1)
    if noise("ring", i) > .35: shine((5.4, 2 + 2 * noise("r2", i), 2), a, ER + 7 + 5 * big ** 3, GOLD)
for a, l in ((40, 40), (130, 20), (220, 26), (310, 22)): shine((2.4, l, 1), a, ER + 12 + l / 2, GOLD, -1); shine((1.2, l * .6, 1), a, ER + 12 + l * 1.35, IVORY, -1)

# ---- things. Each is made once and placed many times
def monolith(name, w, tall, seed, cut=None):
    """A black slab with thin gold lines. cut: it is broken there, and the top part floats a bit off."""
    p = layer.piece(name); parts = [(0, tall, Vector(), 0)] if cut is None else [(0, tall * cut, Vector(), 0), (tall * cut, tall, Vector((w * .35, w * .8, 0)), 9)]
    for lo, hi, off, tilt in parts:
        q = turn(0, 0, tilt); mid = Vector((0, (lo + hi) / 2, 0)) + off; put = lambda c, m, s: p.block(c, mid + q @ Vector(m), s, roll=tilt, solid=False); h = hi - lo
        put("Mono", (0, 0, 0), (w, h, w * .6)); f = w * .3 + .15
        for s in (-1, 1): put("Gold", (s * (w / 2 - .35), 0, f - .3), (.8, h + .1, .8))
        put("MonoLight", (0, 0, f - .1), (w * .62, h - 3, .3))
        for i in range(max(1, int(h // 13))): yy = -h / 2 + 7 + i * 13; s = 1 if noise(seed, i) > .5 else -1; put("Gold", (0, yy, f + .1), (w * .5, .6, .4)); put("Gold", (s * w * .25, yy + 3, f + .1), (.6, 6, .4)); put("Gold", (-s * w * .12, yy - 2.6, f + .1), (1.8, 1.8, .4))
monolith("MonolithTall", 13, 84, 1); monolith("MonolithBroken", 12, 66, 2, .6); monolith("MonolithSmall", 7, 30, 3)
def tree(name, tall, seed, light, dark):
    p = layer.piece(name); p.block("BoneDark", (0, tall * .3, 0), (2.4, tall * .6, 2.4), solid=False).block("Bone", (1.2, tall * .7, 0), (1.8, tall * .5, 1.8), roll=-10, solid=False).block("Bone", (-2.6, tall * .55, .4), (1.5, tall * .36, 1.5), roll=38, solid=False)
    for i, (a, b, c, s) in enumerate(((2.4, 1, 0, 8), (-5.4, .74, .6, 6), (5.6, .84, 2, 5), (0, 1.16, -1, 5))): p.block(dark if i % 2 else light, (a, tall * b, c), (s * 1.2, s * .5, s * 1.1), yaw=20 * noise(seed, i), solid=False)
tree("TreeBlue", 19, 1, "Leaf", "LeafDark"); tree("TreePink", 14, 2, "LeafPink", "Planet")
p = layer.piece("Sprout")
for i in range(5): a = i * 72; h = 3 + 3 * noise("sp", i); p.block("BoneDark", turn(a) @ Vector((1.6, h / 2, 0)), (.6, h, .6), solid=False).block("Leaf" if i % 2 else "LeafPink", turn(a) @ Vector((1.6, h + .6, 0)), (1.5, 1.5, 1.5), yaw=45, solid=False)
p = layer.piece("Step"); p.block("Dust", (0, 0, 0), (12, 2, 7), solid=False).block("RockLight", (0, -2, 0), (9, 2.4, 5), solid=False).block("RockDark", (.6, -4, 0), (5, 2, 3), solid=False)
p = layer.piece("Shard"); p.block("RockLight", (0, 0, 0), (6, 5, 5), yaw=20, roll=12, solid=False).block("Dust", (0, 2.6, 0), (5, 1.4, 4.4), yaw=20, roll=12, solid=False).block("RockDark", (.6, -3.4, 0), (3.4, 3, 3), yaw=40, solid=False)
p = layer.piece("Planet")
for i, c in zip(range(-3, 4), ("PlanetPink", "Planet", "PlanetPale", "Planet", "PlanetPink", "PlanetPale", "Planet")): w = 8 * round(math.sqrt(3.7 ** 2 - i * i)); n = max(8, w - 8); p.block(c, (0, 4 * i, 0), (w, 4, n), solid=False).block(c, (0, 4 * i, 0), (n, 4, w), solid=False)
p = layer.piece("PlanetRing")
for i in range(24):
    if i not in (5, 6, 15): p.block("Gold" if i % 3 else "Bone", turn(i * 15) @ Vector((24, 0, 0)), (3 + 3 * noise("pr", i), 1.2, 5.4), yaw=i * 15, solid=False)
p = layer.piece("StarField")
for i in range(26): s = .7 + .9 * noise("sf", i) ** 2; p.block("StarBlue" if i % 4 == 0 else "Star", (60 * (noise("sx", i) - .5), 60 * (noise("sy", i) - .5), 0), (s, s, .4), solid=False)

for name, q, tilt in (("MonolithTall", (-44, -190, -112), 4), ("MonolithBroken", (-104, -132, -96), -6), ("MonolithTall", (104, -330, -100), -5), ("MonolithBroken", (-8, -146, -122), 3), ("MonolithSmall", (-24, -96, -100), 10), ("MonolithSmall", (40, -306, -88), -9), ("MonolithSmall", (52, -150, -36), 7), ("MonolithTall", (28, -88, -124), 7)):
    layer.place(name, q, 0, "Monoliths", tag="LayerFloat", rot=turn(-math.degrees(math.atan2(q[0], 140)) * .6, 0, tilt))
layer.place("Planet", (-78, -134, -84), 0, "Planet", tag="LayerFloat", rot=turn(0, 0, 16)); layer.place("PlanetRing", (-78, -134, -84), 0, "Planet", tag="LayerSpin", rot=turn(0, 14, 16))
for i in range(12): t = i / 11; layer.place("Step", (-54 + 92 * t, -190 + 26 * t + 7 * math.sin(t * 6), -72 - 30 * t), 14 * math.sin(i * 1.7), "Steps", tag="LayerFloat")           # stairs from the big island to nowhere
for i in range(8): t = i / 7; layer.place("Step", (-38 + 68 * t, -172 + 34 * t + 3 * math.sin(t * 6), 76 + 8 * math.sin(t * 3)), 14 * math.sin(i * 1.7), "Steps", tag="LayerFloat")      # and between two islands behind the camera
for name, q, tilt in (("MonolithSmall", (32, -212, 112), -6), ("MonolithTall", (-34, -174, 122), 5), ("MonolithSmall", (-120, -150, 22), 8), ("MonolithBroken", (-122, -226, -22), -5), ("MonolithTall", (122, -214, 40), 5), ("MonolithSmall", (112, -178, -26), -8)): layer.place(name, q, 0, "Monoliths", tag="LayerFloat", rot=turn(math.degrees(math.atan2(-q[0], -q[2])), 0, tilt))
for i, q in enumerate(((-96, -176, 14), (98, -236, 8), (-104, -112, -8), (100, -152, 20))): layer.place("Shard", q, 0, "Islands", tag="LayerFloat", rot=turn(70 * i, 20, 15 * i - 20))
for i, (a, b, c) in enumerate(((-34, -112, -40), (44, -140, -60), (-40, -238, -42), (38, -226, -52), (-88, -250, -50), (84, -160, -40), (30, -60, -70), (-46, -60, -74), (-24, -300, -78), (84, -290, -56))): layer.place("Shard", (a, b, c), 0, "Islands", tag="LayerFloat", rot=turn(50 * i, 30 * noise("sh", i), 40 * noise("sh", i, 1) - 20))
ground = (r < 118) & (y < -40) & ((np.abs(x) > 14) | (z > 0)); used = []
for i, q in enumerate(rock.spots(15, 17, ground & ~head & (y > -300), 3) + rock.spots(6, 24, ground & (y < -300), 5)): layer.place(("TreeBlue", "TreePink")[i % 2], q, 360 * noise("t", i), "Things", tag="LayerSway"); used.append(q)
for i, q in enumerate(rock.spots(34, 9, ground & ~head, 8)):
    if all((q - u).length > 6 for u in used): layer.place("Sprout", q, 360 * noise("s", i), "Things", tag="LayerSway")
for i, q in enumerate(rock.spots(4, 9, head, 4, below=True)): layer.place(("TreePink", "Sprout")[i % 2], q, 0, "Things", tag="LayerHang", rot=turn(70 * i, 0, 180))
for i, q in enumerate(rock.spots(9, 24, (y > -90) & ~isle & (np.abs(z) > 30) & ((np.abs(x) > 14) | (z > 0)), 6, below=True)): layer.place(("TreeBlue", "TreePink")[i % 2], q, 0, "Things", tag="LayerHang", rot=turn(70 * i, 0, 180))      # trees that grow down from the collar

# ---- stars all around, and a band of nebula made of flat squares
for i, (a, b) in enumerate(((-110, -60), (-50, -40), (30, -60), (110, -80), (-120, -150), (-20, -210), (-100, -240), (-60, -310), (20, -290), (90, -280), (130, -190), (-30, -120))): layer.place("StarField", (a, b, -132 + (i % 3) * 2), 0, "Stars", rot=turn(0, 0, 90 * (i % 4)))
for i in range(56):
    a, b = 300 * noise("a", i) - 150, -H * (.08 + .86 * noise("b", i)); c = -128 + 70 * noise("c", i) ** 3; s = 1.2 + 1.8 * noise("d", i) ** 2
    if math.hypot(a - EX, b - EY) < ER + 14 or abs(a) < 9: continue
    layer.native("Star", (s, s, s), (a, b, c), (IVORY, BLUE, IVORY, GOLD)[i % 4], turn(0, 0, 45 * (i % 2)), material="Neon", group="Stars", tag="LayerPulse", shadow=False)
for n, seed in (("NebulaA", 3), ("NebulaB", 8)):                                                     # ragged clouds of flat squares, brighter in the middle, in colors close to the water
    p = layer.piece(n)
    for a in range(-8, 9):
        for b in range(-4, 5):
            k = 1 - math.hypot(a / 8.5, b / 4.6) + .9 * (float(value_noise(a, b, 0, 2.6, seed)) - .5)
            if k > .16: p.block(("NebulaBlue", "NebulaViolet", "NebulaPink", "NebulaCore")[min(3, int((k - .16) * 4.6))], (a * 6, b * 6, 0), (6, 6, .4), solid=False)
for i in range(11): t = i / 10; layer.place("NebulaB" if i % 2 else "NebulaA", (-150 + 300 * t, -276 + 190 * t + 40 * (noise("n", i) - .5), -137 - i), 0, "Stars", rot=turn(0, 0, 180 * (i % 3 == 1)))

sky = ("Star", "StarField", "NebulaA", "NebulaB")                  # the same sky on all four sides, a bit lower each time
own = [id(n) for n in layer.placed + layer.natives if n["name"] in sky]; layer.echo(180, lambda n: id(n) in own or n["name"][:4] == "Mono" and -101 < n["pos"].z < -30 or n["name"] == "Shard" and n["pos"].y < -130 and n["pos"].z < -30)
for by in (90, -90): layer.echo(by, lambda n: id(n) in own[::2] and abs(n["pos"].x) < 126, drop=16 if by > 0 else -12)

layer.shell(154, -154, 154)                # the edge of space

# ---- faces that nobody sees: the backs of flat things
layer.finish()
for n, p in layer.pieces.items():
    if n in ("Eclipse", "StarField", "NebulaA", "NebulaB") or n[:4] == "Mono": p["faces"] = [f for f in p["faces"] if (lambda v: v.z > .5 if n[:4] != "Mono" else v.z > -.5)((f[0][1] - f[0][0]).cross(f[0][3] - f[0][0]).normalized())]
