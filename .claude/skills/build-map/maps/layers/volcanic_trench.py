"""Volcanic Trench, 1500 to 3000 m. Near-black basalt columns, lava that falls in steps and one giant volcano at the back. Read layer_kit.py first."""
layer = Layer("VolcanicTrench", [
    ("Basalt", "#40364A", "rock"), ("BasaltLight", "#6A5A74", "rock"), ("BasaltDark", "#292131", "rock"), ("Ash", "#A8908F", "faint"), ("Cone", "#4A2530", "rock"), ("ConeDark", "#35192A", "rock"), ("ConeTop", "#91505A", "faint"),
    ("Warm", "#742F26", "rock"), ("Hot", "#C4511A", "rock"), ("Crack", "#FF9A1C", "plain"), ("CrackHot", "#FFC93A", "plain"), ("Vent", "#8A6A5E", "studs"), ("VentDark", "#6A4D49", "studs"), ("VentRim", "#D3AC85", "studs"),
    ("Tube", "#F0DDBC", "studs"), ("TubeDark", "#C9AE8C", "studs"), ("Crown", "#B5142F", "studs"), ("CrownDark", "#7E0F2A", "studs"), ("Smoke", "#7D6A7C", "faint"), ("SmokeLight", "#A08C98", "faint"), ("SmokeDark", "#5C4B61", "faint")], OUT)
H, R = layer.H, layer.radius; DEEP, ORANGE, AMBER, YELLOW = "#FF6F00", "#FF8A0A", "#FFA21A", "#FFC83C"

# ---- rock: every 8 x 8 column gets its own height and depth, like real basalt. 16 x 16 at the front, which saves triangles
rock = Rock(layer, cell=4); x, y, z = rock.x, rock.y, rock.z; wide_ = np.where(z > 24, 16, 8); cx, cz = np.floor(x / wide_) * wide_ + wide_ / 2, np.floor((z - 24) / wide_) * wide_ + 24 + wide_ / 2; r = np.hypot(x, z); rc = np.hypot(cx, cz)
column = lambda seed: value_noise(cx, np.full_like(x, seed * 8.), cz, 8, seed); free = r > layer.clear + 6; tall = y + np.floor(5 * column(3)) * 4      # tall: height that differs per column
rock.fill(rc > R(np.floor((y + 4) / 8) * 8) + 18 * (column(1) - .5) + 16 * (value_noise(cx, np.floor((y + 4) / 16) * 8, cz, 40, 2) - .5), "Basalt")
for sx, y0, out, thick, zmid in ((-1, -46, 34, 12, -40), (1, -92, 48, 14, -22), (-1, -148, 54, 16, -18), (1, -206, 50, 16, -26), (-1, -262, 46, 16, -30), (1, -318, 42, 18, -30)):      # shelves with columns hanging under them
    reach = R(y0) - out * np.clip(1.25 - np.abs(cz - zmid) / 62, 0, 1); rock.fill((x * sx > 0) & (tall < y0) & (tall > y0 - thick - 34 * column(7) ** 2) & (rc > reach) & free, "Basalt")
for sx, y0, out, thick, xmid in ((-1, -70, 40, 14, -20), (1, -124, 44, 16, 26), (-1, -180, 46, 16, -30), (1, -240, 46, 16, 20), (-1, -292, 44, 16, -16)):      # the same behind the camera
    reach = R(y0) - out * np.clip(1.25 - np.abs(cx - xmid) / 62, 0, 1); rock.fill((z > 20) & (tall < y0) & (tall > y0 - thick - 34 * column(7) ** 2) & (rc > reach) & free, "Basalt")
for px, pz, y0, y1 in ((-58, -10, -148, -72), (60, -12, -206, -110), (-60, -22, -262, -176), (60, -24, -318, -236)):      # pillars close to the camera
    rock.fill((np.abs(cx - px) + .5 * np.abs(cz - pz) < 6 + 10 * column(11)) & (column(13) > .25) & (y > y0 - 8) & (y < y1 + np.floor(7 * column(5)) * 4) & free, "Basalt")

# ---- the volcano: steps of 16. Lava leaves it on the left and right, so the rock behind the hook stays dark
CZ, TOP, BASE = -104, -132, -324; stairs = lambda y: np.clip((TOP - (np.ceil((y - TOP) / 16) * 16 + TOP)) / (TOP - BASE), 0, 1)
path = lambda t, side: 2 * np.floor((13 + (44 if side < 0 else 36) * t ** 1.35 + 4 * np.sin(t * (13 if side < 0 else 9)) * np.minimum(1, 5 * t)) / 2)
t = stairs(y); far = np.hypot(x, (z - CZ) / .6); lane = np.abs(np.abs(x) - np.where(x < 0, path(t, -1), path(t, 1))) < 7; t = np.where(lane, t, stairs(y + np.floor(6 * column(14)) * 4)); wide = 24 + 68 * t ** 1.4
rock.carve((np.abs(x) < np.where(x < 0, path(t, -1), path(t, 1)) + 14) & (y < TOP - 20) & (z > -92) & (z < -20))      # nothing in front of the lava
ledge = -330; rock.fill((y < ledge + np.floor(2.4 * column(15)) * 4) & (rc > np.maximum(R(y), 78) + 7 * column(16)), "Basalt")      # a calm ledge above the opening
rock.fill((y < TOP) & (y > BASE - 40) & (far < wide - np.maximum(0, BASE - y) * 1.2 + np.where(lane, 0, 12 * column(4) - 4)) & free, "Cone")
rock.fill((y < TOP + 8 + np.floor(4 * column(6)) * 4) & (y >= TOP) & (far < 30) & (far > 16), "Cone"); rock.carve((y > TOP - 8) & (far < 17)); rock.carve((np.abs(np.abs(x) - 13) < 5) & (y > TOP - 8) & (y < TOP + 30) & (z > CZ) & (z < CZ + 34)); rock.carve((np.abs(x) < 17) & (y > TOP - 4) & (y < TOP + 30) & (z > CZ) & (z < CZ + 34))
rock.prune(); cone = (y < TOP + 24) & (y > BASE - 26) & (far < wide + 9)
rock.paint(~cone & (column(8) > .66), "BasaltLight"); rock.paint(~cone & (column(8) < .3), "BasaltDark"); rock.paint(cone & (column(8) < .4), "ConeDark"); rock.under("BasaltDark", 2); rock.top("Ash", 1, ~cone); rock.top("ConeTop", 1, cone)

# ---- lava: neon slabs that follow the steps of the rock behind them
lava = []; glow = lambda size, pos, color: layer.native("Lava", size, pos, color, material="Neon", group="Lava", tag="LayerPulse", shadow=False)
def front(x0, w, yy, s=1):
    """How far the rock reaches toward the camera behind a strip of lava."""
    m = (rock.v > 0) & (np.abs(x - x0) < w / 2) & (np.abs(y - yy) < 2.1) & (z * s < -20); return float((z[m] * s).max() + 2) if m.any() else None
def fall(way, w, y0, y1, ledge=13, s=1):
    """way(y): where the lava is from left to right. It ends in a pool on the first wide ledge. s=-1: on the rock behind the camera."""
    side = lambda q: (q[0], q[1], q[2] * s)
    rows, yy = [], y0 - 2
    while yy > y1:
        x0, f = way(yy), front(way(yy), w, yy, s)
        if f is None: break
        if rows and f - rows[-1][2] > ledge: rows.append([yy + 2, yy + 2, rows[-1][2] + 9, x0]); break
        if rows and rows[-1][2:] == [f, x0] and rows[-1][0] - yy < 17: rows[-1][1] = yy - 2
        else: rows.append([yy + 2, yy - 2, f, x0])
        yy -= 4
    for i, (a, b, f, x0) in enumerate(rows):
        if a > b:
            glow((w, a - b, 2), side((x0, (a + b) / 2, f + 1)), (ORANGE, AMBER, DEEP)[i % 3]); lava.append((x0, w, a, b, f * s))
            if a - b > 6: glow((w * .4, a - b, 1), side((x0 + w * .3 * (noise(w, i) - .5), (a + b) / 2, f + 2.2)), YELLOW)
        if i + 1 < len(rows):
            _, _, f1, x1 = rows[i + 1]; lo, hi = min(f, f1), max(f, f1) + 2
            if f1 != f or x1 != x0: glow((w + abs(x1 - x0) + (6 if rows[i + 1][0] == rows[i + 1][1] else 0), 2, hi - lo), side(((x0 + x1) / 2, b + 1, (lo + hi) / 2)), YELLOW)
for side in (-1, 1): fall(lambda yy, side=side: side * float(path(stairs(np.array(yy)), side)), 10, TOP - 8, -H + 2, 60)
for x0, w, y0, y1 in ((-70, 9, -26, -150), (62, 8, -12, -118), (80, 7, -126, -212), (-86, 7, -172, -282)): fall(lambda yy: x0, w, y0, y1)
for x0, w, y0, y1 in ((-44, 9, -20, -130), (34, 10, -60, -220), (-8, 8, -150, -300), (62, 9, -140, -256)): fall(lambda yy: x0, w, y0, y1, s=-1)
fall(lambda yy: 54, 10, -262, -H + 2, 60, -1)      # this one runs on into the next layer
glow((28, 2, 22), (0, TOP - 7, CZ), YELLOW)
near = np.full_like(x, 99.)                                                                       # rock next to lava glows
for x0, w, a, b, f in lava: near = np.minimum(near, np.sqrt(np.maximum(np.abs(x - x0) - w / 2, 0) ** 2 + np.maximum(np.maximum(y - a, b - y), 0) ** 2 + (.6 * np.maximum(np.abs(z - f), 0)) ** 2))
rock.paint(near + 6 * column(12) < 10, "Warm"); rock.paint(near < 3.5, "Hot"); rock.paint((far < 24) & (y > TOP - 12) & (y < TOP + 6), "Hot")
# ---- glowing cracks: thin zigzags on tall, flat, dark rock that looks at the camera
for n, tall_ in (("CrackA", 5), ("CrackB", 4)):
    p = layer.piece(n); at = 0.
    for i in range(tall_):
        go = (2.6 if i % 2 else -2.2) * (.6 + .6 * noise(n, i)); h = 4.6 + 2 * noise(n, i, 1); y0 = 5.2 * (i - tall_ / 2 + .5); p.block("CrackHot" if i % 3 == 1 else "Crack", (at + go / 2, y0, 0), (1.1 - .1 * abs(i - 2), 6, .5), roll=-math.degrees(math.atan2(go, 5.2)), solid=False)
        if i % 2: p.block("Crack", (at + go + 1.4, y0 + 1.6, 0), (3, .7, .5), roll=28, solid=False)
        at += go
    p.data["blocks"] = [(c, m - Vector((at / 2, 0, 0)), s, q, k) for c, m, s, q, k in p.data["blocks"]]
s_ = rock.v > 0; cracks = []; no = np.zeros_like(s_)
for way, count, seed in ((0, 24, 5), (1, 13, 6), (-1, 13, 7), (2, 16, 8)):                                      # 0: rock that looks at the camera, 1 and -1: the sides of the rock on the left and right, 2: behind the camera
    face = no.copy()
    if way == 2: face[:, :, 1:] = s_[:, :, 1:] & ~s_[:, :, :-1]; face &= z > 40
    elif way: a, b = (slice(None, -1), slice(1, None))[::way]; face[a] = s_[a] & ~s_[b]; face &= (x * way < -36) & (z > -60) & (z < 6)
    else: face[:, :, :-1] = s_[:, :, :-1] & ~s_[:, :, 1:]; face &= np.abs(x) > 22
    flat = face.copy()
    for d in (1, 2, 3): flat[:, d:-d] &= face[:, 2 * d:] & face[:, :-2 * d]
    if abs(way) == 1: flat[:, :, :-1] &= face[:, :, 1:]
    else: flat[:-1] &= face[1:]
    ok = np.argwhere(flat & (near > 14) & ((z < 10) | (way == 2)) & (r < R(y) + 14) & (y > -H + 18) & (y < -18) & ~((far < wide + 12) & (y < TOP + 24))); np.random.default_rng(seed).shuffle(ok)
    for i, j, k in ok:
        q = Vector((x[i, j, k], y[i, j, k], z[i, j, k])) + (Vector((2, 0, -2.1)) if way == 2 else Vector((2.1 * way, 0, 2)) if way else Vector((2, 0, 2.1)))
        if count and all((q - o).length > 25 for o in cracks): layer.place("CrackA" if len(cracks) % 2 else "CrackB", q, 90 * way, "Lava"); cracks.append(q); count -= 1

rock.build("Wall")

# ---- things. Each is made once and placed many times
def chimney(name, tall, wide, seed):
    p = layer.piece(name); n = 5
    for i in range(n): h = tall / n; w = wide * (1 - .11 * i); p.block("Vent" if i % 2 else "VentDark", (1.6 * (noise(seed, i) - .5), h * (i + .5), 1.6 * (noise(seed, i, 1) - .5)), (w, h + .4, w), yaw=12 * noise(seed, i, 2), solid=False)
    w = wide * .62; p.block("VentRim", (0, tall + 1, 0), (w + 2.4, 2.4, w + 2.4), solid=False).block("CrackHot", (0, tall + 2.25, 0), (w - .6, .3, w - .6), solid=False)
    p.block("Vent", (wide * .6, tall * .2, wide * .2), (wide * .5, tall * .4, wide * .5), solid=False).block("VentRim", (wide * .6, tall * .4 + .6, wide * .2), (wide * .58, 1.4, wide * .58), solid=False)
chimney("ChimneyTall", 30, 11, 1); chimney("ChimneyWide", 18, 13, 2); chimney("ChimneySmall", 11, 7, 3)
def smoke(name, seed, n, s0, s1, rise):
    p = layer.piece(name)
    for i in range(n): k = i / (n - 1); s = s0 + (s1 - s0) * k; p.block(("Smoke", "SmokeDark", "SmokeLight")[i % 3], (s * .8 * (noise(seed, i) - .5) + 5 * k * k, rise * k + s / 2, s * .8 * (noise(seed, i, 1) - .5)), (s, s * .85, s), yaw=30 * noise(seed, i, 2), solid=False)
smoke("SmokeSmall", 1, 5, 3, 7, 20); smoke("SmokeTall", 2, 7, 4, 10, 38); p = layer.piece("Plume")
for i in range(13): k = i / 12; s = 9 + 13 * k * (.6 + .5 * noise("pl", i)); p.block("Hot" if i < 2 else "Warm" if i < 4 else ("SmokeDark", "Smoke", "SmokeLight")[i % 3], (34 * k * k + 14 * (noise("pl", i, 1) - .5), 72 * k, 12 * (noise("pl", i, 2) - .5)), (s, s * .8, s), yaw=30 * noise("pl", i, 3), solid=False)
def worms(name, seed, n, tall):
    p = layer.piece(name)
    for i in range(n):
        a = i * 137.5; d = 1.9 * math.sqrt(i); h = tall * (.55 + .45 * noise(seed, i)); q = turn(a) @ Vector((d, 0, 0)); q2 = q * 1.35
        p.block("Tube" if i % 3 else "TubeDark", ((q + q2) / 2) + Vector((0, h / 2, 0)), (1.7, h, 1.7), yaw=a, roll=-3, solid=False)
        p.block("Crown", q2 + Vector((0, h + 1.2, 0)), (2.6, 2.8, 2.6), yaw=a, solid=False).block("CrownDark", q2 + Vector((0, h + 3, 0)), (3.6, 1.1, 1.3), yaw=a + 45, solid=False)
worms("WormsTall", 1, 7, 17); worms("WormsSmall", 2, 5, 9)
p = layer.piece("Boulder"); p.block("Vent", (0, 2.4, 0), (8, 5, 7), yaw=14, solid=False).block("VentDark", (4, 1.6, 2), (5, 3.4, 5), yaw=50, solid=False).block("Crack", (-.6, 2.6, 0), (1, 5.1, 7.1), yaw=14, solid=False)

seen = ((np.abs(x) > 15) | (z > 0)) & (r < R(y) + 8) & (near > 9) & ~((far < wide + 12) & (y > BASE + 40)); shelf = seen & ((np.abs(x) > 30) | (z > 30)); back = z < 8
taken = []
def put(names, count, gap, where, seed, tag=None):
    for i, q in enumerate(rock.spots(count * 3, gap, where, seed)):
        if all((q - o).length > g * .5 + gap * .5 for o, g in taken) and count: taken.append((q, gap)); count -= 1; layer.place(names[i % len(names)], q, 360 * noise(seed, i), "Things", tag=tag); yield names[i % len(names)], q
for name, q in list(put(["ChimneyTall", "ChimneyWide", "ChimneySmall"], 13, 24, shelf & ~cone & back, 4)) + list(put(["ChimneyWide", "ChimneyTall", "ChimneySmall"], 6, 26, shelf & (z > 44) & (near > 18), 5)):
    up = dict(ChimneyTall=32, ChimneyWide=20, ChimneySmall=13)[name]
    if q.y + up + (50 if up > 18 else 28) < 0: layer.place("SmokeTall" if up > 18 else "SmokeSmall", q + Vector((0, up + 1, 0)), 90 * noise("sm", q.x), "Smoke", tag="LayerFloat")
for half, some in ((back, 1), (~back, .45)): list(put(["WormsTall", "WormsSmall", "WormsTall"], int(20 * some), 12, shelf & half, 9, "LayerSway")); list(put(["WormsSmall", "Boulder"], int(22 * some), 9, seen & half, 15))
list(put(["WormsTall", "WormsSmall"], 9, 12, shelf & (z > 44), 21, "LayerSway"))      # in sight on the front shelves
layer.place("Plume", (10, TOP + 6, CZ + 2), 0, "Smoke", tag="LayerFloat")

# ---- embers, more of them close to the volcano
for i in range(30):
    a = 360 * noise("e", i); d = 36 + 58 * noise("ed", i); q = turn(a) @ Vector((d, 0, 0)); s = .7 + 1.1 * noise("es", i); q.z = -abs(q.z) - 4
    if math.hypot(q.x, q.z) < layer.clear + 3: q.x += 34 if q.x > 0 else -34
    layer.native("Ember", (s, s, s), (q.x, -H * (.06 + .9 * noise("ey", i)), q.z), (AMBER, YELLOW, ORANGE)[i % 3], turn(45 * noise("er", i), 30 * noise("ep", i)), material="Neon", group="Life", tag="LayerFloat", shadow=False)

layer.echo(180, lambda n: n["name"] == "Ember" and n["pos"].x > 0)

# ---- faces that nobody sees: the bottom of things that stand, and all but the front of the cracks
layer.finish()
for n, p in layer.pieces.items():
    if n[:4] not in ("Wall", "Smok", "Plum"): p["faces"] = [f for f in p["faces"] if (lambda v: v.z > .5 if n[:5] == "Crack" else v.y > -.9)((f[0][1] - f[0][0]).cross(f[0][3] - f[0][0]).normalized())]
