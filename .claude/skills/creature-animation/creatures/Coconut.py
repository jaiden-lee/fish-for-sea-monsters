"""Coconut, a teal hermit crab with one giant claw and a striped spiral shell. Sheet 01-Coral-Reef-0m/04-06.png, row 2."""
KIND = "Crab"
m = StudModel("Coconut", [("Aqua", "18D7DF", True), ("Teal", "0DBFC8", True), ("TealDeep", "0A98A3", True), ("Mint", "9FE8C6", True),
    ("Cream", "FCDFA6", True), ("CreamDeep", "EFC27F", True), ("Shell", "D9622A", True), ("Hollow", "6E2C12", True),
    ("Ivory", "FCEBC1", True), ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Tongue", "FF6F8E", False)], OUT)
c = .2; s = (c, c, c)
def prune(cells):                                                         # drops stray blocks that hang on by one side or less
    for _ in range(2):
        for i, j, k in [b for b in cells if sum((b[0] + a, b[1] + e, b[2] + f) in cells for a, e, f in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))) < 2]: del cells[i, j, k]
    return cells
P = lambda *pts: [(4.083 - a / 180, 4.5 - b / 180) for a, b in pts]      # claw outline: pixels of the enlarged side view to (y, z)

# shell: an egg with its front bottom cut off on a slant. The stripe is one spiral that runs from the opening to the apex.
C, R = Vector((0, -1.0, 2.6)), Vector((2.05, 2.15, 1.75))
APEX = Vector((-.5, -.55, .7)).normalized(); ax = APEX.cross(Z_UP).normalized(); ay = APEX.cross(ax)
def stripe(n):                                                            # goes up by 1 for each turn, and the turns get wider away from the apex
    out = math.degrees(math.acos(max(-1, min(1, n.dot(APEX))))) / 90; return (out ** .8 * 90 / 38 - math.atan2(n.dot(ay), n.dot(ax)) / math.tau) % 1
def shell(x, y, z):
    d = Vector((x, y, z)) - C; e = Vector(d[k] / R[k] for k in range(3)); r = e.length; cut = y - z
    rim = cut > -3.0
    if cut > -2.4 or r > (1.05 if rim else 1): return None
    if r < .76 and cut > -4.2: return None
    if r < .88 and cut > -4.5: return "Hollow"
    if rim: return "CreamDeep" if r < .97 else "Cream"
    return "Shell" if cut > -3.65 or stripe(e.normalized()) >= .5 else "Cream"
torso = solid(lambda *p: True, C - R * 1.1, C + R * 1.1, c, shell)
for b, v in ball((0, -.35, 1.65), (1.15, 1.25, .75), c, "TealDeep").items(): torso.setdefault(b, v)

head = ball((0, .85, 1.85), (1.0, .85, .8), c, lambda x, y, z: "Mint" if z < 1.8 and y > .3 else "Teal", 2.3)
m.part("Head", (0, .3, 1.8)); m.part("Torso", (0, 0, 1.6))
mouth(m, "Head", head, c, z=2.08, pattern=["X......X", "XXXXXXXX", ".XXTTXX.", "..XXXX.."], colors={"T": "Tongue"})
m.grid("Head", head, s); m.grid("Torso", torso, s)

# eyes on stalks: the shared eye plates, each on its own part
class Sides:
    def grid(self, part, cells, scale, f): m.grid("RightEye" if f.translation.x > 0 else "LeftEye", cells, scale, f)
stalk = tube([(.42, .95, 2.35, .19), (.58, .98, 3.2, .19)], c, "Teal"); stalk = {**stalk, **ball((.62, .95, 3.5), (.5, .45, .55), c, lambda x, y, z: "Aqua" if z > 3.6 else "Mint", 2.4)}
both = {**stalk, **mirrored(stalk)}
m.part("RightEye", (.42, .95, 2.4)); m.part("LeftEye", (-.42, .95, 2.4))
eyes(Sides(), "Eye", both, c, at=(.62, 1.05, 3.5), out=(.35, .93, .05), size=.9)
m.grid("RightEye", {b: v for b, v in both.items() if b[0] >= 0}, s); m.grid("LeftEye", {b: v for b, v in both.items() if b[0] < 0}, s)

# the big claw: a side outline, turned outward and puffed up so it is thick in the middle and thin at the rim
TURN, BASE = math.radians(35), Vector((.95, 1.3)); AHEAD = Vector((math.sin(TURN), math.cos(TURN))); SIDE = Vector((AHEAD.y, -AHEAD.x)); U0 = P((465, 0))[0][0]
def puff(poly, half, color, soft=.75):
    def local(x, y): q = Vector((x, y)) - BASE; return q.dot(AHEAD) + U0, q.dot(SIDE)
    def inside(x, y, z):
        u, v = local(x, y)
        if not in_polygon((u, z), poly): return False
        q = Vector((u, z)); d = 9
        for a, b in zip(poly, poly[1:] + poly[:1]):
            a, b = Vector(a), Vector(b); t = min(1, max(0, (q - a).dot(b - a) / (b - a).length_squared)); d = min(d, (q - a - (b - a) * t).length)
        return abs(v) <= .85 * half and abs(v) <= half * math.sqrt(1 - (1 - min(1, (d + .06) / soft)) ** 2)
    return solid(inside, (-.5, 0, 0), (4, 5, 3), c, lambda x, y, z: color(local(x, y)[0], z))
LOW = P((110, 765))[0]
finger = prune(puff(P((100, 762), (140, 715), (175, 712), (185, 680), (212, 684), (235, 605), (270, 555), (335, 575), (390, 640), (350, 715), (270, 760), (190, 782), (125, 782)), .68,
    lambda u, z: "Ivory" if z > LOW[1] + (LOW[0] - u) * .75 else "Aqua"))
claw = prune(puff(P((82, 725), (30, 610), (48, 500), (110, 425), (210, 385), (300, 383), (385, 405), (445, 470), (465, 560), (435, 650), (365, 712), (300, 740), (290, 545), (230, 570), (165, 588), (122, 645)), .95,
    lambda u, z: "Aqua" if u > 2.55 else "Teal"))
arm = tube([(.7, .7, 1.45, .36), (1.2, 1.7, 1.55, .36)], c, "TealDeep")
joint = BASE + AHEAD * (P((370, 0))[0][0] - U0)
m.part("RightPincer", (joint.x, joint.y, 1.0)); m.grid("RightPincer", finger, s)
m.part("RightClaw", (.75, .8, 1.5)); m.grid("RightClaw", {**arm, **claw}, s)

def legs(n, *pts):
    band = lambda x, y, z: "Mint" if z < .6 else "TealDeep" if 1.0 < z < 1.2 else "Aqua" if z < 1.0 else "Teal"
    cells = prune(tube(pts, c, band)); at = pts[0][:3]
    m.part(f"RightLeg{n}", at); m.grid(f"RightLeg{n}", cells, s); m.part(f"LeftLeg{n}", (-at[0], *at[1:])); m.grid(f"LeftLeg{n}", mirrored(cells), s)
legs(1, (.65, .55, 1.35, .28), (.85, 1.0, 1.1, .3), (.9, 1.2, .6, .3), (.9, 1.25, .1, .22))
legs(2, (.85, .1, 1.45, .28), (1.6, .2, 1.35, .3), (1.85, .25, .7, .3), (1.9, .3, .1, .22))
legs(3, (.85, -.5, 1.45, .28), (1.6, -.8, 1.3, .3), (1.95, -.95, .7, .3), (2.0, -1.0, .1, .22))
