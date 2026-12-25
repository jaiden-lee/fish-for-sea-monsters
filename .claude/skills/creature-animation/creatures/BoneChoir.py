"""Bone Choir, a ghostly whale skeleton with a glowing mint core. Sheet 08-Unknown-5000m/64-66.png, row 2."""
def KIND(r):
    """A fish with a slow, heavy beat and a bigger glide up and down."""
    return {**r["KINDS"]["Fish"], "seconds": 1.9, "bob": .3, "turn": (5, 10, 32), "roll": 2.5}


m = StudModel("BoneChoir", [("Bone", "E8D9C5", True), ("BoneLight", "F5E9D9", True), ("BoneDeep", "CDB89F", True), ("BoneDark", "A8937F", True), ("Mint", "52FBB6", True), ("MintPale", "A6FFDB", True), ("MintDeep", "2BDDA6", True), ("Teal", "139C8A", True),
    ("Tooth", "FFF6E8", False), ("ToothDeep", "DCC9B2", False), ("Hollow", "0B4A48", False), ("Pit", "0F6A62", False), ("Eye", "4DFFC0", False), ("White", "E8FFF6", False)], OUT)
c = 1.; s = (c, c, c); e = .5; es = (e, e, e); S = 15      # ribs, spine and fins use half-size blocks
Y = lambda px: (340 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (550 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
def on(table, v):                         # read a value between two entries of a table
    return next((b + (d - b) * (v - a) / (f - a) for (a, b), (f, d) in zip(table, table[1:]) if a <= v <= f), table[0][1] if v < table[0][0] else table[-1][1])
at = lambda b, c=c: (340 - (b[1] + .5) * c * S, 550 - (b[2] + .5) * c * S, abs(b[0] + .5) * c * S)      # block to pixels: along, down, out from the middle

# ---- skull and jaw, in sheet pixels along the side view
TOP = [(36, 545), (52, 530), (75, 523), (110, 518), (160, 512), (190, 500), (212, 492), (256, 500), (290, 520)]
LOW = [(36, 566), (80, 564), (120, 562), (160, 568), (200, 584), (222, 598), (238, 588), (256, 562), (292, 548)]
WIDE = [(36, 14), (60, 24), (90, 33), (110, 40), (205, 76), (238, 78), (262, 66), (292, 46)]
JTOP = [(58, 640), (110, 638), (150, 626), (185, 610), (214, 598), (250, 592)]; JLOW = [(58, 656), (80, 668), (104, 676), (130, 668), (170, 654), (200, 646), (222, 644), (252, 616)]
JWIDE = [(58, 22), (80, 34), (110, 46), (150, 62), (190, 72), (225, 70), (252, 56)]
def reach(px, py, top=TOP, low=LOW, wide=WIDE, power=3.4):
    a, b, w = on(top, px), on(low, px), on(wide, px); h = (b - a) / 2; t = abs(py - a - h) / h; return w * (1 - t ** power) ** (1 / power) if t < 1 else -1
def skull_in(x, y, z):
    px, py = 340 - y * S, 550 - z * S; return px < 292 and (abs(x) * S < reach(px, py) or abs(x) < 1 and 190 < px < 275 and on(TOP, px) - 13 < py < 520)
def skull_skin(x, y, z):
    px, py, a = 340 - y * S, 550 - z * S, abs(x) * S
    if in_polygon((px, py), [(52, 548), (62, 532), (92, 526), (88, 542)]) and a > 9: return "Hollow"          # nostrils
    if py > on(LOW, px) - 15 and a < on(WIDE, px) - 20 and px < 230: return "Hollow"                          # the roof of the mouth
    if 214 < px < 258 and 16 < a < 46 and py < on(TOP, px) + 26: return "Pit"                                # holes in the back of the skull
    if px > 276 or py > on(LOW, px) - 14 and px > 90: return "BoneDeep"
    if py < on(TOP, px) + 15 and a < 16: return "BoneLight"
    return "Bone"
skull = solid(skull_in, (-6, Y(294), Z(602)), (6, Y(34), Z(486)), c, skull_skin)
def jaw_in(x, y, z):
    px, py, a = 340 - y * S, 550 - z * S, abs(x) * S
    if not (58 < px < 252 and a < reach(px, py, JTOP, JLOW, JWIDE, 3)): return False
    return not (90 < px and a < on(JWIDE, px) - 22 and py < on(JLOW, px) - 18)
def jaw_skin(x, y, z):
    px, py, a = 340 - y * S, 550 - z * S, abs(x) * S
    if 80 < px and a < on(JWIDE, px) - 20 and py < on(JLOW, px) - 8: return "Teal"
    return "BoneDeep" if py > on(JLOW, px) - 16 else "Bone"
jaw = {b: v for b, v in solid(jaw_in, (-5, Y(254), Z(680)), (5, Y(56), Z(600)), c, jaw_skin).items() if b not in skull}

# ---- the glowing core, and a dark throat between the skull and the jaw
CTOP = [(168, 575), (200, 560), (262, 515), (290, 502), (340, 496), (400, 502), (450, 516), (500, 535), (524, 543)]
CLOW = [(168, 612), (200, 622), (250, 616), (285, 612), (340, 618), (400, 610), (450, 592), (500, 566), (524, 556)]
CWIDE = [(168, 44), (200, 54), (250, 54), (285, 70), (325, 80), (385, 78), (430, 62), (470, 42), (510, 18), (524, 10)]
def core_skin(x, y, z):
    px, py, a = at_px(x, y, z)
    if px < 262: return "Mint" if a < 16 and py > 575 else "MintDeep" if a < 32 and py > 562 else "Teal" if px < 214 else "Pit"
    t = (py - on(CTOP, px)) / (on(CLOW, px) - on(CTOP, px)); return "MintDeep" if t > .8 or t < .12 else "MintPale" if .34 < t < .62 else "Mint"
def at_px(x, y, z): return 340 - y * S, 550 - z * S, abs(x) * S
core = {b: v for b, v in solid(lambda x, y, z: 168 < 340 - y * S < 524 and abs(x) * S < reach(340 - y * S, 550 - z * S, CTOP, CLOW, CWIDE, 2.4), (-5, Y(524), Z(626)), (5, Y(166), Z(500)), c, core_skin).items() if b not in skull and b not in jaw}
throat = {b: v for b, v in core.items() if at(b)[0] < 262}; core = {b: v for b, v in core.items() if b not in throat}
inside_core = set(core) | set(skull) | set(throat)
def buried(b, e, shift=0): return all((math.floor((b[0] + u) * e), math.floor((b[1] + v) * e + shift), math.floor((b[2] + w) * e)) in inside_core for u in (.05, .95) for v in (.05, .95) for w in (.05, .95))

# ---- ribs: hoops that hug the core, sweep back and end in free tips below it
g = .75                                   # two of these blocks make the width of a rib
RIBS = [(3, 5.9), (-2, 6.8), (-7, 6.2), (-12, 4.6), (-16, 2.2)]        # which row of blocks each one starts at, and how far down it reaches
def rib_cells():
    out = {}
    for n, (j0, drop) in enumerate(RIBS):
        px = 340 - (j0 - 1) * g * S; mid = Z(550) + (Z(on(CTOP, px)) + Z(on(CLOW, px))) / 2; top = Z(on(CTOP, px)) + 1.05; low = mid - drop; wide = on(CWIDE, px) / S + (1.25 if n < 4 else .7)
        for k in range(math.floor(low / g), math.ceil(top / g)):
            z = (k + .5) * g; h = (top - mid) if z > mid else (mid - low) * 1.12; t = abs(z - mid) / h
            if t >= 1: continue
            r = wide * (1 - t ** 2.4) ** (1 / 2.4); back = round(3.2 * math.sin(max(0, min(1, (top - z) / (top - low))) * 1.75))
            for i in range(math.ceil(wide / g) + 1):
                x = (i + .5) * g
                if x > r or z < mid - 1 and x < max(r - (1.6 if n < 3 else 1.1), .8): continue
                for q in (0, 1):
                    if z < low + g and q: continue                       # a pointed tip
                    for a in (i, -1 - i): out[a, j0 - q - back, k] = "BoneDeep" if z < low + 2 * g else "BoneLight" if z > top - 2.2 else "Bone"
    return {b: v for b, v in out.items() if not buried(b, g)}
ribs = rib_cells()

# ---- spine: a bar with wide joints, and a hook on each
SPINE = [(262, 504), (290, 494), (340, 488), (400, 493), (450, 508), (500, 532), (530, 542), (600, 544)]
HOOKS = [["...XX", "..XXX", ".XXX.", "XXX..", "XXX..", "XXX.."], ["..XX", ".XXX", "XXX.", "XXX.", "XXX."], [".XX", "XXX", "XX.", "XX."], [".X", "XX", "XX"]]
STEPS = [(262, 2), (297, 1), (340, 0), (383, 0), (426, 1), (463, 2), (494, 3)]
spine = {}
for j in range(math.floor(Y(590) / e), math.ceil(Y(262) / e)):
    px = 340 - (j + .5) * e * S; k0 = round(Z(on(SPINE, px)) / e); w = 2 if px < 505 else 1; joint = px > 505 and (j % 4) < 2 and px < 572
    for i in range(-w - joint, w + joint):
        for k in range(k0 - w - joint, k0 + w + joint): spine[i, j, k] = "BoneLight" if joint else "BoneDeep" if px < 505 else "Bone"
for px, kind in STEPS:
    rows_ = HOOKS[kind]; j0 = math.floor(Y(px) / e) + 1; k0 = round(Z(on(SPINE, px + 8)) / e) + 1
    for n, row in enumerate(rows_):
        for q, ch in enumerate(row):
            if ch == "X":
                for i in (-1, 0): spine[i, j0 - q, k0 + len(rows_) - 1 - n] = "BoneLight" if n < 2 else "Bone"
spine = {b: v for b, v in spine.items() if not buried(b, e)}

m.part("Head", (0, Y(262), Z(545))); m.part("Jaw", (0, Y(226), Z(606))); m.part("Torso", (0, 0, Z(545))); m.part("Tail", (0, Y(556), Z(545)))
SOCKET = ["K K . . . . . . . .", "K D K K K . . . . .", "K D G G D K K . . .", ". K G W G G D K K .", ". . K G W G G D K K", ". . . K K K K K K K"]
class Deep:                               # makes the eye plates one thick layer, so they sink into the head
    def grid(self, part, plate, scale, f): m.grid(part, {(i, j, -1): v for (i, j, k), v in plate.items() if k == 0}, (scale[0], scale[1], 1.3), f @ Matrix.Translation((0, 0, .15)))
eyes(Deep(), "Head", skull, c, at=(reach(172, 540) / S, Y(172), Z(541)), out=(.92, .39, .06), size=3.0, pattern=SOCKET, colors={"K": "Hollow", "D": "Pit", "G": "Eye"}, skin="Hollow")
m.grid("Head", skull, s); m.grid("Head", throat, s); m.grid("Jaw", jaw, s); m.grid("Torso", core, s); m.grid("Torso", ribs, (g, g, g), Matrix.Translation((0, .04, 0)))
m.grid("Torso", {b: v for b, v in spine.items() if at(b, e)[0] < 556}, es); m.grid("Tail", {b: v for b, v in spine.items() if at(b, e)[0] >= 556}, es)

# ---- teeth: stepped fangs, one box per step
def fang(part, p, out, width, length, colors, steps=4):
    n = Vector(out).normalized(); a = Vector((0, 1, 0)).cross(n).normalized(); f = Matrix((a, n.cross(a), n)).transposed().to_4x4(); f.translation = Vector(p); h = length / steps
    for i in range(steps):
        w = width * (1 - i / steps * .85); low = i * h - (.6 if i == 0 else 0)
        m.grid(part, {(0, 0, 0): colors[i * len(colors) // steps]}, (w, w, (i + 1) * h - low), f @ Matrix.Translation((-w / 2, -w / 2, low)))
def teeth(part, table, line, up):
    for px, x, wide, long in table:
        for sx in (-1, 1) if x else (1,): fang(part, (sx * x / S, Y(px), Z(on(line, px) - up * 3)), (0, .12, up), wide, long, ("ToothDeep", "Tooth", "Tooth", "Tooth"))
teeth("Head", [(42, 0, 1.0, 2.0), (58, 15, .95, 1.8), (84, 29, 1.3, 2.9), (112, 43, .95, 2.1), (138, 55, .95, 1.9)], LOW, -1)
teeth("Jaw", [(66, 8, .95, 1.8), (80, 23, 1.0, 2.2), (104, 37, 1.0, 2.1), (130, 51, 1.0, 2.1), (158, 62, .95, 1.6)], JTOP, 1)

# ---- fins: bone blades with glowing mint between them
def blade(poly, *glows):
    def color(u, v):
        for (a, b), (d, f), w in glows:
            q = Vector((u - a, v - b)); k = Vector((d - a, f - b)); t = q.dot(k) / k.length_squared
            if 0 <= t <= 1 and (q - k * t).length < w * (1 - .6 * abs(2 * t - 1) ** 2): return "Mint"
        return "BoneDeep" if not in_polygon((u + .1, v - .9), poly) else "Bone"
    return color
w = .6                                    # block size of the fins
TAIL = P((560, 536), (572, 508), (580, 484), (604, 466), (650, 450), (634, 486), (624, 500), (616, 512), (606, 534), (640, 545), (606, 554), (620, 578), (630, 594), (646, 622), (610, 606), (582, 584), (566, 560))
m.grid("Tail", upright(TAIL, w, blade(TAIL, ((Y(588), Z(530)), (Y(636), Z(464)), 1.0), ((Y(588), Z(560)), (Y(636), Z(612)), 1.0)), half=2), (w, w, w))
SIDE = [(-1.0, -1.2), (-1.0, 1.4), (1.8, 1.6), (2.2, 2.6), (4.6, 3.2), (7.4, 2.8), (10.4, 1.4), (13.8, -1.9), (10.4, -1.4), (10.6, -2.2), (7.6, -1.9), (7.4, -3.0), (4.4, -2.6), (2.4, -1.8)]
skin = blade(SIDE, ((2.8, .9), (12.0, -.6), .75), ((3.6, -1.3), (8.8, -1.7), .5))
side = flat(SIDE, w, lambda u, v: "BoneDark" if 1.4 < u < 2.0 else "BoneLight" if u < 1.5 else skin(u, v), thick=2)
both_sides(m, "Fin", (3.4, Y(276), Z(592)), side, (w, w, w), frame((3.2, Y(276), Z(592)), (.62, -.6, -.52), (.1, .46, .88)))
