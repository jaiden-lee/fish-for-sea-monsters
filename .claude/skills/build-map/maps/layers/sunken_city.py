"""Sunken City, 150 to 400 m. Amber lamps in deep blue water: a temple with a golden sun, a wreck on a ledge and a stone giant asleep under it all. Read layer_kit.py first."""
layer = Layer("SunkenCity", [
    ("Rock", "#28527A", "rock"), ("RockLight", "#356A92", "rock"), ("RockDark", "#183556", "rock"), ("Warm", "#7D5A4C", "rock"), ("WarmDark", "#533F4B", "rock"), ("Sand", "#D99A48", "faint"), ("SandDark", "#A8703A", "faint"),
    ("Stone", "#E8C98C", "faint"), ("StoneMid", "#C79F63", "studs"), ("StoneDark", "#93704E", "studs"), ("Far", "#5F93AC", "studs"), ("FarDark", "#3F6F90", "studs"), ("Lit", "#FFC258", "plain"), ("Verdigris", "#2E9E8B", "studs"), ("VerdigrisDark", "#1E7270", "studs"),
    ("Gold", "#FFB91F", "studs"), ("GoldLight", "#FFE070", "plain"), ("GoldDark", "#C67F12", "plain"), ("Wood", "#A5632F", "planks"), ("WoodMid", "#7E4823", "planks"), ("WoodDark", "#52301D", "studs"), ("Sail", "#E6DABF", "faint"), ("Iron", "#3A4560", "plain"),
    ("Magenta", "#C8407F", "studs"), ("MagentaDark", "#8E2C66", "studs"), ("Algae", "#3FA96A", "studs"), ("Roof", "#A9482A", "studs"), ("Cream", "#FFF1CF", "plain"), ("Ink", "#101533", "plain")], OUT)
H, R = layer.H, layer.radius

# ---- rock: cliffs with terraces, and a high shelf at the back for the temple
rock = Rock(layer, cell=4); X, Y, Z = rock.x, rock.y, rock.z; r = np.hypot(X, Z); way = np.degrees(np.arctan2(X, -Z)); calm = np.clip(np.minimum(-Y, Y + H) / 30, .15, 1); wall = R(Y) + 18 * calm * (rock.noise(30, 0, (1, 2, 1)) - .5)       # way: 0 is the back, -90 the left
is_ = lambda *names: np.isin(rock.v, [layer.index[n] + 1 for n in names])
rock.fill(r > wall, "Rock")
def ledge(at, span, y, out, rise=8, thick=30, seed=1):
    t = np.clip(1 - np.abs((way - at + 180) % 360 - 180) / span, 0, 1); far = out * np.minimum(1, t * 2.6) ** .7 + 8 * (rock.noise(22, seed) - .5) * (t > 0); d = np.clip((wall - r) / np.maximum(far, .1), 0, 9)
    rock.fill((d < 1) & (t > 0) & (r > layer.clear + 5) & (Y < y + rise * (1 - d * 1.2)) & (Y > y - 7 - thick * (1 - d) ** 1.3 * (.6 + .8 * rock.noise(13, seed + 50))), "Rock")
for i, l in enumerate(((70, 40, -60, 44), (-70, 42, -92, 48), (74, 42, -136, 52), (-66, 44, -192, 58), (64, 42, -212, 46), (165, 46, -76, 42), (-150, 40, -120, 46), (160, 44, -168, 48), (-165, 46, -214, 46))): ledge(*l, seed=i + 1)
hall = np.abs(X) < 56; rock.carve(hall & (Y > -152) & (Y < -56) & (r < 124) & (Z < -40)); rock.fill(hall & (Z < -60 - 10 * np.clip((-Y - 164) / 20, 0, 1)) & (Y < -152) & (np.abs(X) + 14 * rock.noise(16, 7) < 60), "Rock")
rock.carve((np.abs(X) < 33) & (Z > -76) & (Y < -176) & (Y > -236) & (Z < -40))
rock.fill((np.abs(X) < 50) & (Z < -88) & (Y > -152) & (Y < -92), "WarmDark"); rock.paint((np.abs(X) < 50) & (Z > -92) & (Z < -84) & (Y > -152) & (Y < -92) & (np.floor(X / 8) % 2 == 0), "Warm")

# houses and towers cut into the cliffs, with light in some windows
def tower(x, z, w, d, y0, y1, seed, a="Far", b="FarDark", s=1, side=False):      # s: 1 has its windows toward +Z, -1 toward -Z. side: toward +X or -X instead
    box = (np.abs(X - x) < w / 2) & (np.abs(Z - z) < d / 2) & (Y > y0) & (Y < y1); rock.fill(box, a); rock.fill((np.abs(X - x) < w / 2 + 4) & (np.abs(Z - z) < d / 2 + 4) & (Y > y1) & (Y < y1 + 4), b); rock.paint(box & (Y < y0 + 8), b)
    A, a0, F, f0 = (Z, z - d / 2, X * s, x * s + w / 2) if side else (X, x - w / 2, Z * s, z * s + d / 2); i, j = np.floor((A - a0) / 4).astype(int), np.floor((Y - y0) / 4).astype(int); lit = box & (F > f0 - 4) & (i % 2 == 1) & (j % 5 >= 2) & (j % 5 < 4); rock.paint(lit, "RockDark"); rock.paint(lit & (value_noise(i * 9., j // 5 * 9., X * 0 + seed * 9., 4, seed) > .42), "Lit")
bridge = (np.abs(X) < 96) & (np.abs(Z + 88) < 4) & (Y < -32) & (Y > -84); span = (X + 12) % 24 - 12; rock.fill(bridge & ((Y > -44) | (np.abs(span) > 8)) & ~((np.abs(span) < 4) & (Y < -40)), "Far"); rock.fill(bridge & (Y > -36), "FarDark")     # an aqueduct between the towers
for i, t in enumerate(((-80, -72, 20, 24, -150, -48), (-60, -88, 20, 16, -160, -28), (82, -68, 20, 24, -120, -36), (62, -88, 20, 16, -152, -72), (-92, -48, 20, 20, -92, -56), (92, -46, 20, 20, -176, -92), (74, -78, 28, 16, -212, -152), (-84, -60, 20, 20, -200, -128))): tower(*t, i)
for i, t in enumerate(((-34, 92, 20, 20, -120, -36), (40, 90, 24, 20, -160, -84), (-72, 74, 20, 20, -210, -128), (78, 70, 20, 20, -72, -28), (4, 96, 20, 16, -212, -140))): tower(*t, i + 20, s=-1)      # more of the city behind the camera
tower(-102, 8, 20, 20, -200, -116, 30, s=1, side=True); tower(102, 14, 20, 20, -220, -152, 31, s=-1, side=True)                          # and one on each side

rock.prune()
rock.paint(is_("Rock") & (rock.noise(26, 5) > .6), "RockLight"); rock.paint(is_("Rock") & (rock.noise(30, 6) < .38), "RockDark"); rock.paint((np.abs(X) < 96) & (Z < -92) & (Y > -84) & (Y < -28) & is_("Rock", "RockLight"), "RockDark"); stone = is_("Rock", "RockLight", "RockDark")
warm = np.zeros_like(X)
for x, y, z, s in ((-66, -186, -44, 44), (62, -204, -40, 40), (66, -128, -44, 34), (-66, -84, -44, 32), (64, -52, -46, 28), (0, -158, -66, 46), (28, -80, 78, 30), (-34, -124, 78, 32), (24, -170, 78, 34), (-24, -214, 78, 40)): warm = np.maximum(warm, 1 - np.sqrt((X - x) ** 2 + (Y - y) ** 2 + (Z - z) ** 2) / s)
warm = warm + .5 * (rock.noise(16, 9) - .5); rock.paint(stone & (warm > .12), "WarmDark"); rock.paint(stone & (warm > .3), "Warm")                         # rock near the lamps looks lit by them
stone = is_("Rock", "RockLight", "RockDark", "Warm", "WarmDark") & ~((np.abs(X) < 52) & (Z < -80) & (Y > -156)); shelf = stone & (Y > -H + 30); bare = rock.v.copy(); rock.top("SandDark", 2, shelf); rock.top("Sand", 1, shelf); rock.top("RockLight", 1, stone & ~shelf); rock.top("Stone", 1, shelf & (rock.noise(14, 8) > .66)); rock.top("Algae", 1, stone & (rock.noise(17, 11) > .74))
flat = rock.open_above(); beside = sum(np.roll(flat, (s, t), (0, 2)).astype(int) for s in (-1, 0, 1) for t in (-1, 0, 1) if s or t); lone = flat & (beside < 2); lone[:, :-1] |= lone[:, 1:]; rock.v[lone & stone] = bare[lone & stone]      # no sand on single cubes that stick out of a cliff
rock.build("Wall")
def ground(x, z, top=0):
    """Height of the first rock under top, at x, z."""
    i, k = int(x // rock.c) + rock.nx, int(z // rock.c) + rock.nz0; ys = [j for j in range(rock.ny) if rock.v[i, j, k] and (j + 1) * rock.c - H <= top and (j + 1 == rock.ny or not rock.v[i, j + 1, k])]
    return (max(ys) + 1) * rock.c - H if ys else None

# ---- landmark: the sun temple
def column(name, tall, w, broken=False):
    p = layer.piece(name); p.block("StoneMid", (0, w * .2, 0), (w * 1.5, w * .4, w * 1.5), solid=False).block("Stone", (0, tall / 2, 0), (w, tall - w * .4, w), solid=False)
    for x in (-.3, 0, .3): p.block("StoneMid", (x * w, tall / 2, 0), (w * .13, tall - w, w * 1.07), solid=False)
    if broken: p.block("Stone", (-w * .2, tall + w * .1, 0), (w * .6, w * .7, w * .8), yaw=12, solid=False).block("StoneMid", (w * .9, w * .5, w * .8), (w * .9, w * .8, w * .8), yaw=30, solid=False)
    else: p.block("StoneMid", (0, tall - w * .55, 0), (w * 1.25, w * .4, w * 1.25), solid=False).block("Stone", (0, tall - w * .2, 0), (w * 1.6, w * .4, w * 1.6), solid=False)
column("ColumnBig", 56, 7); column("ColumnStump", 24, 7, True); column("Column", 30, 5); column("ColumnBroken", 15, 5, True)
p = layer.piece("TempleSteps")
for i in range(4): p.block(("StoneMid", "Stone")[i % 2], (0, 1 + 2 * i, -i * 2), (110 - 5 * i, 2.02, 26 - 2 * i), solid=False)
p = layer.piece("TempleRoof"); p.block("Stone", (0, 2.5, 0), (96, 5, 16), solid=False).block("VerdigrisDark", (0, 6.5, -.5), (94, 4, 15), solid=False).block("StoneMid", (0, 9.5, 0), (103, 2.4, 18), solid=False)
for i in range(11): p.block("Gold", (-45 + 9 * i, 6.5, 7), (3, 2.6, 1), solid=False)
for i in range(7): w = 96 - 13 * i; p.block("Verdigris" if i < 6 else "StoneMid", (0, 12.2 + 3.2 * i, -1), (w - 7, 3.3, 14), solid=False).block("Stone", (-w / 2, 12.4 + 3.2 * i, 0), (8, 3.4, 16), solid=False).block("Stone", (w / 2, 12.4 + 3.2 * i, 0), (8, 3.4, 16), solid=False)
p = layer.piece("Sun")
for i in range(16): a = i * 22.5; l = 11 if i % 2 == 0 else 6; p.block("Gold" if i % 2 == 0 else "GoldLight", turn(0, 0, a) @ Vector((16 + l / 2, 0, -1)), (l, 3.6 if i % 2 == 0 else 2.4, 2), roll=a, solid=False)
for w, h in ((32, 14), (28, 22), (22, 28), (14, 32)): p.block("GoldDark", (0, 0, w * .002), (w, h, 4), solid=False)
for w, h in ((26, 11), (22, 17), (17, 22), (11, 26)): p.block("Gold", (0, 0, 2 + w * .002), (w, h, 2.4), solid=False)
for x in (-5, 5): p.block("GoldDark", (x, 2, 3.4), (3, 4, .8), solid=False)
p.block("GoldDark", (0, -4.5, 3.4), (8, 1.6, .8), solid=False).block("GoldDark", (-4.6, -3.2, 3.4), (1.6, 1.8, .8), solid=False).block("GoldDark", (4.6, -3.2, 3.4), (1.6, 1.8, .8), solid=False)
B = -152; layer.place("TempleSteps", (0, B, -73), group="Temple"); layer.place("TempleRoof", (0, B + 63.8, -78), group="Temple"); layer.place("Sun", (0, B + 101, -80), group="Temple")
for x in (-42, -26, -11, 11, 26, 42): layer.place("ColumnStump" if x == 42 else "ColumnBig", (x, B + 8, -75), group="Temple")
layer.native("DoorGlow", (12, 34, 1), (0, B + 23, -87.4), "#FFA838", material="Neon", group="Glow", tag="LayerPulse", shadow=False)
p = layer.piece("Door")
for x in (-7.5, 7.5): p.block("StoneMid", (x, 18, 0), (3, 36, 3), solid=False)
p.block("StoneMid", (0, 37.5, 0), (20, 3, 4), solid=False).block("Gold", (0, 37.5, 2), (5, 5, 1), roll=45, solid=False); layer.place("Door", (0, B + 4, -86), group="Temple")

# ---- the sleeping giant under the temple. Both eyes stay shut: the open eye belongs to the last layer, Unknown
p = layer.piece("StoneFace"); b = lambda c, m, s, **k: p.block(c, m, s, solid=False, **k)
b("StoneMid", (0, 24, -6), (56, 40, 12)); b("StoneMid", (0, 2, -6), (44, 8, 12)); b("StoneMid", (0, 47, -6), (46, 8, 12)); b("VerdigrisDark", (0, 46, 0), (52, 6, 8)); b("Verdigris", (0, 49.5, 0), (48, 3, 7))
for x in (-18, 0, 18): b("Verdigris", (x, 53, 0), (6, 6, 5)); b("Gold", (x, 47, 4.2), (5, 5, 1), roll=45)
for s in (-1, 1):
    b("StoneDark", (13 * s, 30, .6), (17, 12, 1.4)); b("Ink", (13 * s, 28.4, 1.2), (14, 2, 1)); b("Stone", (13 * s, 31.5, 2), (16, 10, 3)); b("Stone", (13.5 * s, 39.5, 3), (19, 3.4, 6), roll=-7 * s); b("Stone", (18 * s, 17, 1.4), (12, 8, 3)); b("StoneMid", (30 * s, 26, -5), (6, 16, 8)); b("Magenta" if s < 0 else "Algae", (24 * s, 6, 1), (5, 4, 4))
b("Stone", (0, 24, 3), (8, 17, 8)); b("StoneMid", (0, 17, 4), (12, 5, 8)); b("Ink", (0, 8.4, .7), (28, 4, 1.6)); b("Ink", (-14, 10.4, .7), (4, 4, 1.6)); b("Ink", (14, 10.4, .7), (4, 4, 1.6)); b("Stone", (-5, 9.4, 1.4), (4, 3, 1.4)); b("Stone", (6, 9.4, 1.4), (4, 3, 1.4)); b("Stone", (0, 3.6, 1.6), (24, 3.4, 3))
layer.place("StoneFace", (0, -234, -70), group="Giant")

# ---- the wreck
p = layer.piece("ShipHull"); b = lambda c, m, s, **k: p.block(c, m, s, solid=False, **k)
for i, (x0, x1, d) in enumerate(((-20, 20, 8), (-25, 25, 13), (-28, 29, 16), (-30, 32, 18))): b(("WoodDark", "WoodMid", "Wood", "WoodMid")[i], ((x0 + x1) / 2, 2 + 4 * i, 0), (x1 - x0, 4.02, d))
b("WoodDark", (1, 16.4, 0), (64, 1.4, 19)); b("Wood", (-23, 22, 0), (16, 11, 18)); b("WoodDark", (-23, 28, 0), (18, 1.4, 20)); b("Wood", (28, 19, 0), (10, 5, 15)); b("WoodDark", (28, 22, 0), (12, 1.2, 16)); b("WoodDark", (40, 23, 0), (20, 2, 2), roll=22)
b("Ink", (9, 8, 6.4), (13, 7, 5)); b("Ink", (14, 11, 7.4), (6, 5, 4)); b("Wood", (6, 9, 9), (1.6, 8, 1), roll=14); b("WoodMid", (12, 8, 9), (1.6, 7, 1), roll=-10)
for x in range(-12, 24, 5): b("WoodMid", (x, 19, 8.6), (1.2, 4, 1.2))
b("Wood", (5.5, 21, 8.6), (38, 1.2, 1.6)); b("Gold", (-23, 16.6, 9.5), (17, 1, 1)); b("Gold", (35, 24, 0), (3, 4, 3))
p = layer.piece("ShipRig")
for x, h, lean in ((-6, 44, 4), (15, 34, -7)):
    m = turn(0, 0, lean); o = Vector((x, 16, 0)); p.block("WoodMid", o + m @ Vector((0, h / 2, 0)), (2.4, h, 2.4), roll=lean, solid=False).block("WoodDark", o + m @ Vector((0, h * .84, 0)), (20, 1.6, 1.6), roll=lean, solid=False).block("WoodDark", o + m @ Vector((0, h * .42, 0)), (24, 1.6, 1.6), roll=lean, solid=False)
    for i, l in enumerate((.36, .3, .38, .18, .27)): p.block("Sail", o + m @ Vector((-8 + 4 * i, h * (.83 - l / 2), 1.2)), (4, h * l, .8), roll=lean, solid=False)
    p.block("Wood", o + m @ Vector((0, h, 0)), (6, 2.4, 6), roll=lean, solid=False)
at, m = Vector((-67, -189, -44)), turn(14, 0, -9)
for n in ("ShipHull", "ShipRig"): layer.place(n, at, rot=m, group="Wreck")
for x, y in ((-27, 22.5), (-19.5, 22.5), (-19, 10), (-8, 10)): layer.native("ShipWindow", (3.4, 3.4, .5), at + m @ Vector((x, y, 9.2 if y > 15 else 8.2)), "#FFB53A", m, material="Neon", group="Glow", tag="LayerPulse", shadow=False)

# ---- statues, ruins and treasure. Each is made once and placed many times
p = layer.piece("Guardian"); b = lambda c, m, s, **k: p.block(c, m, s, solid=False, **k)                # a sea king with a trident, looks toward +Z
b("StoneDark", (0, 3, 0), (24, 6, 20)); b("StoneMid", (0, 7, 0), (20, 2, 16)); b("StoneMid", (0, 17, 0), (13, 20, 10)); b("Stone", (0, 17, 1.5), (5, 20, 9)); b("Stone", (0, 33, 0), (16, 14, 10)); b("StoneMid", (0, 27, 0), (17, 2.4, 11)); b("Gold", (0, 27, 5.6), (4, 3, 1))
b("Stone", (0, 45, .5), (10, 10, 9)); b("StoneMid", (0, 41.5, 4), (8, 9, 4)); b("Ink", (-2.4, 46.5, 5.1), (2, 1.6, .4)); b("Ink", (2.4, 46.5, 5.1), (2, 1.6, .4)); b("StoneMid", (0, 48.6, 4.6), (9, 1.4, 1.6)); b("Verdigris", (0, 51, .5), (11, 3, 10)); b("VerdigrisDark", (0, 55, 0), (2.4, 7, 12))
b("StoneMid", (-10, 34, 1), (5, 9, 7)); b("Stone", (-12.5, 28, 5), (4.4, 5, 12)); b("StoneMid", (9.6, 36, 0), (4, 6, 7)); b("Verdigris", (-12.5, 30, 11), (1.8, 60, 1.8)); b("Gold", (-12.5, 59, 11), (12, 2, 2))
for x in (-5, 0, 5): b("Gold", (-12.5 + x, 64 + (2 if x == 0 else 0), 11), (2, 9, 2))
p = layer.piece("Arch")                                                         # a broken arcade
for x in (-14, 0, 14): p.block("StoneMid", (x, 1.5, 0), (7, 3, 7), solid=False).block("Stone", (x, 12 if x < 14 else 9, 0), (5, 20 if x < 14 else 14, 5), solid=False)
for i in range(7): a = 180 - 30 * i; p.block(("Stone", "StoneMid")[i % 2], (-7 + 7 * math.cos(math.radians(a)), 22 + 6 * math.sin(math.radians(a)), 0), (4, 4.4, 6), roll=a, solid=False)
for i in range(3): a = 180 - 30 * i; p.block(("Stone", "StoneMid")[i % 2], (7 + 7 * math.cos(math.radians(a)), 22 + 6 * math.sin(math.radians(a)), 0), (4, 4.4, 6), roll=a, solid=False)
p.block("StoneMid", (-8, 31, 0), (20, 3, 7), solid=False).block("Algae", (-12, 32.6, 0), (9, 1.2, 7.4), solid=False)
p = layer.piece("Dome")                                                         # small round temple
p.block("StoneMid", (0, 1.5, 0), (24, 3, 24), solid=False)
for i in range(6): p.block("Stone", turn(i * 60 + 30) @ Vector((9, 11, 0)), (3, 17, 3), yaw=i * 60 + 30, solid=False)
p.block("StoneMid", (0, 20.5, 0), (24, 3, 19), solid=False).block("StoneMid", (0, 20.4, 0), (19, 3, 24), solid=False).block("Verdigris", (0, 24, 0), (18, 5, 18), solid=False).block("Verdigris", (0, 28, 0), (13, 4, 13), solid=False).block("Gold", (0, 22, 0), (19, 1.2, 19), solid=False).block("Gold", (0, 31, 0), (4, 4, 4), solid=False)
p = layer.piece("Stairs")
for i in range(6): p.block(("Stone", "StoneMid")[i % 2], (0, 1 + 2 * i, -2.4 * i), (18, 2.02, 6), solid=False)
for x in (-10.5, 10.5): p.block("StoneDark", (x, 3, 2), (4, 7, 5), solid=False).block("Gold", (x, 7.6, 2), (3, 2.6, 3), solid=False)
p = layer.piece("FallenColumn"); p.block("Stone", (0, 3, 0), (22, 5, 5), solid=False).block("StoneMid", (13, 3.4, 0), (3, 7, 7), solid=False).block("Stone", (-16, 2.4, 3), (7, 5, 5), yaw=28, solid=False)
for y in (1.6, 4.4): p.block("StoneMid", (0, y, 0), (22, .8, 5.4), solid=False)
p = layer.piece("GoldPile")
for x, z, w, h in ((0, 0, 15, 2.4), (0, -.5, 11, 4.6), (-1, 0, 6, 6.8), (7, 3, 6, 1.6), (-7, 2, 6, 3)): p.block("Gold", (x, h / 2, z), (w, h, w * .8), yaw=x * 5, solid=False)
for i in range(9): x, z = 12 * noise("c", i) - 6, 7 * noise("cz", i) - 2; p.block("GoldLight" if i % 3 else "GoldDark", (x, 5.6 - abs(x) * .55, z), (2, .7, 2), yaw=50 * i, roll=30 * noise("cr", i) - 15, solid=False)
p.block("Verdigris", (3, 5.4, 1), (2, 3, 2), roll=20, solid=False)
p = layer.piece("Chest"); p.block("Wood", (0, 2.6, 0), (11, 5.2, 7), solid=False).block("WoodMid", (0, 9, -4.4), (11, 6.4, 3), pitch=-18, solid=False).block("Gold", (0, 5.4, 0), (9.6, 2, 5.8), solid=False).block("GoldLight", (1, 6.8, 0), (5, 1.6, 3.6), yaw=20, solid=False).block("Gold", (0, 4, 3.6), (2.4, 2.8, .8), solid=False)
for x in (-4, 4): p.block("GoldDark", (x, 2.6, 0), (1.2, 5.4, 7.4), solid=False)
p = layer.piece("Barrels")
for x, z, y in ((-3, 0, 0), (3.4, 1, 0), (0, .4, 7.4)): p.block("Wood", (x, y + 3.6, z), (5.4, 7, 5.4), yaw=x * 9, solid=False).block("Iron", (x, y + 2, z), (5.8, .9, 5.8), yaw=x * 9, solid=False).block("Iron", (x, y + 5.4, z), (5.8, .9, 5.8), yaw=x * 9, solid=False)
p = layer.piece("Crates"); p.block("Wood", (0, 3.5, 0), (7, 7, 7), solid=False).block("WoodDark", (0, 3.5, 0), (7.4, 1.2, 7.4), solid=False).block("WoodMid", (7, 2.5, 1), (5, 5, 5), yaw=20, solid=False).block("Wood", (.6, 9.4, 0), (4.8, 4.8, 4.8), yaw=-16, solid=False)
p = layer.piece("Urn"); p.block("Roof", (0, 3, 0), (5, 5, 5), solid=False).block("Cream", (0, 3.4, 0), (5.2, 1.2, 5.2), solid=False).block("Roof", (0, 6.4, 0), (2.6, 2.4, 2.6), solid=False).block("Roof", (0, 8, 0), (4, 1.2, 4), solid=False)
p = layer.piece("Coral"); p.block("MagentaDark", (0, 2, 0), (3, 4, 3), solid=False)
for i in range(5): a = i * 72; h = 6 + 5 * noise("m", i); p.block("Magenta", turn(a) @ Vector((2.8, 3 + h / 2, 0)), (2, h, 2), yaw=a, roll=-12, solid=False)
p = layer.piece("Weed")
for i in range(7): h = 5 + 7 * noise("w", i); p.block(("Algae", "VerdigrisDark")[i % 2], (6 * noise("wx", i) - 3, h / 2, 5 * noise("wz", i) - 2.5), (1.4, h, .8), yaw=i * 50, roll=14 * noise("wr", i) - 7, solid=False)
p = layer.piece("LampPost"); p.block("WoodDark", (0, 10, 0), (2, 20, 2), solid=False).block("WoodMid", (3, 19, 0), (10, 1.6, 1.6), solid=False).block("WoodDark", (2.4, 16.6, 0), (4.6, 1, 1), roll=45, solid=False).block("Iron", (6, 17.2, 0), (4.4, 1.2, 4.4), solid=False).block("Iron", (6, 11.4, 0), (4.4, 1, 4.4), solid=False)
p = layer.piece("HangLamp"); p.block("Iron", (0, -6, 0), (.8, 12, .8), solid=False).block("Iron", (0, -12.4, 0), (4.4, 1.2, 4.4), solid=False).block("Iron", (0, -18.2, 0), (4.4, 1, 4.4), solid=False)
for name, a, c in (("AmberFish", "Gold", "Cream"), ("TealFish", "Verdigris", "GoldLight")):         # looks toward -Z
    p = layer.piece(name); p.block(a, (0, 0, 0), (1.1, 2.2, 3.4), solid=False).block(c, (0, 0, 2.3), (.7, 2.4, 1.4), solid=False).block(c, (0, -.8, -.2), (1.2, .8, 2), solid=False).block("Ink", (0, .4, -1.1), (1.2, .6, .6), solid=False)

def stand(piece, x, z, top, yaw=0, group="Ruins", sink=.5, **k):
    y = ground(x, z, top)
    if y is None or top - y > 40: print("NO GROUND", piece, x, z, top, y); return None
    layer.place(piece, (x, y - sink, z), yaw, group, **k); used.append(Vector((x, y, z))); return y
used = []; glow = lambda x, y, z, yaw=0: layer.native("LampGlow", (3, 4.8, 3), (x, y, z), "#FFB53A", turn(yaw), material="Neon", group="Glow", tag="LayerPulse", shadow=False)
def lamp(x, z, top, yaw=0):
    y = stand("LampPost", x, z, top, yaw)
    if y is not None: glow(*(Vector((x, y - .5 + 14.3, z)) + turn(yaw) @ Vector((6, 0, 0))), yaw)
for a in (("Dome", 66, -52, -40, 10), ("Column", 52, -46, -40), ("ColumnBroken", 82, -34, -40), ("Arch", -66, -56, -70, 24), ("Column", -80, -36, -70), ("ColumnBroken", -92, -26, -70), ("Stairs", -60, -42, -70, 24),
          ("Guardian", 68, -48, -110, -28), ("ColumnBroken", 50, -52, -110), ("Column", 86, -34, -110), ("FallenColumn", 62, -26, -110, 24), ("Chest", -46, -30, -170, 20), ("GoldPile", -58, -24, -170, 40), ("Barrels", -92, -26, -170), ("Crates", -44, -48, -170, 10),
          ("GoldPile", 58, -44, -190, 10), ("GoldPile", 70, -34, -190, 80), ("Chest", 56, -28, -190, -24), ("Arch", 76, -56, -190, -24), ("Barrels", 84, -32, -190), ("Column", 48, -58, -190), ("Crates", 50, -38, -190, 30)): stand(*a)
for a in ((50, -34, -40, 180), (-48, -54, -70), (-76, -26, -70), (52, -40, -110, 160), (-42, -40, -170, 30), (-84, -20, -170), (48, -30, -190, 40), (74, -26, -190, 180), (-50, -64, -145), (50, -64, -145, 180)): lamp(*a)
for i, (n, a, top) in enumerate((('Column', 146, -60), ('ColumnBroken', 172, -60), ('FallenColumn', -146, -104), ('Column', -166, -104), ('Arch', 150, -150), ('GoldPile', 172, -150), ('Crates', 132, -150), ('Guardian', -160, -196), ('Chest', -178, -196), ('Barrels', -138, -196))):      # behind the camera
    q = turn(-a) @ Vector((0, 0, -74)); stand(n, q.x, q.z, top, -a)
for a, top in ((158, -60), (-156, -104), (162, -150), (-168, -196), (-128, -196)): q = turn(-a) @ Vector((0, 0, -66)); lamp(q.x, q.z, top, 180 - a)
count = [0, 0]
for i, q in enumerate(q for q in rock.spots(90, 8, (r < wall + 4) & is_("Sand", "Stone", "Algae", "SandDark"), 4) if (abs(q.x) > 14 or q.z > 0) and all((q - u).length > 9 for u in used)):
    n = ("Weed", "Coral", "Urn", "Weed", "ColumnBroken", "Coral", "Weed", "Urn", "FallenColumn")[i % 9]
    count[q.z > layer.camera] += 1
    if count[q.z > layer.camera] <= (34, 22)[q.z > layer.camera]: layer.place(n, q - Vector((0, .5, 0)), 360 * noise("yaw", i), "Ruins", tag="LayerSway" if n == "Weed" else None)
for i, q in enumerate(rock.spots(10, 13, (Y < -H + 34) & (Z > 24) & (r < wall), 7)[:10]): layer.place(("Weed", "Coral", "Urn", "Weed", "Coral")[i % 5], q - Vector((0, .5, 0)), 80 * i, "Ruins", tag="LayerSway" if i % 5 in (0, 3) else None)      # on the slope around the way down
for i, q in enumerate(rock.spots(9, 24, (Y > -H + 48) & (r < wall - 6) & ((Z > 20) | (Z < -10) & (np.abs(X) > 40)), 5, below=True)): layer.place("HangLamp", q + Vector((0, .5, 0)), 0, "Ruins"); glow(q.x, q.y - 14.8, q.z)

# ---- light and life
for i, (x, z, w, lean) in enumerate(((-68, -50, 11, 8), (-48, -58, 7, 5), (54, -54, 10, -8))):          # two lengths on top of each other, so a ray fades out
    for long in (70, 115): layer.native("Ray", (w * (1.3 - long / 350), long, 1), Vector((x, 0, z + long / 100)) + turn(0, 0, lean) @ Vector((0, -long / 2, 0)), "#BFEFFF", turn(0, 0, lean), material="Neon", transparency=.96, group="Light", tag="LayerRay", shadow=False)
for s, (x, y, z, n) in enumerate(((-46, -56, -40, 9), (44, -96, -38, 9), (-44, -132, -42, 10), (40, -176, -42, 8))):
    for i in range(n): layer.place("TealFish" if s % 2 else "AmberFish", (x + 15 * (noise(s, i) - .5), y + 8 * (noise(s, i, 1) - .5), z + 10 * (noise(s, i, 2) - .5)), 90 if s % 2 else -90, "Life", tag="LayerFish", School=s + 1)
layer.echo(180, lambda n: n["tag"] == "LayerRay" or n["attributes"].get("School") in (1, 3))
