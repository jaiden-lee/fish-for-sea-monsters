"""Beacon Falls: a ring island around the fishing hole, from the blueprint in docs/concept_art/map/beacon-falls/.

Center of the hole is 0, 0, 0. North is -Z. The water surface is Y 0. Stations start in the east and go clockwise, one every 60 degrees.
"""
PALETTE = [("Grass", "#8EE03C", "studs"), ("GrassSide", "#57BD38", "studs"), ("Leaf", "#48D05A", "studs"), ("LeafDark", "#12A56E", "studs"), ("Rock", "#4C80AB", "rock"),
           ("RockLight", "#66A0C8", "rock"), ("RockDark", "#38658F", "rock"), ("Sand", "#FFDC82", "faint"), ("SandSide", "#F2B552", "studs"), ("Planks", "#E48F43", "planks"),
           ("Beam", "#C06E2E", "studs"), ("BeamDark", "#8E4A24", "studs"), ("Foam", "#F5FFFA", "plain"), ("Red", "#FF3D3D", "studs"), ("White", "#FFF6E9", "studs"),
           ("Blue", "#2E7DFF", "studs"), ("Navy", "#1B2F6B", "studs"), ("Pink", "#FF5F9E", "plain"), ("PinkDeep", "#F2307F", "plain"), ("Rope", "#F5D084", "plain"),
           ("Iron", "#4A5590", "studs"), ("Stone", "#A2C0D4", "studs"), ("Trunk", "#CF7D3C", "studs"), ("TrunkDark", "#A8602C", "studs"), ("Butter", "#FFCE38", "plain"),
           ("Water1", "#1A86DE", "studs"), ("Water2", "#27B0F2", "studs"), ("Water3", "#4FDDF7", "studs"), ("Water4", "#F1FBFD", "studs"), ("Water5", "#AACDE6", "studs")]
WATER = dict(shallow="#2BE8E0", open="#0A93D6", deep="#053A78", falls="#4FE6F5", foam="#F5FFFA", gold="#FFCE38", amber="#FFAA2B")
PLAYERS = ["#F59A55", "#FF86B8", "#F4C95D", "#5B9BE8", "#A77BE0", "#E85D5D"]       # orange, pink, yellow, blue, purple, red
kit = Kit("BeaconFalls", PALETTE, OUT); kit.floor = -2.5       # players wade at this height
sin, cos, rad = math.sin, math.cos, math.radians
TOP, PATH = 8.4, 8.0                       # grass, sand
def polar(r, a, y=0.): return (r * cos(rad(a)), y, r * sin(rad(a)))
def station_of(x, z):
    """Distance outward and sideways from the nearest station's middle line."""
    a = round(math.degrees(math.atan2(z, x)) / 60) * 60; return x * cos(rad(a)) + z * sin(rad(a)), -x * sin(rad(a)) + z * cos(rad(a))

# ---- land
ground = Ground(130, -3.)
def coarse(v, s=2): return math.floor(v / s) * s + s / 2
FALLS = (14, 23)                           # both rivers are 9 studs wide, at X 14 to 23 and -23 to -14
def in_river(x): return FALLS[0] < abs(x) < FALLS[1]

def ring(x, z, h, c):
    r = math.hypot(coarse(x), coarse(z)); out, side = station_of(x, z)
    if 60 <= r <= 100:
        if 73 <= r <= 87 or abs(side) < 6: return PATH, "Sand"
        return TOP, "Grass"
    k = (coarse(x, 4), coarse(z, 4)); n = noise("ledge", *k); r4 = math.hypot(*k)
    if 100 < r <= 105 and abs(side) > 9 and r4 < 103.5 and n > .35: return (2., 3.6, 5.2)[int(n * 97) % 3], "Rock"
    if 57 < r < 60 and abs(side) > 8 and n > .55 and not (z < 0 and abs(abs(x) - 18.5) < 7): return (1.2, 2.8, 4.4)[int(n * 97) % 3], "Rock"
ground.fill(ring)

def plaza(x, z, h, c):
    if abs(x) < 31 and 85 < z < 113:
        corner = abs(x) > 27 and z > 107 or abs(x) > 29
        return (TOP, "Grass") if corner else (PATH, "Sand")
    if abs(x) < 6 and 113 < z < 127: return PATH - 1.4 * (int((z - 113) // 2) + 1), "Stone"            # steps out of the sea
    k = (coarse(x, 4), coarse(z, 4)); n = noise("shore", *k)
    if abs(k[0]) < 35 and 85 < k[1] < 117 and abs(x) > 6 and np.isnan(h) and n > .3: return (2., 3.6, 5.2)[int(n * 89) % 3], "Rock"
ground.fill(plaza)

PROFILE = [22, 26, 27, 30, 34, 33, 30, 30, 29, 28, 25]      # one height per 6 studs, from west to east
def headland(x, z, h, c):
    r = math.hypot(coarse(x), coarse(z)); out, side = station_of(x, z)
    if not (abs(x) < 33 and -118 < z < -85): return
    if 27 < x < 33 and z < -86:                                                                       # the stairs up to the lighthouse
        i = int((-86 - z) // 2); return (30., "Stone") if i >= 14 else (round(TOP + (30 - TOP) * (i + 1) / 15, 2), "Stone")
    if r < 87.5: return
    if in_river(x) and z > -87: return
    if in_river(x) and z > -97: return 22.6, "RockDark"                                               # the river before it falls
    if 12 < abs(x) < 25 and z > -97: return 25., "Grass"
    if -1 < x < 27 and z < -95: return 30., "Stone" if abs(x - 9) < 9 and abs(z + 104) < 9 else "Grass"
    if 25 <= x <= 27: return 24. + 3 * (noise("t", coarse(z, 4)) > .5), "Grass"
    n = noise("hill", coarse(x, 4), coarse(z, 5)); top = PROFILE[int((x + 33) // 6)]
    step = 0 if z < -99 else 6 if z < -94 else 13 if z < -90 else 18                                   # terraces toward the hole
    return max(TOP + 1.6, top - step - round(n * 3)), "Grass"
ground.fill(headland)
def river(x, z, h, c):
    if in_river(x) and -87 < z < -56 and not np.isnan(h): return 6., "RockDark"
ground.fill(river)

def side(x, z, top, color):
    a, b = coarse(x, 4), coarse(z, 4); lip = (.9, 1.6, 2.4, 1.6)[int(noise("lip", a, b) * 4)]; rock = [(int(d), ("Rock", "Rock", "RockLight", "RockDark")[int(noise("rock", a, b, d) * 4)]) for d in (3, 7, 13, 21, 60)]
    if color == "Grass": return [(lip, "GrassSide")] + rock
    if color == "Sand": return [(1., "SandSide")] + rock
    return [(1.2, color)] + rock if color == "Stone" else [(60, color)] if color == "RockDark" else rock
def sector(x, z):
    if abs(x) < 33 and z < -85.5: return f"Headland{1 + int((x + 33) // 11)}{'North' if z < -99 else 'South'}"
    if abs(x) < 35 and z > 85: return f"Plaza{'West' if x < 0 else 'East'}"
    return f"Island{1 + int(math.degrees(math.atan2(z, x)) % 360 // 22.5):02d}"
ground.cut(kit, sector, side)
for n in list(kit.pieces): kit.place(n, group="Island")

# ---- docks and pens
p = kit.piece("CastDeck")                  # 18 x 12, the tip points to the hole at -X
p.block("Planks", (0, 7.55, 0), (18, 1, 12))
for z in (-5, 5): p.block("Beam", (.4, 6.7, z), (17, .8, 1))
for x in (-7.5, 0):
    for z in (-5, 5): p.block("BeamDark", (x, 2.2, z), (1.4, 10.2, 1.4))
for z in (-5.3, 5.3): p.block("BeamDark", (-8.2, 8.7, z), (1.4, 1.4, 1.4)).block("BeamDark", (4, 8.7, z), (1.4, 1.4, 1.4))
p = kit.piece("LinkDeck")                  # from the island to the pen
p.block("Planks", (0, 7.55, 0), (10, 1, 12))
for z in (-5, 5): p.block("Beam", (0, 6.7, z), (10, .8, 1)).block("BeamDark", (1.5, 2.2, z), (1.4, 10.2, 1.4))
p = kit.piece("Pontoon")
p.block("Beam", (0, 6.2, 0), (3.6, 2.8, 24)).block("Planks", (0, 7.8, 0), (4, .4, 24))
for z in (-7, 7): p.block("BeamDark", (0, 6.3, z), (4.1, 3.3, 1))
p = kit.piece("PenFloat"); p.block("White", (0, 0, 0), (1.8, 2, 4), solid=False)
p = kit.piece("PenPost")
p.block("BeamDark", (0, 5.8, 0), (3.4, 9.6, 3.4)).block("Rope", (0, 9.2, 0), (3.7, .9, 3.7), solid=False)
p = kit.piece("Lantern")                   # the arm reaches toward -X
p.block("BeamDark", (0, 5, 0), (1.6, 10, 1.6)).block("Stone", (0, .4, 0), (2.6, .8, 2.6)).block("Beam", (-1.8, 9.2, 0), (6, 1, 1.2)).block("Rope", (0, 6.4, 0), (1.9, 1.3, 1.9), solid=False)
p.block("BeamDark", (-1.5, 7.7, 0), (.7, 2.6, .7), roll=45).block("Navy", (-3.9, 8.3, 0), (1.9, .5, 1.9)).block("Navy", (-3.9, 6.1, 0), (1.9, .4, 1.9)).block("Navy", (-3.9, 8.7, 0), (.4, .5, .4))
for x in (-.75, .75):
    for z in (-.75, .75): p.block("Navy", (-3.9 + x, 7.2, z), (.25, 1.9, .25))

for i, color in enumerate(PLAYERS):
    a = i * 60; yaw = -a; g = f"Station{i + 1}"; at = lambda r, s=0., y=0.: Vector((r * cos(rad(a)) - s * sin(rad(a)), y, r * sin(rad(a)) + s * cos(rad(a)))); rot = turn(yaw)
    kit.place("CastDeck", at(55), yaw, g); kit.place("LinkDeck", at(102), yaw, g)
    kit.native("ToeStripe", (2, .2, 12), at(47, 0, 8.15), color, rot, collide=True, group=g, Station=i + 1)
    for s in (-5.3, 5.3): kit.native("PostCap", (1.6, .6, 1.6), at(46.8, s, 9.7), color, rot, collide=True, group=g)
    kit.place("Lantern", at(67, 8.5, TOP), yaw, g); kit.native("Light", (1.3, 1.8, 1.3), at(63.1, 8.5, TOP + 7.2), WATER["amber"], rot, material="Neon", group=g, shadow=False, tag="MapLantern")
    kit.native("NumberSign", (.3, 2.6, 2.6), at(66, 8.5, TOP + 3.6), color, rot, group=g, tag="MapNumber", Station=i + 1)
    for s in (-3.2, 3.2): kit.native("Ladder", (2, 10.4, .6), at(50 + 0, s * 2.03, 2.8), "#C06E2E", rot, collide=True, group=g, tag="MapLadder")
    kit.native("PenStep", (2.5, 1.3, 8), at(110.2, 0, 6.05), "#E48F43", rot, collide=True, group=g)
    kit.native("Ramp", (8, 2.6, 4.5), at(111.25, 0, 6.7), "#E48F43", turn(yaw - 90), shape="Wedge", transparency=1., collide=True, group=g, shadow=False)      # walk out of the pen
    for k in range(4): kit.native("PenFloor", (56, 1, 23.2), at(135, 0, 4.9), WATER["shallow"], turn(yaw + 45 * k), collide=True, group=g, shadow=False)
    for k in range(8):
        w = a + 45 * k; c = at(135); d = Vector((cos(rad(w)), 0, sin(rad(w)))); t = Vector((-d.z, 0, d.x))
        kit.place("Pontoon", c + d * 28 + Vector((0, -.08 * (k % 2), 0)), -w, g)
        if k != 4:
            for s in (-6, 6): kit.place("PenFloat", c + d * 30.8 + t * (s + 2 * noise("f", i, k, s) - 1) + Vector((0, 5.1, 0)), -w, g, tag="MapFloat")
        e = Vector((cos(rad(w + 22.5)), 0, sin(rad(w + 22.5)))) * 30.3
        kit.place("PenPost", c + e, -(w + 22.5), g); kit.native("PostCap", (3.6, 1.6, 3.6), c + e + Vector((0, 11.4, 0)), color, turn(-(w + 22.5)), collide=True, group=g)

# ---- bridges over the two rivers
p = kit.piece("Bridge")                    # you walk along X
p.block("Planks", (0, 8.35, 0), (12, .5, 13))
for x in (-6.75, 6.75): p.block("Beam", (x, 8.1, 0), (1.5, .4, 13))
for z in (-6, 6):
    p.block("BeamDark", (0, 11.3, z), (13, .6, .8)).block("Beam", (0, 9.9, z), (12, .4, .5))
    for x in (-6, 0, 6): p.block("BeamDark", (x, 10, z), (1, 3.2, 1))
for x in (-18.5, 18.5): kit.place("Bridge", (x, 0, -78.5), 0, "Falls")

# ---- the lighthouse. Its floor is Y 30, and it ends at 65.5
p = kit.piece("Lighthouse")
for i, w in enumerate((14, 13, 12, 11)): p.block("Red" if i % 2 == 0 else "White", (0, 2.75 + i * 5, 0), (w, 5.5 if i == 0 else 5, w))
p.block("Navy", (0, 21.6, 0), (15, 1.2, 15)).block("Stone", (0, .5, 0), (15.6, 1, 15.6))
for x in (-1, 1):
    p.block("Navy", (x * 7, 23.4, 0), (.5, 2.4, 14.5)).block("Navy", (0, 23.4, x * 7), (14.5, 2.4, .5))
    for z in (-1, 1): p.block("Navy", (x * 4.6, 25.2, z * 4.6), (.9, 6, .9))
p.block("Red", (0, 28.8, 0), (13, 1.4, 13)).block("Red", (0, 30.4, 0), (10, 1.8, 10)).block("Red", (0, 32.2, 0), (6.5, 1.8, 6.5)).block("Red", (0, 34.3, 0), (2, 2.4, 2))
p.block("BeamDark", (0, 3.3, 7.1), (4, 5.6, .5)).block("Butter", (1.2, 3.2, 7.4), (.4, .6, .3)).block("Stone", (0, 6.4, 7.1), (5, .7, .8))
for y in (13, 18): p.block("Navy", (0, y, 6.05 if y == 13 else 5.55), (2, 2.4, .4))
LIGHT = (9, 30, -104); kit.place("Lighthouse", LIGHT, 0, "Lighthouse")
kit.native("Lens", (5, 5, 5), (9, 55, -104), WATER["gold"], material="Neon", group="Lighthouse", shadow=False, tag="MapLens")
for s in (-1, 1): kit.native("Beam", (70, 2.4, 2.4), (9 + s * 38, 55, -104), WATER["gold"], material="Neon", transparency=.86, group="Lighthouse", shadow=False, tag="MapBeam", Side=s)
p = kit.piece("Fence")                     # 8 studs along X
for x in (-3.5, 3.5): p.block("BeamDark", (x, 1.7, 0), (.9, 3.4, .9))
for y in (1.4, 2.7): p.block("Beam", (0, y, 0), (7.4, .5, .5))
for x, z, yaw in ((3, -95.8, 0), (11, -95.8, 0), (22, -95.8, 0), (-.3, -100, 90), (-.3, -108, 90)): kit.place("Fence", (x, 30, z), yaw, "Lighthouse")

# ---- stalls. Red sells rods. What the blue one is for isn't decided yet
def stall(name, stripe):
    p = kit.piece(name)                    # the open side faces -Z, to the hole
    p.block("Planks", (0, .2, 0), (17, .4, 13)).block("Planks", (0, 5, 5.6), (16, 9.6, .8))
    for x in (-7.5, 7.5): p.block("BeamDark", (x, 5.2, -5.4), (1.2, 10, 1.2)).block("BeamDark", (x, 5.7, 5.4), (1.3, 11, 1.3)).block("Planks", (x, 2.2, 1), (.7, 3.8, 9))
    p.block("Beam", (0, 2.1, -4.8), (13.8, 3.6, 2.4)).block("Planks", (0, 4.2, -4.9), (14.6, .6, 3.2)).block("BeamDark", (0, 6.3, 4.6), (13, .5, 1.6)).block("BeamDark", (0, 10.4, -5.4), (16, .9, .9))
    for i in range(9): p.block(stripe if i % 2 == 0 else "White", (-8 + 2 * i, 11.3, -.3), (2, .7, 15.4), pitch=-8); p.block(stripe if i % 2 == 0 else "White", (-8 + 2 * i, 9.5, -7.75), (2, 1.8, .5))
    return p
p = stall("RodStall", "Red")
for i, c in enumerate(("Red", "Butter", "Navy", "Blue")): p.block(c, (-4.5 + i * 3, 3.4, 4.7), (.5, 5.6, .5), roll=6).block("Beam", (-4.5 + i * 3 - .55, 7.9, 4.7), (.3, 3.6, .3), roll=6)
for x, c in ((-5, "Red"), (-3.4, "Blue"), (4.6, "Butter")): p.block(c, (x, 5.1, -4.9), (1.2, .8, 1.2)).block("White", (x, 5.8, -4.9), (1.2, .6, 1.2))
p = stall("BlueStall", "Blue")
for x, c in ((-5.2, "Pink"), (-3.4, "LeafDark"), (3.2, "Butter"), (5, "Blue")): p.block(c, (x, 5.2, -4.8), (1.3, 1.5, 1.3)).block("BeamDark", (x, 6.1, -4.8), (1, .4, 1))
for x in (-4, 0, 4): p.block("Rope", (x, 7, 4.5), (2.2, .9, 1.4))
kit.place("RodStall", (-19.5, PATH, 99.5), -112, "Market"); kit.place("BlueStall", (19.5, PATH, 99.5), 112, "Market")      # goods face the spawn
p = kit.piece("Crate")
p.block("Planks", (0, 1.5, 0), (3, 3, 3))
for x in (-1.35, 1.35):
    for z in (-1.35, 1.35): p.block("BeamDark", (x, 1.5, z), (.5, 3.2, .5))
p = kit.piece("Arch")                      # frames the view over the hole
for x in (-9, 9): p.block("BeamDark", (x, 6.5, 0), (1.8, 13, 1.8)).block("Stone", (x, .5, 0), (3, 1, 3)).block("Rope", (x, 8.5, 0), (2.1, 1.4, 2.1), solid=False)
p.block("Beam", (0, 13.4, 0), (24, 1.4, 1.6))
for x, z, yaw in ((-14, 110, 12), (-17.6, 110.4, -8), (14.2, 110.2, 30), (12.5, 87.6, 8), (-12.8, 87.4, -14)): kit.place("Crate", (x, PATH, z), yaw, "Market")
kit.place("Crate", (-15.6, PATH + 3.1, 110.2), 40, "Market")
kit.place("Arch", (0, PATH, 111), 0, "Market")

# ---- plants and rocks, in small groups at bends and landmarks. The stretches between stay empty
p = kit.piece("PalmTrunk")                 # leans toward +X
LEAN = [0, .3, .7, 1.3, 2.1, 3.1, 4.2]
for i, x in enumerate(LEAN): p.block("Trunk" if i % 2 else "TrunkDark", (x, 1.2 + i * 2.3, 0), (2.5 - i * .1, 2.4, 2.5 - i * .1), yaw=i * 9 % 20)
p = kit.piece("PalmCrown")                 # its middle is where it sways
for i in range(7):
    a = i * 360 / 7 + 8; r = turn(a); up = i % 2
    for k, (d, y, w, tilt) in enumerate(((2.2, .9, 2.6, 12), (5.6, .7, 3.4, -18), (8.6, -1.2, 2.6, -46))):
        p.block("Leaf" if up else "LeafDark", r @ Vector((d, y + up * .5, 0)), (3.9, .7, w), yaw=a, roll=tilt, solid=False)
p.block("Leaf", (0, .5, 0), (2.4, 1.2, 2.4), solid=False)
for x, z in ((.9, .9), (-.9, .5), (.2, -1.1)): p.block("BeamDark", (x, -.5, z), (1.2, 1.2, 1.2), solid=False)
def palm(x, y, z, lean):
    kit.place("PalmTrunk", (x, y, z), lean, "Plants"); kit.place("PalmCrown", Vector((x, y + 16.6, z)) + turn(lean) @ Vector((4.4, 0, 0)), lean * 1.7, "Plants", tag="MapPalm")
p = kit.piece("Rocks")
p.block("Rock", (0, 1.6, 0), (4, 3.6, 3.6), yaw=10).block("RockLight", (2.8, .8, 1.2), (3, 2, 2.8), yaw=-18).block("RockDark", (-1.6, .6, 2.2), (2.2, 1.6, 2), yaw=30)
p = kit.piece("Flowers")
for i in range(5): a = i * 72; p.block("Leaf" if i % 2 else "LeafDark", turn(a) @ Vector((1.3, .5, 0)), (2.4, .4, 1.4), yaw=a, roll=24, solid=False)
for x, y, z, c in ((0, 2, 0, "Pink"), (1.7, 1.5, 1, "PinkDeep"), (-1.2, 1.3, 1.4, "Pink")):
    p.block("LeafDark", (x, y / 2, z), (.35, y, .35), solid=False).block(c, (x, y, z), (1.9, .4, .8), yaw=20, solid=False).block(c, (x, y + .02, z), (.8, .4, 1.9), yaw=20, solid=False).block("Butter", (x, y + .35, z), (.5, .5, .5), solid=False)
p = kit.piece("Vine")                      # hangs on a cliff that faces +Z
for x, l in ((-.55, 9), (.5, 6)): p.block("Leaf" if x > 0 else "LeafDark", (x, -l / 2, .25), (1, l, .5), solid=False)
for x, y in ((-.4, -1.6), (.5, -3.4), (-.5, -5.4), (.4, -.6)): p.block("PinkDeep" if x > 0 else "Pink", (x, y, .6), (.9, .9, .5), solid=False)

for a, r, lean in ((18, 93, -30), (41, 94, 60), (138, 94, 100), (162, 93, 210), (200, 93, 160), (222, 94, 250), (318, 94, 30), (340, 93, 20)): x, _, z = polar(r, a); palm(x, TOP, z, lean)
palm(-29, TOP, 109.5, 160); palm(29, TOP, 109.5, 20)
palm(-29, 22, -108, 200); palm(-9, 30, -113, 120); palm(24, 30, -98.5, 330)
for a, r, yaw in ((22, 95, 0), (45, 66, 40), (134, 96, 90), (158, 66, 130), (196, 95, 200), (322, 95, 60), (344, 66, 300)): x, _, z = polar(r, a); kit.place("Rocks", (x, TOP - .2, z), yaw, "Plants")
for a, r, yaw in ((15, 92.5, 0), (25, 91.5, 70), (47, 69, 20), (75, 66, 10), (105, 66, 200), (132, 92, 80), (155, 68, 0), (165, 91, 50), (203, 91, 120), (225, 90.5, 0), (315, 91, 30), (336, 91, 300)): x, _, z = polar(r, a); kit.place("Flowers", (x, TOP, z), yaw, "Plants", tag="MapFlowers")
for x, z, yaw in ((-28.6, 108.6, 0), (28.6, 108.8, 90), (-30, 90, 40), (30, 90, 10)): kit.place("Flowers", (x, TOP, z), yaw, "Plants", tag="MapFlowers")

for x in (-24, -13, 13, 24): kit.place("Vine", (x, 25, -87), 0, "Plants", tag="MapVine")

# invisible ramps over the stairs, so walking up is smooth. A wedge is high at +Z, so these are turned around
kit.native("Ramp", (6, 21.6, 30), (30, 19.2, -99), "#A2C0D4", turn(180), shape="Wedge", transparency=1., collide=True, group="Island", shadow=False)
kit.native("Ramp", (12, 10.5, 15), (0, 2.75, 120.5), "#A2C0D4", turn(180), shape="Wedge", transparency=1., collide=True, group="Island", shadow=False)

# ---- water. Sheets with bones on top, so shadows can pass under them. See water_kit.py
def disc(name, r, y, color, tall=1., **k): kit.native(name, (tall, 2 * r, 2 * r), (0, y - tall / 2, 0), color, turn(0, 0, 90), shape="Cylinder", group="Water", shadow=False, **k)
disc("WadeFloor", 320, -2.5, WATER["deep"], collide=True, transparency=1.)                  # players wade on this. The floors you see are only for looks
OUTSIDE = lambda r: max((106 - r) / 8, (r - 285) / 30)
water = WaterKit("BeaconFalls", OUT); picture = lambda n: os.path.join(OUT, f"BeaconFalls_{n}.png")
stud_water(picture("StudWater"), [("#0F74CC", .2, .62), ("#1795E0", .27, .56), ("#26B8EE", .25, .5), ("#4EDBF6", .19, .5), ("#A6CBE6", .05, .7), ("#F1FBFD", .04, .85)])
stud_water(picture("StudWaterDeep"), [("#06409A", .34, .3), ("#0B5CB8", .3, .26), ("#1490DC", .2, .24), ("#36C8F0", .11, .28), ("#9DBCCD", .03, .4), ("#F1FBFD", .02, .6)], seed=8)      # clearer and calmer, so the hole stays dark and a bobber is easy to see
stud_depth(picture("Depth"), [(16, "#031A48"), (26, "#042861"), (35, "#053A78"), (42, "#075A9E"), (48, "#0C84C8"), (54, "#16B2DE"), (62, "#2BE8E0")], 62)
stud_depth(picture("SeaDepth"), [(108, "#2BE8E0"), (114, "#1FCCE0"), (122, "#14AEDD"), (150, "#0D9CDA"), (200, "#0A93D6"), (320, "#0880C4")], 320, strength=0)
water.floor("SeaFloor", [(97, -2.7), (114, -2.9), (135, -3.6), (200, -4.4), (320, -5)], 48, picture("SeaDepth"))
water.floor("HoleFloor", [(0, -17), (24, -16.5), (36, -12), (44, -7), (52, -4), (62, -2.7)], 32, picture("Depth"))
water.sheet("HoleWater", [0, 8, 16, 24, 32, 40, 48, 55, 61.5], 32, [(0, 1), (17, 6), (33, 10), (47, 14)], lambda r: (r - 52) / 8, picture("StudWaterDeep"))
water.sheet("SeaWater", [97, 108, 120, 135, 155, 180, 210, 245, 282, 320], 48, [(122, 12), (155, 12), (200, 12), (255, 12)], OUTSIDE, picture("StudWater"))
water.sheet("PenWater", [0, 7, 14, 21, 28.5], 24, [(0, 1), (15, 6)], lambda r: (r - 20) / 8, picture("StudWater"))
for i in range(6): water.place("PenWater", Vector(polar(135, i * 60, 6.3)))

# The rivers are stud slabs that follow a path and start over inside the rock, so they never end. A row is 9 wide and 2 long
RIVER = [(-98.5, 23.3), (-86.4, 23.3), (-86.4, 7.1), (-55.6, 7.1), (-55.6, -2)]       # Z and Y of the middle of the slabs
ROWS, KINDS = 36, 6                        # ROWS must be a multiple of KINDS, so the streaks line up
STREAKS = ["123321", "233412", "112233", "441123", "223315", "332211"]                # one line per column, one shade per kind of row
for k in range(KINDS):
    p = kit.piece(f"WaterRow{k + 1}")
    for c, shades in enumerate(STREAKS): p.block("Water" + shades[k], (-3.75 + 1.5 * c, (.12 if shades[k] in "45" else 0) + .06 * (c % 2), 0), (1.5, 1, 2.05), solid=False)
def along(d):
    for (z0, y0), (z1, y1) in zip(RIVER, RIVER[1:]):
        l = math.hypot(z1 - z0, y1 - y0)
        if d <= l or (z1, y1) == RIVER[-1]: return Vector((0, y0 + (y1 - y0) * d / l, z0 + (z1 - z0) * d / l))
        d -= l
LENGTH = sum(math.hypot(c - a, d - b) for (a, b), (c, d) in zip(RIVER, RIVER[1:]))
def row_at(x, d):
    a, b = along(max(d - .9, 0)), along(d + .9); z = (b - a).normalized(); right = Vector((1, 0, 0)); up = z.cross(right); return (a + b) / 2 + right * x, Matrix((right, up, z)).transposed()
for s in (-1, 1):
    x = 18.5 * s
    for i in range(ROWS):
        pos, rot = row_at(x, (i + .5) * LENGTH / ROWS); kit.place(f"WaterRow{i % KINDS + 1}", pos, rot=rot, group="Falls", tag="MapWaterRow", name="WaterRow", Row=i, Rows=ROWS, X=x, Path=";".join(f"{z},{y}" for z, y in RIVER))
    for size, at in (((9, .4, 11), (x, 22.7, -92)), ((9, 16.4, .2), (x, 15, -86.95)), ((9, .4, 30), (x, 6.3, -72)), ((9, 7.6, .2), (x, 3, -56.3))): kit.native("RiverBed", size, at, "#1A86DE", group="Falls", shadow=False)      # behind the slabs, so no gap shows
    for i in range(12): b = 1.3 + 1.2 * noise("b", s, i); kit.native("Foam", (b, b, b), (x - 5.2 + i * .95, .1, -55 + 2.2 * noise("z", s, i)), ("#F5FFFA", "#F5FFFA", "#C9DCE5")[i % 3], group="Falls", shadow=False, tag="MapFoam")
    for i in range(5): b = 1 + .6 * noise("u", s, i); kit.native("Foam", (b, b, b), (x - 3.6 + i * 1.8, 7.7, -85.2), ("#F5FFFA", "#C9DCE5")[i % 2], group="Falls", shadow=False, tag="MapFoam")
# what lives in the hole: a dark shape and a school of tiny fish, moved by the client
for name, size, at in (("Body", (15, .2, 7), (0, 0)), ("Head", (6, .2, 8.4), (9, 0)), ("Snout", (3, .2, 5), (13, 0)), ("TailBase", (7, .2, 3.4), (-10, 0)), ("TailA", (3, .2, 5), (-15, 3)), ("TailB", (3, .2, 5), (-15, -3)), ("FinA", (4, .2, 4), (2, 5)), ("FinB", (4, .2, 4), (2, -5))):
    kit.native(name, size, (at[0], -4, at[1]), "#02101F", material="Neon", group="Shadow", shadow=False, tag="MapShadow")
kit.native("Lure", (1.3, 1.3, 1.3), (17, -3.4, 0), WATER["gold"], material="Neon", group="Shadow", shadow=False, tag="MapShadow")
for i in range(12): kit.native("SmallFish", (1.5, .3, .6), (-20 + 3 * (i % 4), -1.2, 28 + 2.4 * (i // 4) + noise("q", i)), "#9FF3EA" if i % 3 else "#FFE07A", group="School", shadow=False, tag="MapFish")

VIEWS = [dict(file="spawn.png", eye=(0, 17, 118), at=(0, 11, 0), fov=80), dict(file="aerial.png", eye=(0, 150, 215), at=(0, 0, 5), fov=68), dict(file="plan.png", eye=(0, 400, .01), at=(0, 0, 0), ortho=345, size=(1100, 1100)),
         dict(file="falls.png", eye=(0, 22, -28), at=(2, 20, -100), fov=80), dict(file="dock.png", eye=(-8, 17, 82), at=(-45, 6, 100)), dict(file="station.png", eye=(68, 26, 38), at=(80, 6, 0), fov=80), dict(file="market.png", eye=(0, 15, 80), at=(0, 12, 110), fov=85), dict(file="spawn_afternoon.png", eye=(0, 17, 118), at=(0, 11, 0), fov=80, light="afternoon"), dict(file="aerial_afternoon.png", eye=(0, 150, 215), at=(0, 0, 5), fov=68, light="afternoon"),
         dict(file="stairs.png", eye=(48, 34, -70), at=(18, 22, -104), fov=70)]
