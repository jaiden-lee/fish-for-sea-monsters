"""Unknown, 5000 to 8000 m. The end of the hole: broken gates, chains and stairs around a sleeping giant that looks like rock at first. Read layer_kit.py first."""
layer = Layer("Unknown", [
    ("Rock", "#183A44", "rock"), ("RockLight", "#27545E", "rock"), ("RockDark", "#0D2630", "rock"), ("Cut", "#7FA39C", "rock"), ("CutLight", "#BFD8C8", "studs"), ("CutDark", "#2C5058", "rock"), ("Moss", "#2F8F76", "studs"),
    ("Skin", "#1F6C69", "studs"), ("SkinLight", "#3A9182", "studs"), ("SkinDark", "#114349", "studs"), ("Belly", "#93CDB4", "studs"), ("Lid", "#2C8379", "studs"), ("Lit", "#7FE8BE", "studs"), ("Ink", "#031318", "plain"),
    ("Bone", "#EFE9CC", "studs"), ("BoneDark", "#BDB48E", "studs"), ("Gold", "#C39C4B", "studs"), ("GoldDark", "#82662F", "studs"), ("Iron", "#58787C", "studs"), ("IronLight", "#8AAAA6", "studs"), ("Pale", "#D9F2E2", "plain"), ("LitCut", "#8FDDBB", "rock")], OUT)
H, R = layer.H, layer.radius; GLOW = "#9CFFD6"

# ---- rock: an old stone shaft that crumbles into a cave
rock = Rock(layer, cell=4, reach=148); x, y, z = rock.x, rock.y, rock.z; X = np.abs(x); r = np.hypot(x, z); left = x < 0; phi = np.arctan2(X, -z)      # phi: 0 at the back, 1.57 at the sides
built = (rock.noise(44, 3) - .5) * .8 + (y + 200) / 260 > .2; edge = R(y)
big = lambda a, low: np.floor((a - low) / 8) * 8 + low + 4; bx, by, bz = big(x, -148), big(y, -H), big(z, -148)                       # blocks twice as big, so most of the wall is large flat faces
rock.fill(np.hypot(bx, bz) > R(by) + np.where(built, 0, 18 * (value_noise(bx, by, bz, 36) - .5)), "Rock"); rock.paint((rock.noise(40, 5) > .68), "RockLight"); rock.paint((rock.noise(44, 6) < .32), "RockDark")
rock.paint(built, "CutDark"); rock.fill(built & (np.floor(-y / 4) % 18 == 5) & (r > edge - 5), "Cut"); rock.fill(built & (np.floor(phi / .11) % 4 == 3) & (r > edge - 5) & (phi > .5), "Cut")      # bands and pillars
floor = np.maximum(-H + 3, -H + 5 + .16 * np.maximum(r - 30, 0) + 9 * (rock.noise(20, 7) - .4)); rock.fill((y < floor) & (r > layer.clear + 5) & ((X > 24) | (z < 0) | (z > 36)), "Rock")
STEP = -120                                                                   # height of the gate's doorstep. Stairs go down from it on both sides, all the way around to the bottom
rock.fill((y < STEP) & (y > STEP - 12 - 12 * rock.noise(12, 8)) & (r > edge - 30) & (X < 46), "Cut")
stair = np.floor((STEP - np.maximum(phi - .42, 0) * 92) / 4) * 4; gone = ~left & (phi > .72) & (phi < .98)
rock.fill((y < stair) & (y > stair - 14 - 10 * rock.noise(14, 9)) & (r > edge - 20) & (phi > .36) & (phi < 2.95) & ~gone, "Cut")
for y0, who, reach, seed in ((-26, left, 38, 1), (-92, ~left, 37, 2), (-168, left, 40, 3), (-232, ~left, 39, 4), (-300, left, 43, 5)):      # close to the camera, at the sides
    rock.fill((y < y0) & (y > y0 - 8 - 14 * rock.noise(12, seed + 20) - .7 * np.maximum(X - reach - 14, 0)) & who & (X > reach + 10 * rock.noise(9, seed + 30) + 8 * ((z > -9) | (z < -20))) & (z > -24) & (z < -4), "Rock")
for y0, who, mid, seed in ((-64, left, 40, 6), (-176, ~left, 38, 7), (-206, left, 34, 8)):      # and at the front, thicker toward the wall
    rock.fill((y < y0) & (y > y0 - 6 - 8 * rock.noise(12, seed + 20) - .8 * np.maximum(r - edge + 30, 0)) & who & (r > edge - 30 + 9 * rock.noise(9, seed + 30) + .02 * (z - mid) ** 2), "Rock")
SILL = -228                                                                    # a ruined gallery in the front wall, between the stairs: three windows to black water. One has collapsed
rock.fill((z > 40) & (X < 66) & (y < SILL) & (y > SILL - 10 - 14 * rock.noise(12, 40)) & (r > edge - 16), "Cut")
rock.fill((z > 40) & (X < 62) & (y >= SILL) & (y < SILL + 68 - 12 * (x > 30) * rock.noise(9, 41)) & (r > edge - 8), "CutDark")
for mx, tall in ((-40, 44), (0, 52), (40, 40)):
    d = np.abs(x * 95 / np.maximum(z, 60) - mx); arch = lambda half, high: (d < half) & (y >= SILL) & (y < SILL + high - 4 * np.floor(np.maximum(d - half + 8, 0) / 4)); rock.fill((z > 40) & arch(16, tall + 8) & (r > edge - 12) & (r < edge + 5), "Cut"); rock.carve((z > 40) & arch(11, tall))
rock.fill((z > 40) & (np.hypot(x - 40, (y - SILL) * 1.1) < 15 + 6 * rock.noise(9, 42)) & (r > edge - 8) & (r < edge + 16), "Rock")
ledge = (z > 40) & (X < 66) & (y < SILL) & (y > SILL - 5) & (r > edge - 17) & (r < edge + 5) | (X < 52) & (z < -60) & (y > STEP - 6) | (r > edge - 21) & (phi > .3) & (y <= STEP) & (phi < 2.95) & (y > stair - 5) & (y < stair)
rock.top("RockLight"); rock.top("Moss", 1, rock.noise(24, 11) > .66); rock.top("CutLight", 1, ledge & (y > -300)); rock.under("RockDark", 2)

# ---- two holes in the back wall, to black water with ruins far away
rock.carve((z < -56) & (X > 38) & (X < (25 - z) * (.72 + .1 * (rock.noise(16, 12) - .5))) & (y > STEP - 4 + 12 * rock.noise(12, 13)) & (y < -44 - np.maximum(X * 105 / (25 - z) - 66, 0) * 1.4 - 10 * rock.noise(14, 14)) & (r > edge - 1))
rock.carve((z < -60) & (X < (25 - z) * .84) & (y < -214 - .12 * X + 12 * rock.noise(16, 15)) & (y > floor + 4) & (r > edge - 8))

# ---- the gate, with a passage behind it
rock.fill((X < 46) & (z < -84) & (y < -38) & (y > STEP), "CutDark"); rock.carve((X < 24) & (z > -140) & (y < -52) & (y > STEP) & (z < -84))
for zg, half, tall in ((-82, 24, -52), (-106, 18, -60), (-126, 12, -72)):                 # three frames, each smaller
    rock.fill((np.abs(z - zg) < 6) & (X > half) & (X < half + 13) & (y > STEP) & (y < tall + 12), "Cut"); rock.fill((np.abs(z - zg) < 6) & (X < half + 13) & (y > tall) & (y < tall + 13), "Cut")
    rock.paint((np.abs(z - zg) < 6) & (X > half) & (X < half + 4) & (y > STEP) & (y < tall), "CutLight")
rock.fill((np.abs(z + 82) < 8) & (X < 45) & (y > -40) & (y < -32), "CutLight"); rock.carve((np.abs(z + 82) < 11) & (x > 8 - (y + 60) * .5) & (x < 26 + (y + 50) * .4) & (y > -54) & (y < -28))

MURAL = """.........|.........
.........|.........
.........|.........
.......|.|.........
.......|||.........
...................
.#...............#.
.##.............##.
..##..#######..##..
...#############...
...##oo#####oo##...
...#############...
....##.#.#.#.##....
......#######......"""                                                        # somebody carved a warning under the gate
rock.fill((X < 46) & (z < -86) & (y > -204) & (y < STEP - 8), "CutDark"); front = np.zeros(x.shape, bool); front[:, :, :-1] = (rock.v[:, :, :-1] > 0) & (rock.v[:, :, 1:] == 0)
for j, row in enumerate(MURAL.split("\n")):
    for i, m in enumerate(row):
        if m != ".": rock.paint(front & (np.abs(x - (i - 9) * 4 - 2) < 1) & (np.abs(y + 142 + j * 4) < 1.9) & (z < -80), {"|": "Gold", "#": "Cut", "o": "Lit"}[m])
rock.paint((np.abs(z + 77) < 2) & (np.abs(X - 30) < 2) & (y > STEP + 6) & (y < -62) & (np.floor(y / 4) % 4 != 1), "LitCut"); rock.paint((X < 25) & (z < -112) & (y <= STEP + 80) & (y > STEP - 5), "LitCut")      # runes, and light from the end of the passage
rock.prune()
for _ in range(3):                                                             # no loose cubes
    s = np.pad(rock.v > 0, 1, mode="edge"); near = sum(np.roll(s, d, a).astype(int) for a in range(3) for d in (-1, 1))[1:-1, 1:-1, 1:-1]; rock.carve(near < 3)

# ---- the sleeping giant. zf is how far its face reaches to the front
face = Rock(layer, cell=4, reach=148); x, y, z = face.x, face.y, face.z; X = np.abs(x); root = lambda a: np.sqrt(np.maximum(a, 0)); oval = lambda cx, cy, rx, ry: 1 - ((X - cx) / rx) ** 2 - ((y - cy) / ry) ** 2
head = oval(0, -290, 78, 88); zf = np.where(head > 0, -100 + 46 * root(head), -999); snout = oval(0, -303, 48, 25); mouth = -331 + 15 * (X / 58) ** 2; jaw = oval(0, -338, 62, 24)
zf = np.maximum(zf, np.where(snout > 0, -64 + 28 * root(snout), -999)); zf = np.where(y < mouth, np.maximum(np.minimum(zf, -56), np.where(jaw > 0, -64 + 24 * root(jaw), -999)), zf)
brow = -243 - .1 * X - .004 * X ** 2; on_brow = (np.abs(y - brow) < 7) & (X > 12) & (X < 64); socket = oval(37, -266, 23, 14) > 0; lips = (y - mouth < 3) & (y - mouth > -5) & (X < 58)
zf = zf + 9 * on_brow - 7 * (socket & ~on_brow) - 12 * lips; nostril = (np.abs(X - 14) < 4) & (np.abs(y + 294) < 4)
face.fill((x / 128) ** 2 + ((y + 352) / 118) ** 2 + ((z + 150) / 44) ** 2 < 1, "SkinDark"); face.paint(np.floor(np.hypot(x, y + 352) / 4) % 5 == 0, "Skin")      # its back, far in the dark
face.fill((z < zf) & (z > -120), "Skin"); face.paint(face.noise(24, 1) > .68, "SkinLight"); face.paint(face.noise(26, 2) < .3, "SkinDark")
face.paint(np.hypot(x - 37, y + 268) < 27, "SkinLight"); face.paint((snout > 0) & (y > mouth), "Lid"); face.paint((y < mouth) & (jaw > 0), "Belly"); face.paint(on_brow, "SkinLight"); face.paint(socket & ~on_brow, "SkinDark"); face.paint(lips, "Ink"); face.carve(nostril & (z > -50)); face.paint(nostril, "Ink")
face.paint((X < 9) & (y > -238) & (np.floor(y / 4) % 3 == 0), "SkinDark")
for s in (-1, 1):                                                              # horns. The left one broke off
    path = [Vector(p) for p in ((40, -218, -66), (54, -200, -58), (62, -178, -53), (60, -156, -50), (49, -138, -48), (36, -130, -48))][:4 if s < 0 else 6]
    for n in range(len(path) - 1):
        for t in range(6): c = path[n].lerp(path[n + 1], t / 6); face.fill((x - s * c.x) ** 2 + (y - c.y) ** 2 + (z - c.z) ** 2 < (11 - 1.5 * (n + t / 6)) ** 2, "BoneDark" if (n * 6 + t) % 4 == 3 else "Bone")
    for a, long in ((-8, 100), (14, 104), (36, 98)):                          # fins at the cheeks
        u, w = np.cos(math.radians(a)), np.sin(math.radians(a)); along, across = X * u + (y + 292) * w, -X * w + (y + 292) * u; face.fill((s * x > 0) & (along > 50) & (along < long) & (np.abs(across) < 11 * (1 - (along - 50) / 62)) & (np.abs(z + 78) < 5), "SkinLight")
both = rock.v; rock.v = np.where(face.v > 0, face.v, rock.v)               # built as one, so nothing is made where the giant touches the rock
rock.build("Rock"); rock.v = both

# ---- things
def oval_ring(p, color, light, n, rad, thick, deep, skip=(), sx=1.):
    for i in range(n):
        if i in skip: continue
        a = 360 / n * i; p.block(light if i % 3 == 0 else color, turn(0, 0, a) @ Vector((0, rad, 0)), (2 * rad * math.tan(math.pi / n) + thick * .35, thick, deep), roll=a, solid=False)
p = layer.piece("Link")                                                         # 22 tall, so links sit 14 apart
for s in (-1, 1): p.block("Iron", (s * 5.5, 0, 0), (3.2, 12, 3.2), solid=False).block("IronLight", (0, s * 9.2, 0), (8, 3.2, 3.2), solid=False).block("Iron", (4.2 * s, 6.8, 0), (3.6, 3.6, 3.1), solid=False).block("Iron", (4.2 * s, -6.8, 0), (3.6, 3.6, 3.1), solid=False)
p = layer.piece("BigRing"); oval_ring(p, "Cut", "CutLight", 18, 25, 7, 6, (4, 5, 6)); oval_ring(p, "GoldDark", "Gold", 18, 21, 2, 7, (3, 4, 5, 6))
p = layer.piece("Cuff"); oval_ring(p, "Gold", "GoldDark", 8, 11, 5, 8)
p = layer.piece("NoseRing"); oval_ring(p, "Gold", "GoldDark", 12, 7.5, 2.8, 2.8)
p = layer.piece("LidClosed")                                                    # x is outward
for i, (a, h) in enumerate(((-15, 8), (-9, 13), (-3, 15), (3, 15), (9, 13), (15, 8))): p.block("Lid", (a, 1, 0), (6, h, 7 + h * .3), solid=False).block("Ink", (a, -h / 2 + 1, .4), (6, 3, 7.4 + h * .3), solid=False)
for a in (-14, -5, 5, 14): p.block("Ink", (a, -9 + abs(a) * .15, 2), (2, 5, 5), roll=a * 1.6, solid=False)
p = layer.piece("LidOpen")
for a, h in ((-15, 5), (-9, 8), (-3, 9), (3, 9), (9, 8), (15, 5)): p.block("Lid", (a, 5, 0), (6, h, 10 + h * .3), solid=False).block("Lit", (a, 5 - h / 2, .4), (6, 1.6, 10.6 + h * .3), solid=False).block("Lit", (a, -8 + abs(a) * .16, 0), (6, 4, 9), solid=False)
p = layer.piece("Tusk"); p.block("Bone", (0, 5, 0), (9, 11, 8), solid=False).block("Bone", (.8, 13, 0), (6.4, 7, 6), solid=False).block("Bone", (1.6, 18, 0), (3.6, 5, 3.6), solid=False)
p = layer.piece("Tooth"); p.block("Bone", (0, -2.5, 0), (6.4, 6, 5), solid=False).block("Bone", (0, -6.5, 0), (3.6, 4, 3), solid=False)
p = layer.piece("Lantern"); p.block("GoldDark", (0, 5, 0), (1.4, 10, 1.4), solid=False).block("Gold", (0, .6, 0), (4, 1.2, 4), solid=False).block("Gold", (0, 10.2, 0), (4.4, .9, 4.4), solid=False).block("Gold", (0, 15.4, 0), (5, 1.2, 5), solid=False).block("GoldDark", (0, 16.6, 0), (2.4, 1.6, 2.4), solid=False)
for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)): p.block("GoldDark", (a * 1.9, 12.8, b * 1.9), (.7, 4.6, .7), solid=False)
p = layer.piece("Column"); p.block("CutDark", (0, 2, 0), (15, 4, 15), solid=False).block("Cut", (0, 13, 0), (10, 18, 10), solid=False).block("CutLight", (0, 23, 0), (11.4, 2.4, 11.4), solid=False).block("Cut", (-.8, 29, .6), (9.6, 10, 9.6), yaw=9, solid=False).block("CutDark", (-2.6, 36, -1), (5, 5, 6), yaw=9, solid=False)
p = layer.piece("Fallen"); p.block("Cut", (0, 4.6, 0), (24, 10, 10), roll=5, solid=False).block("CutLight", (11, 5.4, 0), (3, 12, 12), roll=5, solid=False).block("CutDark", (-20, 3.4, 3), (9, 9, 9), yaw=24, roll=20, solid=False)
p = layer.piece("SeaLily")                                                      # a living fossil: a stalk with a crown of arms
for i in range(4): p.block("BoneDark", (.8 * math.sin(i * 1.3), 2.5 + i * 4.6, 0), (1.5, 5, 1.5), roll=5 * math.cos(i * 1.3), solid=False)
for i in range(6): q = turn(i * 60); p.block("Lit", Vector((0, 20, 0)) + q @ Vector((2.6, 1.4, 0)), (1.5, 7, 1.7), yaw=i * 60, roll=-34, solid=False).block("Moss", Vector((0, 20, 0)) + q @ Vector((5.6, 6, 0)), (1.3, 5.4, 1.5), yaw=i * 60, roll=-10, solid=False)
p = layer.piece("Tubes")
for a, b, h in ((0, 0, 9), (3, 1.4, 6), (-2.8, 1.8, 7), (.8, -2.8, 4.6)): p.block("Moss", (a, h / 2, b), (2.4, h, 2.4), solid=False).block("Lit", (a, h + .4, b), (2.9, 1, 2.9), solid=False)
p = layer.piece("GhostFish"); p.block("Pale", (0, 0, 0), (1, 1.8, 3.6), solid=False).block("Lit", (0, 0, 2.6), (.6, 2.2, 1.8), solid=False).block("Ink", (0, .3, -1.1), (1.12, .7, .7), solid=False)      # looks toward -Z
p = layer.piece("Seal")                                                         # the floor under the line, a carved ring
for i in range(-4, 6):
    w = 72 if i > 0 else 2 * math.sqrt(38 ** 2 - (i * 8) ** 2); p.block("CutDark", (0, -3, i * 8), (w, 4, 8), solid=False)
for n, rad, c, w in ((24, 33, "Cut", 4), (16, 20, "Gold", 2.4), (8, 8, "Lit", 2)):
    for i in range(n): a = 360 / n * i; p.block(c, turn(a) @ Vector((0, -1, rad)), (rad * 6.283 / n * .86, 2, w), yaw=a, solid=False)

# ---- the giant's face
layer.place("LidClosed", (-37, -266, -58), group="Giant"); layer.place("LidOpen", (37, -266, -60), group="Giant", tag="GiantLid")
layer.native("Eye", (31, 6.4, 6), (37, -268.4, -59), GLOW, material="Neon", group="Giant", tag="LayerPulse", shadow=False); layer.native("Pupil", (4, 6.4, 6), (31, -268.4, -58.6), "#03211F", group="Giant", shadow=False)
layer.place("NoseRing", (19, -304, -36), group="Giant", rot=turn(24, 6))
for a in (-1, 1): layer.place("Tusk", (a * 35, -333, -45), 0 if a > 0 else 180, group="Giant")
for a in (-22, -12, 12, 22): layer.place("Tooth", (a, -326 + abs(a) * .1, -44 - abs(a) * .1), group="Giant")
layer.place("Seal", (0, -H, 0), group="Giant")

# ---- chains. They start behind the rock at the top. Above 0 they would stick out into The Void
def chain(points, group="Chains", **kw):
    """Links along a line through these points."""
    pts = [Vector(q) for q in points]; walk = 0; n = 0
    for a, b in zip(pts, pts[1:]):
        d = (b - a).normalized(); rot = d.to_track_quat("Y", "X").to_matrix(); L = (b - a).length
        while walk <= L: layer.place("Link", a + d * walk, group=group, rot=rot @ turn(90 * (n % 2) + 20)); walk += 14; n += 1
        walk -= L
chain(((-46, -12, -52), (-46, -98, -52))); chain(((68, -12, -64), (70, -60, -62)))
chain(((84, -110, -50), (76, -140, -50), (62, -164, -50))); chain(((-47, -200, -15), (-47, -262, -15)))
chain(((-30, -12, 66), (-38, -70, 62), (-34, -150, 64))); chain(((44, -40, 58), (40, -130, 62)))      # behind the camera
layer.place("Cuff", (61, -168, -51.5), group="Giant", rot=turn(0, 90) @ turn(0, 0, 0)); layer.place("BigRing", (70, -94, -60), group="Chains", rot=turn(-22, 0, 12))

# ---- scattered over the ledges
for a, h, out in ((-20, SILL, 11), (20, SILL, 11), (-14, STEP, 20), (14, STEP, 20)): q = Vector((a, h - .5, math.sqrt(float(R(h)) ** 2 - a * a) - out)); layer.place("Lantern", q, 0, "Ruins"); layer.native("Flame", (3, 4, 3), q + Vector((0, 12.8, 0)), GLOW, material="Neon", group="Ruins", tag="LayerPulse", shadow=False)
for side in (-1, 1):                                                            # lamps along the stairs, still burning
    for i in list(range(8)) + [9, 11, 13]:
        a = .5 + i * .15; top = math.floor((STEP - max(a - .42, 0) * 92) / 4) * 4; q = Vector((side * math.sin(a), 0, -math.cos(a))) * (float(R(top)) - 13) + Vector((0, top - .5, 0))
        if side > 0 and .66 < a < 1.04: continue
        layer.place("Lantern", q, 360 * noise("l", i), "Ruins"); layer.native("Flame", (3, 4, 3), q + Vector((0, 12.8, 0)), GLOW, material="Neon", group="Ruins", tag="LayerPulse", shadow=False)
for a, b, c, w in ((-74, -190, -185, 8), (88, -206, -205, -14), (-150, -190, -230, 20), (160, -200, -240, -10), (-84, -300, 200, 24), (16, -300, 215, 0), (100, -310, 205, -24)): 
    for (dx, dy), size, color in (((-21, 75), (13, 150, 12), "#2C5058"), ((21, 61), (13, 122, 12), "#2C5058"), ((-21, 152), (18, 5, 15), "#3F6A6E"), ((21, 124), (18, 5, 15), "#3F6A6E"), ((-14, 160), (40, 12, 12), "#2C5058")): layer.native("FarGate", size, Vector((a, b + dy, c)) + turn(w) @ Vector((dx, 0, 0)), color, turn(w), group="Far", shadow=False)
low = rock.y < -334
for i, q in enumerate(rock.spots(8, 26, low & ((np.abs(rock.x) > 60) | (rock.z > 30) & (np.hypot(rock.x, rock.z) > 64)) & ((rock.z < 0) | (rock.z > 30)), 5)): layer.place(("Column", "Fallen")[i % 2], q - Vector((0, 1.5, 0)), 360 * noise("c", i), "Ruins")
lamps = [p["pos"] for p in layer.placed if p["name"].startswith("Lantern")]
for i, q in enumerate(rock.spots(22, 11, (np.abs(rock.z) > 6) & (np.hypot(rock.x, rock.z) > 40) & (rock.y < -50) & ~((np.abs(rock.x) < 70) & (rock.y < -200) & (rock.z < -28)) & ~((np.abs(rock.x) < 30) & (rock.y > -200) & (rock.z < 0)), 8)):
    if all((q - o).length > 10 for o in lamps): layer.place("SeaLily" if i % 2 else "Tubes", q, 360 * noise("s", i), "Life", tag="LayerSway" if i % 2 else None)
for s, (a, b, c, n) in enumerate(((-34, -70, -56, 9), (50, -236, -40, 9), (-52, -212, -36, 8))):
    for i in range(n): layer.place("GhostFish", (a + 18 * (noise(s, i) - .5), b + 9 * (noise(s, i, 1) - .5), c + 12 * (noise(s, i, 2) - .5)), 90 if s % 2 else -90, "Life", tag="LayerFish", School=s + 1)
layer.native("Beyond", (22, 44, 1), (0, -98, -140), GLOW, material="Neon", group="Gate", tag="LayerPulse", shadow=False)
for i in range(7): w = .9 + .35 * i; layer.native("Breath", (w, w, w), (-14 - 4 * noise("b", i) - i * 2.2, -290 + i * 9, -36 - i), "#C8FFE6", turn(i * 25), transparency=.45, group="Life", tag="LayerFloat", shadow=False)
layer.echo(180, lambda n: n["attributes"].get("School") in (1, 2))
far = [n["pos"] for n in layer.natives if n["name"] == "FarGate"]; layer.shell(max(max(abs(q.x) for q in far), 150) + 26, min(q.z for q in far) - 16, max(max(q.z for q in far) + 16, 150), "#02161C")      # behind the far ruins
VIEWS = [dict(file="eye.png", y=-H * .72), dict(file="deep.png", y=-H * .95), dict(file="gate.png", y=-H * .28)]
