"""Coral Reef, 0 to 50 m. Sunny, friendly and full of color: sand shelves, big corals and light from above. Read layer_kit.py first."""
layer = Layer("CoralReef", [
    ("Rock", "#4C80AB", "rock"), ("RockLight", "#6FA3C6", "rock"), ("RockDark", "#35648F", "rock"), ("Sand", "#FFE0A0", "faint"), ("SandDark", "#E8BC74", "faint"), ("Moss", "#4CC79A", "studs"),
    ("Pink", "#FF7FB0", "studs"), ("PinkDark", "#D9558F", "studs"), ("Purple", "#A77BE0", "studs"), ("PurpleDark", "#7E55BE", "studs"), ("Orange", "#FF9F4A", "studs"), ("OrangeDark", "#DB7A2C", "studs"),
    ("Yellow", "#FFD65A", "studs"), ("Teal", "#2FD3B5", "studs"), ("TealDark", "#17A590", "studs"), ("White", "#FFF6E9", "plain"), ("Ink", "#14183A", "plain"), ("Magenta", "#D945B8", "studs")], OUT)
H, R = layer.H, layer.radius

# ---- rock: a round cave with wide sand shelves on both sides, and one big arch at the back
rock = Rock(layer, cell=4); r = np.hypot(rock.x, rock.z); side = np.abs(rock.x) / np.maximum(r, 1); left = rock.x < 0
rock.fill(r > R(rock.y) + 16 * (rock.noise(26) - .5), "Rock")
for y0, thick, out, who, seed in ((-34, 8, 30, left, 1), (-62, 10, 44, ~left, 2), (-88, 10, 46, left, 3), (-112, 12, 34, ~left, 4), (-128, 12, 40, left, 5)):      # shelves
    edge = R(rock.y) - out * (.35 + .65 * side) + 12 * (rock.noise(18, seed) - .5); rock.fill((rock.y < y0) & (rock.y > y0 - thick - 10 * rock.noise(14, seed + 9)) & (r > np.maximum(edge, layer.clear + 6)) & who, "Rock")
arch = np.hypot(rock.x / 1.25, rock.y + 104); rock.fill((arch > 40) & (arch < 56) & (rock.y > -110) & (np.abs(rock.z + 74) < 9), "Rock")
arch = np.hypot((rock.x + 52) / .8, rock.y + 40); rock.fill((arch > 13) & (arch < 22) & (np.abs(rock.z + 70) < 9), "Rock")            # a small one, off to the side
arch = np.hypot((rock.x - 34) / .9, rock.y + 66); rock.fill((arch > 15) & (arch < 25) & (np.abs(rock.z - 72) < 9), "Rock")            # and one behind the camera
rock.prune()
rock.paint(rock.noise(20, 5) > .62, "RockLight"); rock.paint(rock.noise(24, 6) < .33, "RockDark")
rock.under("RockDark", 2); rock.top("SandDark", 2); rock.top("Sand"); rock.top("Moss", 1, rock.noise(16, 8) > .68)
band = np.abs((rock.y + 6 * rock.noise(40, 12)) % 34 - 17) < 3; rock.paint(band & (r > R(rock.y) - 6), "RockLight")            # layers of stone
rock.build("Wall")

# ---- things that grow. Each is made once and placed many times
def branches(name, light, dark, seed, tall=16):
    p = layer.piece(name); p.block(dark, (0, tall * .22, 0), (3, tall * .44, 3), solid=False)
    for i in range(5):
        a = i * 72 + 20 * noise(seed, i); h = tall * (.45 + .4 * noise(seed, i, 1)); d = turn(a) @ Vector((3.2 + 2 * noise(seed, i, 2), 0, 0)); p.block(dark, d * .5 + Vector((0, tall * .3, 0)), (d.length + 2, 2, 2), yaw=a, solid=False)
        p.block(light, d + Vector((0, tall * .3 + h / 2, 0)), (2.4, h, 2.4), yaw=a, solid=False).block(light, d + turn(a) @ Vector((1.8, 0, 0)) + Vector((0, tall * .3 + h * .6, 0)), (2, h * .4, 2), yaw=a, solid=False)
branches("CoralPink", "Pink", "PinkDark", 1); branches("CoralPurple", "Purple", "PurpleDark", 2, 20); branches("CoralOrange", "Orange", "OrangeDark", 3, 13)
p = layer.piece("TableCoral")
p.block("PinkDark", (0, 5, 0), (3, 10, 3), solid=False)
for y, w in ((8, 13), (11.5, 19), (14.5, 12)): p.block("Pink", (0, y, 0), (w, 2, w * .7), yaw=y * 9, solid=False).block("Pink", (0, y, 0), (w * .7, 2, w), yaw=y * 9, solid=False)
p = layer.piece("TubeSponge")
for x, z, h in ((0, 0, 12), (3.4, 1, 8), (-3, 1.6, 9.5), (.6, -3.2, 6.5)): p.block("Yellow", (x, h / 2, z), (3, h, 3), solid=False).block("Ink", (x, h + .02, z), (1.7, .3, 1.7), solid=False)
p = layer.piece("BrainCoral"); p.block("TealDark", (0, 1.5, 0), (9, 3, 9), solid=False).block("Teal", (0, 4, 0), (7.4, 3, 7.4), solid=False).block("Teal", (0, 6, 0), (4.4, 1.6, 4.4), solid=False)
p = layer.piece("SeaGrass")
for i in range(9): h = 4 + 5 * noise("g", i); p.block("Teal" if i % 2 else "TealDark", (5 * noise("gx", i) - 2.5, h / 2, 5 * noise("gz", i) - 2.5), (1.3, h, .6), yaw=i * 40, roll=10 * noise("gr", i) - 5, solid=False)
p = layer.piece("SeaFan")
for i in range(7): a = -54 + i * 18; p.block("Magenta", turn(0, 0, a) @ Vector((0, 8, 0)), (1.4, 14 - abs(i - 3), .8), roll=a, solid=False)
for y in (6, 10): p.block("Magenta", (0, y, 0), (y * 1.3, 1, .7), solid=False)
p = layer.piece("Starfish")
for i in range(5): a = i * 72; p.block("Orange", turn(a) @ Vector((1.8, .5, 0)), (3.4, 1, 1.5), yaw=a, solid=False)
p = layer.piece("Shell"); p.block("White", (0, .8, 0), (4, 1.4, 3), solid=False).block("Pink", (0, 1.9, -.6), (3.4, 1, 1.8), roll=0, pitch=-14, solid=False)
p = layer.piece("TinyFish")                 # looks toward -Z
p.block("Yellow", (0, 0, 0), (1, 1.8, 3), solid=False).block("Orange", (0, 0, 2), (.6, 2, 1.2), solid=False).block("White", (0, -.5, -.3), (1.1, .7, 1.8), solid=False).block("Ink", (0, .35, -1), (1.12, .5, .5), solid=False)

p = layer.piece("Anemone")
for i in range(12): a = i * 30; w = 2.6 if i % 2 else 1.2; p.block("PinkDark" if i % 3 else "Yellow", turn(a) @ Vector((w, 3.4, 0)), (1, 5.4 - w * .6, 1), yaw=a, roll=-14 * w / 2.6, solid=False)
p.block("Purple", (0, .8, 0), (6.4, 1.6, 6.4), solid=False)
p = layer.piece("GiantCoral")               # the biggest one, for the sides near the camera
p.block("PinkDark", (0, 8, 0), (6, 16, 6), solid=False)
for i in range(7):
    a = i * 51 + 14; q = turn(a) @ Vector((6 + 4 * noise("G", i), 0, 0)); h = 14 + 10 * noise("Gh", i); y = 11 + 7 * noise("Gy", i)
    p.block("PinkDark", q * .5 + Vector((0, y, 0)), (q.length, 3.4, 3.4), yaw=a, solid=False).block("Pink", q + Vector((0, y + h / 2 - 1.7, 0)), (4, h, 4), yaw=a, solid=False)
    p.block("Pink", q * 1.45 + Vector((0, y + h * .45, 0)), (5, 3, 3), yaw=a, solid=False).block("Pink", q * 1.65 + Vector((0, y + h * .45 + 4, 0)), (3, 7, 3), yaw=a, solid=False)
p = layer.piece("WallCoral")                # grows out of the back wall, toward +Z
for x, y, w in ((0, 0, 9), (5, 4.5, 6), (-5, 3.5, 7), (1, -4.5, 5)): p.block("Orange", (x, y, 2.5), (w, 1.6, 6), solid=False).block("OrangeDark", (x, y - 1.2, 1.5), (w * .7, 1, 4), solid=False)

big = ["CoralPink", "TableCoral", "CoralPurple", "CoralOrange", "TubeSponge", "SeaFan"]; small = ["BrainCoral", "SeaGrass", "Starfish", "Anemone", "SeaGrass", "Shell"]
near = r < R(rock.y) + 6; used = []
for i, q in enumerate(rock.spots(4, 60, near & (np.abs(rock.x) > 52) & (rock.z > -46) & (rock.z < 6), 21) + rock.spots(3, 50, near & (r > 62) & (rock.z > 34), 22)): layer.place("GiantCoral", q, 90 * i, "Corals"); used.append(q)
def free(points, gap): return [q for q in points if all((q - u).length > gap for u in used)]
for i, q in enumerate(free(rock.spots(62, 11, near & (np.abs(rock.x) > 15) & (r > layer.clear + 9), 4), 15)): layer.place(big[i % len(big)], q, 360 * noise("yaw", i) if i % 6 != 5 else 20 * noise("yaw", i) - 10, "Corals", tag="LayerSway" if i % 6 == 5 else None)
for i, q in enumerate(rock.spots(100, 6, near, 9)): n = small[i % len(small)]; layer.place(n, q, 360 * noise("syaw", i), "Corals", tag="LayerSway" if n in ("SeaGrass", "Anemone") else None)
face = np.zeros_like(near); face[:, :, :-1] = (rock.v[:, :, :-1] > 0) & (rock.v[:, :, 1:] == 0); cells = np.argwhere(face & (rock.z < -60) & (np.abs(rock.x) < 70) & (rock.y > -110)); np.random.default_rng(5).shuffle(cells); walls = []
for a in cells:
    q = Vector((rock.x[tuple(a)], rock.y[tuple(a)], rock.z[tuple(a)] + 2))
    if len(walls) < 12 and all((q - w).length > 20 for w in walls): walls.append(q); layer.place("WallCoral", q, 0, "Corals")
face[:] = False; face[:, :, 1:] = (rock.v[:, :, 1:] > 0) & (rock.v[:, :, :-1] == 0); cells = np.argwhere(face & (rock.z > 60) & (np.abs(rock.x) < 70) & (rock.y > -110)); np.random.default_rng(6).shuffle(cells); walls = []
for a in cells:
    q = Vector((rock.x[tuple(a)], rock.y[tuple(a)], rock.z[tuple(a)] - 2))
    if len(walls) < 9 and all((q - w).length > 24 for w in walls): walls.append(q); layer.place("WallCoral", q, 180, "Corals")

# ---- light and life
for i, (x, z, w, lean) in enumerate(((-58, -48, 12, 9), (-26, -72, 8, 6), (20, -78, 14, -4), (52, -58, 9, -8), (72, -30, 7, -11))): layer.native("Ray", (w, 120, 1), (x, -52, z), "#FFFFFF", turn(0, 0, lean), material="Neon", transparency=.93, group="Light", tag="LayerRay", shadow=False)
for s, (x, y, z, n) in enumerate(((-62, -22, -20, 9), (58, -44, -34, 11), (-52, -74, -44, 10), (50, -96, -26, 8))):                # schools
    for i in range(n): layer.place("TinyFish", (x + 14 * (noise(s, i) - .5), y + 7 * (noise(s, i, 1) - .5), z + 10 * (noise(s, i, 2) - .5)), 90 if s % 2 else -90, "Life", tag="LayerFish", School=s + 1)
layer.echo(180, lambda n: n["tag"] == "LayerRay" or n["attributes"].get("School") in (1, 2, 3))
