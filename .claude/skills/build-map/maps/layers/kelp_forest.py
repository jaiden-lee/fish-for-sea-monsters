"""Kelp Forest, 50 to 150 m. A jade cathedral: kelp trunks as tall as the layer, mossy ledges and one giant grown archway at the back. Read layer_kit.py first."""
layer = Layer("KelpForest", [
    ("Rock", "#2A7383", "rock"), ("RockLight", "#3C919A", "rock"), ("RockDark", "#1B4F63", "rock"), ("Moss", "#1FA67C", "studs"), ("MossLight", "#5CC94F", "studs"), ("MossDark", "#14765F", "studs"),
    ("Bark", "#6E7A2C", "studs"), ("BarkLight", "#97A03A", "studs"), ("BarkDark", "#46572A", "studs"), ("Window", "#7FE0A4", "faint"),
    ("Trunk", "#A9A72F", "studs"), ("TrunkDark", "#7B8427", "studs"), ("Leaf", "#5FC83B", "studs"), ("LeafLight", "#A5E03C", "studs"), ("LeafDark", "#1F934C", "studs"), ("Vine", "#37B34F", "studs"),
    ("Bulb", "#FFB52E", "plain"), ("BulbLight", "#FFE08A", "plain"), ("Violet", "#8E6BE0", "studs"), ("VioletLight", "#C9A6FF", "plain"), ("Cream", "#FFF1CF", "plain"), ("Blue", "#2F86E8", "plain"), ("Ink", "#14183A", "plain")], OUT)
H, R = layer.H, layer.radius

# ---- rock: a tall well with stepped ledges, thick at the wall and thin at the edge
rock = Rock(layer, cell=4); X, Y, Z = rock.x, rock.y, rock.z; r = np.hypot(X, Z); way = np.degrees(np.arctan2(X, -Z)); calm = np.clip(np.minimum(-Y, Y + H) / 26, .15, 1); wall = R(Y) + 20 * calm * (rock.noise(34, 0, (1, 2.6, 1)) - .5)       # way: 0 is the back, -90 the left
rock.fill(r > wall, "Rock")
def ledge(at, span, y, out, rise=12, thick=26, seed=1):
    t = np.clip(1 - np.abs((way - at + 180) % 360 - 180) / span, 0, 1); far = out * np.minimum(1, t * 2.2) ** .7 + 9 * (rock.noise(26, seed) - .5) * (t > 0); d = np.clip((wall - r) / np.maximum(far, .1), 0, 9)
    rock.fill((d < 1) & (t > 0) & (r > layer.clear + 5) & (Y < y + rise * (1 - d * 1.15)) & (Y > y - 5 - thick * (1 - d) ** 1.4 * (.6 + .8 * rock.noise(20, seed + 50))), "Rock")
for i, l in enumerate(((-72, 46, -42, 34), (62, 40, -68, 46), (-66, 42, -100, 50), (78, 44, -126, 52), (-82, 50, -156, 52), (56, 40, -172, 40), (-30, 34, -184, 34), (18, 40, -190, 30),
                       (150, 44, -56, 40), (-160, 46, -86, 44), (168, 44, -132, 46), (-140, 36, -176, 38), (140, 40, -186, 36))): ledge(*l, seed=i + 1)
rock.paint(rock.noise(36, 5) > .6, "RockLight"); rock.paint(rock.noise(38, 6) < .36, "RockDark")

# ---- landmark: two giant trunks that grow together in a pointed arch, with a smaller one behind it
def ogive(z, foot, apex, half, thick, deep, a, b):
    t = np.clip((Y + H) / (apex + H), 0, 1); mid = half * (1 - t ** 2.3); th = thick * (1 + 1.1 * (1 - t) ** 5); x = np.abs(X)
    body = (((x - mid) / (th * (1 + .5 * t))) ** 2 + ((Z - z) / deep) ** 2 < 1) & (Y < apex + thick); rock.fill(body, a); rock.paint(body & (np.sin(Y / 9 + (X * np.sign(X) - mid) / 3.4 + X * .02) > .45), b); return (x < mid) & (Y < apex)
inside = np.abs(X) < 34 * (1 - np.clip((Y + H) / 128, 0, 1) ** 2.3); rock.carve(inside & (Z < -84) & (r < 128) & (Y > -178)); rock.paint(inside & (Z < -100) & (r > 124) & (Y < -92), "Window")
ogive(-108, -H, -84, 27, 6, 6, "BarkDark", "Bark"); ogive(-80, -H, -50, 45, 9, 9, "Bark", "BarkLight")
rock.fill((np.abs(X) < 9 + (Y + 50) ** 2 / 90) & (Y > -54) & (Y < -18) & (np.abs(Z + 82) < 9), "Bark")
crown = sum(np.maximum(0, 1 - ((X - x) / w) ** 2 - ((Y - y) / 11) ** 2 - ((Z + 82) / 20) ** 2) for x, y, w in ((-40, -26, 24), (0, -13, 34), (42, -22, 26), (-20, -18, 26), (22, -34, 20), (-16, -38, 16)))
side = np.clip(1 - np.abs(Y + 14 + 12 * rock.noise(40, 12)) / (16 * rock.noise(20, 13) + 2), 0, 1) * (np.abs(way) > 38) * np.clip((r - wall + 34 * rock.noise(24, 14)) / 8, 0, 1)      # leaf clouds along the top of the walls
crown = np.maximum(crown, side); rock.fill((crown > .1 + .3 * rock.noise(9, 3)) & (r > layer.clear + 6), "LeafDark"); rock.paint((rock.v == layer.index["LeafDark"] + 1) & (rock.noise(10, 15) > .52), "Leaf")
rock.prune(); 
stone = np.isin(rock.v, [layer.index[n] + 1 for n in ("Rock", "RockLight", "RockDark")]); leafy = np.isin(rock.v, [layer.index[n] + 1 for n in ("LeafDark", "Leaf")])
rock.under("RockDark", 2, stone); rock.top("MossDark", 2, stone); rock.top("Moss", 1, stone); rock.top("MossLight", 1, stone & (rock.noise(26, 8) > .56)); rock.top("Leaf", 1, leafy); rock.top("LeafLight", 1, leafy & (rock.noise(12, 4) > .5))
rock.build("Wall")
def ground(x, z, top=0):
    """Height of the first rock under top, at x, z."""
    i, k = int(x // rock.c) + rock.nx, int(z // rock.c) + rock.nz0; ys = [j for j in range(rock.ny) if rock.v[i, j, k] and (j + 1) * rock.c - H <= top and (j + 1 == rock.ny or not rock.v[i, j + 1, k])]
    return (max(ys) + 1) * rock.c - H if ys else None

# ---- things that grow. Each is made once and placed many times
def blade(p, at, yaw, up, long, wide, a, b):
    m = turn(yaw, 0, up); at = Vector(at); p.block(a, at + m @ Vector((long * .3, 0, 0)), (long * .6, 1, wide), yaw=yaw, roll=up, solid=False); m2 = turn(yaw, 0, up - 22); q = at + m @ Vector((long * .58, 0, 0))
    p.block(b, q + m2 @ Vector((long * .22, 0, 0)), (long * .46, .9, wide * .62), yaw=yaw, roll=up - 22, solid=False)
def kelp(name, tall, thick, seed, leaf=12, bend=5, step=8):
    p = layer.piece(name); n = round(tall / 16); at = lambda y: Vector((bend * math.sin(y / 27 + seed) - bend * math.sin(seed), y, bend * .7 * math.sin(y / 34 + 2 * seed) - bend * .7 * math.sin(2 * seed)))
    for i in range(n):
        a, b = at(i * tall / n), at((i + 1) * tall / n); d = b - a; w = thick * (1 - .45 * i / n); p.block("Trunk", (a + b) / 2, (w, d.length + 1, w), roll=-math.degrees(math.asin(d.x / d.length)), pitch=math.degrees(math.asin(d.z / d.length)), solid=False).block("TrunkDark", b, (w + .8, 1.8, w + .8), yaw=8, solid=False)
    for j in range(int(tall * .82 / step)):
        y = tall * .16 + j * step; yaw = 137 * j + 40 * noise(seed, j); s = .8 + .4 * noise(seed, j, 1); q = at(y) + turn(yaw) @ Vector((thick * .3, 0, 0)); c = ("Leaf", "LeafLight") if j % 3 else ("LeafDark", "Leaf"); blade(p, q, yaw, 30 + 14 * noise(seed, j, 2), leaf * s, min(8, leaf * .5), *c)
        if j % 3 == 0: p.block("Bulb", at(y - 2) + turn(yaw + 90) @ Vector((thick * .3 + 1.3, 0, 0)), (2.2, 2.8, 2.2), yaw=yaw, solid=False)
    for j in range(5): blade(p, at(tall - 1), j * 72 + 30, 48 - 14 * (j % 2), leaf * 1.1, min(8, leaf * .5), "Leaf", "LeafLight")
kelp("KelpGiant", 124, 6, 1, 18, 6, 11.5); kelp("KelpTall", 112, 4.6, 2, 16, 5, 10); kelp("KelpMid", 64, 3.6, 3, 12, 4, 8.5); kelp("KelpYoung", 30, 2.6, 4, 8, 2, 5)
def vine(name, long, seed):
    p = layer.piece(name)
    for i in range(int(long / 7)): p.block("Vine" if i % 2 else "LeafDark", (1.2 * math.sin(i * 1.3 + seed), -3.5 - 7 * i, .6 * math.cos(i + seed)), (2.2, 7.2, 1.4), yaw=20 * i, solid=False).block("LeafLight" if i % 3 == 0 else "Leaf", (1.2 * math.sin(i * 1.3 + seed) + (1.7 if i % 2 else -1.7), -4.4 - 7 * i, .8), (3, 3.4, 1), yaw=20 * i, solid=False)
vine("VineLong", 40, 1); vine("VineShort", 20, 2)
p = layer.piece("Plate")                    # flat round plants, like tables
for x, y, z, w in ((0, 6, 0, 17), (-5, 11, -2, 12), (5, 15, 1, 9)): p.block("TrunkDark", (x * .7, y / 2, z), (1.8, y, 1.8), solid=False).block("LeafLight", (x, y, z), (w, 1.4, w * .62), yaw=y * 7, solid=False).block("Leaf", (x, y - .1, z), (w * .62, 1.3, w), yaw=y * 7, solid=False)
p = layer.piece("Tuft")
for i in range(9): h = 5 + 8 * noise("t", i); p.block(("Leaf", "LeafDark", "LeafLight")[i % 3], (7 * noise("tx", i) - 3.5, h / 2, 6 * noise("tz", i) - 3), (1.6, h, .8), yaw=i * 40, roll=16 * noise("tr", i) - 8, solid=False)
p = layer.piece("Fingers")                  # stubby tube plants
for i in range(7): h = 4 + 9 * noise("f", i); x, z = 9 * noise("fx", i) - 4.5, 6 * noise("fz", i) - 3; p.block("Moss", (x, h / 2, z), (2.2, h, 2.2), solid=False).block("Window", (x, h + .5, z), (1.6, 1, 1.6), solid=False)
p = layer.piece("Anemone"); p.block("Violet", (0, 1.8, 0), (5, 3.6, 5), solid=False)
for i in range(8): p.block("VioletLight", turn(i * 45) @ Vector((2.4, 4.6, 0)), (1.1, 4, 1.1), yaw=i * 45, roll=-24, solid=False)
p = layer.piece("Boulder"); p.block("RockLight", (0, 3, 0), (11, 7, 9), solid=False).block("Rock", (6, 2, 2), (7, 5, 7), yaw=20, solid=False).block("Moss", (0, 7, 0), (9, 1.6, 7.4), solid=False)
p = layer.piece("FloatBulb"); p.block("Bulb", (0, 0, 0), (4, 5, 4), solid=False).block("BulbLight", (0, .4, 0), (4.3, 1.6, 4.3), solid=False).block("LeafDark", (0, 3, 0), (2.4, 1.4, 2.4), solid=False).block("Vine", (.3, -5, 0), (.8, 6, .8), roll=6, solid=False).block("Leaf", (1.4, -6, 0), (2.6, 1.6, .7), roll=30, solid=False)
for name, a, b in (("GoldFish", "Bulb", "Cream"), ("BlueFish", "Blue", "BulbLight")):         # looks toward -Z
    p = layer.piece(name); p.block(a, (0, 0, 0), (1.1, 2.2, 3.4), solid=False).block(b, (0, 0, 2.3), (.7, 2.4, 1.4), solid=False).block(b, (0, 0, .2), (1.2, 2.3, .7), solid=False).block("Ink", (0, .4, -1.1), (1.2, .6, .6), solid=False)

def stand(piece, x, z, top=0, **k):
    y = ground(x, z, top); sizes = (("KelpGiant", 124), ("KelpTall", 112), ("KelpMid", 64), ("KelpYoung", 30))
    while y is not None and piece != "KelpYoung" and y + dict(sizes)[piece] + 12 > 0: piece = sizes[[n for n, _ in sizes].index(piece) + 1][0]      # a smaller one, or it grows through the floor of the Coral Reef
    if y is not None: layer.place(piece, (x, y - 1, z), 360 * noise(piece, x, z), "Kelp", tag="LayerSway", **k)
for a in (("KelpGiant", -62, -34, -140), ("KelpGiant", 66, -44, -110), ("KelpTall", -74, -52, -90), ("KelpTall", 58, -66, -140), ("KelpTall", 78, -30, -100), ("KelpTall", -72, -14, -90), ("KelpGiant", 64, -24, -110),
          ("KelpMid", -80, -42, -60), ("KelpMid", 74, -58, -40), ("KelpMid", -52, -46, -140), ("KelpMid", 86, -46, -50), ("KelpTall", -88, -26, -20), ("KelpMid", 68, -52, -168), ("KelpYoung", 54, -50, -168), ("KelpYoung", -58, -54, -160), ("KelpMid", -66, -66, -80)): stand(*a)
for i, a in enumerate((104, 128, 146, 163, 180, -164, -148, -130, -108)):                                # tall kelp behind the camera, on ledges at different heights
    q = turn(-a) @ Vector((0, 0, -76 - 8 * noise("far", i))); stand(("KelpTall", "KelpMid", "KelpGiant")[i % 3], q.x, q.z, (-50, -80, -126)[i % 3])
near = (r < wall + 6) & ((np.abs(X) > 18) | (Z > 0)) & np.isin(rock.v, [layer.index[n] + 1 for n in ("Moss", "MossLight")]); small = ["Tuft", "Fingers", "KelpYoung", "Tuft", "Plate", "Anemone", "Tuft", "Boulder", "Fingers"]
for i, q in enumerate(rock.spots(36, 11, near, 4)): n = small[i % 9]; layer.place(n, q - Vector((0, .5, 0)), 360 * noise("yaw", i), "Plants", tag=None if n in ("Boulder", "Fingers") else "LayerSway")
for i, q in enumerate(rock.spots(22, 12, (r < wall + 2) & (Y < -8) & (Y > -H + 48) & ((np.abs(X) > 14) | (Z > 0)), 7, below=True)): layer.place("VineLong" if i % 3 == 0 else "VineShort", q + Vector((0, 1, 0)), 40 * noise("v", i) - 20, "Vines", tag="LayerHang")

# ---- light and life
for i, (x, z, w, lean) in enumerate(((-64, -50, 11, 8), (-34, -64, 8, 5), (30, -64, 9, -5), (56, -52, 12, -8))):          # two lengths on top of each other, so a ray fades out
    for long in (85, 135): layer.native("Ray", (w * (1.3 - long / 350), long, 1), Vector((x, 0, z + long / 100)) + turn(0, 0, lean) @ Vector((0, -long / 2, 0)), "#D9FFB8", turn(0, 0, lean), material="Neon", transparency=.96, group="Light", tag="LayerRay", shadow=False)
for s, (x, y, z, n) in enumerate(((-50, -30, -36, 8), (52, -52, -34, 8), (-40, -128, -46, 8), (46, -112, -40, 8))):
    for i in range(n): layer.place("BlueFish" if s in (1, 2) else "GoldFish", (x + 15 * (noise(s, i) - .5), y + 8 * (noise(s, i, 1) - .5), z + 10 * (noise(s, i, 2) - .5)), 90 if s % 2 else -90, "Life", tag="LayerFish", School=s + 1)
for i, (x, y, z) in enumerate(((-46, -58, -28), (50, -88, -26), (-30, -90, -56), (34, -34, -58), (-48, -142, -24), (40, -150, -48), (-56, -12, -40))): layer.place("FloatBulb", (x, y, z), 70 * i, "Life", tag="LayerFloat")
layer.echo(180, lambda n: n["tag"] == "LayerRay" or n["attributes"].get("School") in (1, 3) or n["piece" if "piece" in n else "name"] == "FloatBulb")
