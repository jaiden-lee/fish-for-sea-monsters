"""Midnight Zone, 400 to 800 m. The last blue light is gone and living light takes over: one colossal jellyfish, small ones around it, and glowing gardens on violet ledges."""
layer = Layer("MidnightZone", [
    ("Rock", "#5651BC", "rock"), ("RockLight", "#6E68D2", "rock"), ("RockDark", "#3F3C96", "rock"), ("Far", "#2B2F80", "rock"), ("Top", "#8E80EE", "studs"), ("Moss", "#35A9BE", "studs"), ("MossDark", "#2A7FA6", "studs"),
    ("Pink", "#FF7ACB", "studs"), ("PinkDark", "#D24FB4", "studs"), ("PinkLight", "#FFB3E4", "faint"), ("Violet", "#A565F0", "studs"), ("VioletDark", "#7440C4", "studs"), ("Cyan", "#4FDCFF", "studs"), ("CyanDark", "#2A9BD8", "studs"),
    ("Mint", "#7DFFCF", "studs"), ("MintDark", "#35C7A4", "studs"), ("Stem", "#D8CCFF", "faint"), ("StemDark", "#A596E0", "faint"), ("Cream", "#FFF3BE", "plain"), ("Ink", "#1B1750", "plain")], OUT)
H, R = layer.H, layer.radius; GLOW = dict(Pink="#FF9BDC", Cyan="#86F0FF", Mint="#B4FFE0", Cream="#FFE79A", Violet="#C79BFF")
def glow(size, pos, color, rot=None, tag="LayerPulse", see=0., **more): layer.native("Glow", size, pos, GLOW[color], rot, material="Neon", transparency=see, group="Glow", tag=tag, shadow=False, **more)
def path(p, points, wide, colors, thick=None):
    """Blocks along a line of points that get thinner. colors run from the first point to the last."""
    n = len(points) - 1
    for i, (a, b) in enumerate(zip(points, points[1:])):
        d = b - a; w = wide[0] + (wide[1] - wide[0]) * i / max(1, n - 1); m = Vector((0, 1, 0)).rotation_difference(d).to_matrix(); p.data["blocks"].append((colors[min(len(colors) - 1, i * len(colors) // n)], (a + b) / 2, Vector((w, d.length + w * .55, thick * w if thick else w)), m, False))

# ---- rock: terraces that step down toward the line, left and right in turn, in front of a dark wall
rock = Rock(layer, cell=4); r = np.hypot(rock.x, rock.z); ang = np.degrees(np.arctan2(rock.x, -rock.z))              # 0 is the back, -90 the left, 90 the right
calm = np.clip(np.minimum(-rock.y, H + rock.y) / H / .1 - .35, .15, 1)                                # rock stays close to its plain shape near the openings, so the layers fit
soft = np.clip((rock.z - layer.camera) / 24, 0, 1); lumps = rock.noise(32, 0, (1, 2.4, 1)) * (1 - soft) + rock.noise(56, 0, (1, 2.4, 1)) * soft      # calmer walls at the front, for fewer triangles
rock.fill(r > R(rock.y) + 6 * calm + 30 * calm * (lumps - .5), "Rock")
def ledge(y0, a0, spread, out, seed, thick=7):
    d = ((ang - a0 + 180) % 360 - 180) / spread; inside = np.abs(d) < 1; edge = np.maximum(R(y0) - out * np.sqrt(np.clip(1 - d * d, 0, 1)) + 14 * (value_noise(rock.x, rock.x * 0, rock.z, 17, seed) - .5), layer.clear + 5); deep = r - edge
    rock.fill(inside & (deep > 0) & (rock.y < y0 + 4 * np.clip(deep // 11, 0, 3)) & (rock.y > y0 - thick - deep * .42 - 9 * (value_noise(rock.x, rock.x * 0, rock.z, 9, seed + 50) - .5)), "Rock")
for i, (y0, a0, spread, out) in enumerate(((-30, 88, 46, 44), (-58, -92, 44, 60), (-96, 82, 50, 62), (-128, -80, 40, 62), (-150, 30, 34, 26), (-166, 98, 40, 66), (-194, -96, 52, 66), (-214, 58, 48, 44), (-228, -28, 60, 30), (-232, 110, 50, 60),
                                              (-48, 172, 44, 50), (-92, -158, 42, 56), (-136, 160, 44, 58), (-178, -164, 46, 58), (-222, 176, 50, 50))): ledge(y0, a0, spread, out, i + 1)
def tidy(rock):
    """Rounds off single cubes and takes away loose ones."""
    for _ in range(2):
        n = np.pad((rock.v > 0).astype(int), 1, mode="edge")
        for a in range(3): n = sum(np.take(n, np.arange(1, n.shape[a] - 1) + d, a) for d in (-1, 0, 1))
        rock.fill((n > 14) & (rock.v == 0) & (r > layer.clear + 5), "Rock"); rock.carve(n < 13)
    rock.prune()
J = Vector((-41, -80, -63)); A, B = 37, 34                                                            # the big jellyfish: middle of its rim, and how wide and tall the bell is
rock.carve((np.hypot(rock.x - J.x, rock.z - J.z) < 45 - 12 * np.clip((-130 - rock.y) / 30, 0, 1)) & (rock.y > -205) & (rock.y < -36)); tidy(rock)
def wide(where, need=11):
    """Only the cubes that are part of a wide floor, so single steps in a wall don't light up."""
    n = np.pad(where.astype(int), ((2, 2), (0, 0), (2, 2)))
    for a in (0, 2): n = sum(np.take(n, np.arange(2, n.shape[a] - 2) + d, a) for d in range(-2, 3))
    return where & (n >= need)
floor = wide(rock.open_above())
front = rock.z > layer.camera + 4; tone = lambda size, seed: np.where(front, rock.noise(size * 2, seed), rock.noise(size, seed))      # bigger patches at the front, for fewer triangles
rock.paint(tone(18, 5) > .62, "RockLight"); rock.paint(tone(22, 6) < .36, "RockDark"); wall = r > R(rock.y) - 8; rock.paint(wall & (tone(26, 7) < .62), "Far")
rock.under("RockDark", 2); rock.paint(floor, "Top"); rock.paint(floor & (rock.noise(15, 8) > .58), "Moss"); rock.paint(floor & (rock.noise(15, 8) > .7), "MossDark")
rock.build("Wall")

# ---- the colossal jellyfish at the back. Its tentacles trail through most of the layer
bell = Rock(layer, cell=2); x, y, z = bell.x - J.x, bell.y - J.y, bell.z - J.z; q = np.hypot(x, z); turnaround = np.degrees(np.arctan2(x, z)); flare = np.clip(1 - y / 7, 0, 1) * 3
dome = (q / (A + flare)) ** 2.3 + (np.clip(y, 0, None) / B) ** 2.3 < 1; hollow = (q / (A - 6)) ** 2 + (np.clip(y, 0, None) / (B - 8)) ** 2 < 1; wave = 3 * np.cos(np.radians(turnaround * 10))
bell.fill(dome & ~hollow & (y > -4 + wave) & (z > -8), "Pink"); stripe = np.cos(np.radians(turnaround * 10)); bell.paint((stripe > .55) & (y < B * .74), "Violet"); bell.paint(y < 5 + wave, "PinkLight"); bell.paint((y > B * .74), "PinkDark"); bell.paint((y > B * .74) & (stripe > 0), "Pink"); bell.build("Bell", "Jelly")
for a in range(-70, 71, 28):                                                                          # petals and beads of light on the bell
    for h, w, t in ((.5, 5, 9), (.72, 4, 5)):
        ry = B * h; rq = A * (1 - h ** 2.3) ** (1 / 2.3); lean = math.degrees(math.atan2((h ** 1.3) / B, (rq / A) ** 1.3 / A)); glow((w, t, 2.6), J + turn(a) @ Vector((0, ry, rq + 1.5)), "Cream", turn(a, -lean))
for a in range(-90, 91, 18): glow((2.4, 2.4, 2.4), J + turn(a) @ Vector((0, -7, A + 1)), "Cyan", turn(a))
p = layer.piece("BellInside"); p.block("VioletDark", (0, 9, 0), (48, 3, 44), solid=False).block("Violet", (0, 3, 0), (26, 12, 24), solid=False).block("PinkDark", (0, -5, 0), (18, 8, 16), solid=False); layer.place("BellInside", J, group="Jelly")
for i in range(3):                                                                                    # wide frilly arms in the middle
    p = layer.piece(f"Arm{i + 1}"); n = 12; long = (84, 104, 92)[i]; path(p, [Vector((4 * math.sin(k * .8 + i * .5) * min(1, k / 2), -long * k / n, 3 * math.cos(k * .8 + i))) for k in range(n + 1)], (8, 2.4), ["PinkLight", "Pink", "PinkDark", "Violet"], .45)
for i in range(5): layer.place(f"Arm{i % 3 + 1}", J + Vector(((i - 2) * 7, -4, 5 * (i % 2) - 2)), group="Jelly", tag="LayerHang")
for i in range(4):                                                                                    # long thin tentacles around the rim
    p = layer.piece(f"Tentacle{i + 1:02}"); n = 11; long = (92, 122, 106, 80)[i]; s = i * .8
    path(p, [Vector((5 * math.sin(k * .74 + s) * min(1, k / 3) - k * .3, -long * k / n, 2.5 * math.sin(k * .6 + s) * min(1, k / 3))) for k in range(n + 1)], (2.8, 1.1), ["Violet", "Violet", "VioletDark", "CyanDark", "Cyan"] if i % 2 else ["PinkDark", "Violet", "VioletDark", "CyanDark", "Mint"])
for i in range(10): layer.place(f"Tentacle{(i * 3) % 4 + 1:02}", J + turn(-108 + i * 24) @ Vector((0, -3, A - 3)), group="Jelly", tag="LayerHang")

# ---- glowing gardens. Lights are plain Neon parts, so every plant knows where its own lights are
lights = {}
def plant(name, *spots): lights[name] = spots; return layer.piece(name)
def mushroom(name, tall, wide, light, dark, shine):
    p = plant(name, ((wide * .62, 1, wide * .62), (0, tall - .6, 0), shine), *[((wide * .16, .8, wide * .16), (wide * x, tall + wide * .3 + .1, wide * z), "Cream") for x, z in ((.16, .2), (-.2, .12))])
    p.block("StemDark", (0, 1, 0), (wide * .3, 2, wide * .3), solid=False).block("Stem", (0, tall / 2, 0), (wide * .2, tall, wide * .2), solid=False)
    for y, w, h, c in ((.05, 1, .13, dark), (.15, .86, .12, light), (.25, .58, .11, light)):
        for u, v in ((1, .68), (.68, 1)): p.block(c, (0, tall + wide * y, 0), (wide * w * u, wide * h, wide * w * v), solid=False)
mushroom("MushroomPink", 17, 17, "Pink", "PinkDark", "Pink"); mushroom("MushroomCyan", 12, 13, "Cyan", "CyanDark", "Cyan"); mushroom("MushroomSmall", 6, 8, "Mint", "MintDark", "Mint")
def bulbs(name, color, dark, seed, n, tall):
    made = []; draw = []
    for i in range(n):
        a = i * 360 / n + 40 * noise(seed, i); h = tall * (.55 + .45 * noise(seed, i, 1)); out = turn(a) @ Vector((2 + 3.5 * noise(seed, i, 2), 0, 0)); draw.append([Vector(), out * .5 + Vector((0, h * .35, 0)), out * .9 + Vector((0, h * .7, 0)), out * 1.5 + Vector((0, h, 0))]); s = 2.2 + 1.2 * noise(seed, i, 3); made.append(((s, s, s), out * 1.5 + Vector((0, h + s * .3, 0)), color))
    p = plant(name, *made)
    for d in draw: path(p, d, (1.6, 1), [dark])
    p.block(dark, (0, .7, 0), (4, 1.4, 4), solid=False)
bulbs("BulbsPink", "Pink", "VioletDark", 3, 3, 13); bulbs("BulbsMint", "Mint", "MintDark", 5, 3, 10)
tubes = ((0, 0, 9), (3, .6, 6), (-2.8, 1.4, 7), (.6, -3, 5), (.8, 3, 4)); p = plant("Polyps", *[((1.8, 1.2, 1.8), (x, h + .4, z), "Cyan") for x, z, h in tubes[:3]])
for x, z, h in tubes: p.block("CyanDark", (x, h / 2, z), (2.2, h, 2.2), solid=False).block("Cyan", (x, h - .6, z), (2.8, 1.2, 2.8), solid=False)
p = plant("Fern")
for i in range(6): a = i * 60; path(p, [Vector(), turn(a) @ Vector((2.4, 4 + 3 * noise("f", i), 0)), turn(a) @ Vector((5.4, 5 + 4 * noise("f", i), 0))], (1.8, 1), ["VioletDark", "Violet"], .5)
def threads(name, seed, color, dark):
    p = plant(name, *[((1.5, 2, 1.5), (4.5 * (i - 1), -(12 + 12 * noise(seed, i)) - .6, 3 * noise(seed, i, 1)), color) for i in range(3)])
    for i in range(3):
        h = 12 + 12 * noise(seed, i); p.block(dark, (4.5 * (i - 1), -h / 2, 3 * noise(seed, i, 1)), (.7, h, .7), solid=False)
        for k in range(1, 4): p.block(color, (4.5 * (i - 1), -h * k / 4, 3 * noise(seed, i, 1)), (1.4, 1.4, 1.4), solid=False)
threads("ThreadsCyan", 1, "Cyan", "CyanDark"); threads("ThreadsPink", 2, "Pink", "PinkDark"); p = plant("Hanging")
for x, z, w, h in ((0, 0, 7, 9), (0, 0, 5, 15), (0, 0, 2.6, 21), (4.6, 1.5, 4, 8), (4.6, 1.5, 2, 12), (-4.4, 2, 3.4, 6)): p.block("RockLight" if w < 4 else "Rock", (x, 1 - h / 2, z), (w, h, w), solid=False)
def grow(name, at, yaw, tag=None):
    layer.place(name, at, yaw, "Garden", tag=tag)
    for size, off, color in lights[name]: glow(size, Vector(at) + turn(yaw) @ Vector(off), color, turn(yaw))
near = (r < R(rock.y) - 3)
def room(tall, side):
    """Cubes with this many cubes of open water above them, and beside that, so nothing grows into a wall."""
    s = rock.v > 0
    for a in (0, 2): s = np.logical_or.reduce([np.roll(s, d, a) for d in range(-side, side + 1)])
    return ~np.logical_or.reduce([np.roll(s, -d, 1) for d in range(4, tall + 1)])
near &= (np.abs(rock.x) > 9) | (rock.z > 0); taken = []
for below, name, a, far, y in ((False, "MushroomPink", 178, 66, -222), (False, "MushroomCyan", -168, 66, -174), (True, "ThreadsPink", -152, 62, -112), (True, "ThreadsCyan", -134, 74, -116), (True, "Hanging", -158, 82, -118)):      # chosen spots, where the front would be bare
    aim = turn(-a) @ Vector((0, y, -far)); s = min(rock.spots(4000, 0, near & (rock.z > 30) & (np.abs(rock.y - y) < 18) & (True if below else room(7, 1)), 1, below), key=lambda q: (q - aim).length); taken.append(s); grow(name, s, 50 * len(taken), "LayerHang" if "Threads" in name else None)
def free(spots, gap): out = [s for s in spots if all((s - t).length > gap for t in taken)]; taken.extend(out); return out
for i, s in enumerate(free(rock.spots(11, 34, near & room(7, 2) & ((np.abs(rock.x) > 26) | (rock.z > 26)), 4), 0)): grow(("MushroomPink", "MushroomCyan", "MushroomPink")[i % 3], s, 90 * i)
for i, s in enumerate(free(rock.spots(22, 17, near & room(4, 1), 12), 14)): grow(("BulbsPink", "Polyps", "BulbsMint", "MushroomSmall")[i % 4], s, 360 * noise("b", i), None)
for i, s in enumerate(free(rock.spots(22, 11, near, 15), 9)):
    if s.z < layer.camera or i % 3 == 0: layer.place("Fern", s, 360 * noise("f", i), "Garden", tag="LayerSway")
hang = free(rock.spots(16, 20, near & ((np.abs(rock.x) > 20) | (rock.z > 20)), 6, below=True), 16)
for i, s in enumerate(hang): grow(("ThreadsCyan", "Hanging", "ThreadsPink", "Hanging")[i % 4], s, 40 * noise("h", i) - 20, "LayerHang" if i % 2 == 0 else None)

def on_wall(angle, y):
    """The spot where a line from the middle meets the rock at this height, and which way it looks."""
    d = turn(-angle) @ Vector((0, 0, -1)); j = int((y + H) / 4); t = layer.clear
    while t < R(y) + 20 and not rock.v[int(d.x * t // 4) + rock.nx, j, int(d.z * t // 4) + rock.nz0]: t += 1
    return d * t + Vector((0, y, 0)), turn(-angle)
for n, c in enumerate(("Cyan", "Mint", "PinkLight")): layer.piece(f"Glowworm{n + 1}").block(c, (0, 0, 0), (1.5, 1.5, 2), solid=False).block("Cream", (0, 0, .5), (.7, .7, 1.6), solid=False)
for i in range(125):                                                                                  # glowworms: little groups of dots on the dark wall, like stars
    n = i // 5; at, rot = on_wall((-20 + 95 * noise("wa", n) if n < 16 else 100 + 170 * noise("wa", n)) + 13 * (noise("wx", i) - .5), -16 - (H - 50) * ((n if n < 16 else (n - 16) * 16 / 9) + noise("wy", n)) / 16 + 18 * (noise("wz", i) - .5)); layer.place(f"Glowworm{n % 3 + 1}", at, rot=rot, group="Garden")

# ---- small jellyfish near and far. All parts with the same Together number must move as one
def jelly(name, light, dark, w):
    p = layer.piece(name); p.block(light, (0, w * .06, 0), (w, w * .13, w * .74), solid=False).block(light, (0, w * .06, 0), (w * .74, w * .13, w), solid=False).block(light, (0, w * .43, 0), (w * .54, w * .12, w * .54), solid=False).block(dark, (0, -w * .06, 0), (w * .5, w * .14, w * .5), solid=False)
    for i in range(6): a = i * 60 + 30; o = turn(a) @ Vector((w * .34, 0, 0)); path(p, [o, o * 1.12 + Vector((w * .06 * math.sin(i), -w * .45, 0)), o * .95 + Vector((-w * .08, -w * .9, w * .05)), o * 1.1 + Vector((w * .05, -w * (1.2 + .5 * noise(name, i)), 0))], (w * .1, w * .06), [light, dark])
jelly("JellyPink", "Pink", "PinkDark", 13); jelly("JellyCyan", "Cyan", "CyanDark", 10); jelly("JellyMint", "Mint", "MintDark", 7)
for i, (kind, w, x, y, z) in enumerate((("Pink", 13, 48, -62, -34), ("Cyan", 10, 34, -112, -44), ("Mint", 7, -44, -36, -22), ("Pink", 13, -48, -160, -26), ("Cyan", 10, 40, -182, -30), ("Mint", 7, 36, -146, -20), ("Cyan", 10, 26, -34, -62), ("Mint", 7, 50, -76, -62),
                                          ("Pink", 13, 34, -204, -52), ("Mint", 7, -40, -112, -18), ("Cyan", 10, -42, -222, -36), ("Pink", 13, 28, -128, -76), ("Mint", 7, 8, -168, -58), ("Mint", 7, 44, -228, -26),
                                          ("Pink", 13, 40, -80, 56), ("Pink", 13, -44, -226, 46), ("Cyan", 10, -40, -130, 48))):
    q = Vector((x, y, z)); t = turn(30 * i, 0, 8 * noise("t", i) - 4); more = dict(group="Jellies", tag="LayerFloat", Together=i + 1); layer.place("Jelly" + kind, q, rot=t, **more)
    glow((w * .4, w * .2, w * .4), q + t @ Vector((0, w * .24, 0)), "Cream", t, "LayerFloat", Together=i + 1)
    layer.native("JellyBell", (w * .82, w * .25, w * .82), q + t @ Vector((0, w * .25, 0)), GLOW[kind], t, transparency=.4, shadow=False, **more)
p = layer.piece("Lanternfish"); p.block("CyanDark", (0, 0, 0), (1.1, 2, 3.4), solid=False).block("VioletDark", (0, .2, 2.2), (.6, 2.2, 1.4), solid=False).block("Mint", (0, -.7, -.2), (1.2, .5, 2.4), solid=False).block("Cream", (0, .4, -1.1), (1.24, .7, .7), solid=False)
for s, (x, y, z, n) in enumerate(((50, -26, -40, 6), (52, -156, -44, 7), (-46, -196, -50, 7))):
    for i in range(n): layer.place("Lanternfish", (x + 16 * (noise(s, i) - .5), y + 8 * (noise(s, i, 1) - .5), z + 12 * (noise(s, i, 2) - .5)), 90 if s % 2 else -90, "Life", tag="LayerFish", School=s + 1)
layer.echo(180, lambda n: n["attributes"].get("Together") in (1, 3, 5, 7, 10) or n["attributes"].get("School") in (1, 2))
