"""Sugar Moon, a moon jelly with a glowing four-petal flower on its bell. Sheet 04-Midnight-Zone-400m/28-30.png, row 2."""


KIND = "Jellyfish"


m = StudModel("SugarMoon", [("Pink", "FE62BB", True), ("PinkDeep", "EE4FAE", True), ("Warm", "FF92A8", True), ("Glow", "FFF3B4", True), ("Orchid", "D66CEB", True), ("OrchidDeep", "C258DC", True), ("Lilac", "F0A2F6", True),
    ("Cream", "FDE3A4", True), ("CreamDeep", "F2C98A", True), ("Purple", "B364F7", True), ("Sky", "7F9FFB", True), ("Cyan", "7CF0FA", True)], OUT)
c = .33; s = (c, c, c); S = 34.4
Y = lambda px: (313 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (580 - py) / S
R, TALL = 4.05, 3.75

def petal(x, y, grow=0.):                # four drops around the middle, seen from above
    a, b = max(abs(x), abs(y)), min(abs(x), abs(y)); t = (a - .35) / 2.75
    return -grow / 2 < t < 1 + grow / 4 and b < .95 * math.sin(math.pi * min(1, max(0, t)) ** 1.35) ** .8 + grow
wavy = lambda x, y: math.cos(8 * math.atan2(x, y))      # 1 in the middle of each scallop
def bell(x, y, z):
    far = math.hypot(x, y); w = wavy(x, y); low = max(0, 1 - z / 1.3); edge = R * (1 + .055 * w * low); under = .05 - .3 * w
    if z < under or (far / edge) ** 2.1 + (max(0, z) / TALL) ** 2 > 1: return None
    if far < R - .95 and z < under + .8: return None        # hollow under the rim
    if z < under + c * 1.01: return "Cream"
    if z < 1.05: return "Lilac"
    if petal(x, y): return "Glow"
    if petal(x, y, .3): return "Warm"
    rib = int((math.atan2(x, y) / math.tau * 16 + .5) % 16) % 2
    return ("Pink", "PinkDeep")[rib] if z > 2 else ("Orchid", "OrchidDeep")[rib]
m.part("Bell", (0, 0, 2.4)); m.grid("Bell", solid(bell, (-4.6, -4.6, -.6), (4.6, 4.6, 3.8), c, bell), s)
def belly(x, y, z): return "Cream" if wavy(x, y) > -.2 or z < -.6 else "CreamDeep"
m.part("Torso", (0, 0, .6)); m.grid("Torso", {b: v for b, v in ball((0, 0, .6), (2.35, 2.35, 1.55), c, belly).items() if b[2] * c < 1}, s)

# ribbons: (sideways studs, then side view pixels from top to tip). Left and right differ, as in the art
PATHS = [(2.1, (272, 575), (256, 610), (262, 650), (300, 693)), (1.5, (345, 575), (356, 620), (400, 658), (455, 670), (535, 682)), (.55, (365, 572), (408, 618), (470, 646), (530, 646), (584, 656)),
         (-.55, (330, 575), (345, 628), (395, 672), (440, 695)), (-1.5, (368, 572), (412, 618), (470, 626), (530, 612), (578, 586)), (-2.1, (300, 575), (296, 630), (336, 670), (384, 692))]
for n, (x, *path) in enumerate(PATHS):
    pts = []; last = len(path) - 1; side = 1 if x > 0 else -1
    for i in range(last * 4 + 1):        # smooth the path, and add a gentle sideways wave
        t = i / 4; k = min(int(t), last - 1); f = t - k; q = [path[max(0, k - 1)], path[k], path[k + 1], path[min(last, k + 2)]]
        px, py = [.5 * (2 * q[1][e] + (q[2][e] - q[0][e]) * f + (2 * q[0][e] - 5 * q[1][e] + 4 * q[2][e] - q[3][e]) * f * f + (3 * q[1][e] - q[0][e] - 3 * q[2][e] + q[3][e]) * f ** 3) for e in (0, 1)]
        u = i / (last * 4); pts.append((x + side * (.3 * u + .38 * math.sin(5.5 * u)), Y(px), Z(py), .46 - .16 * u))
    a = Vector(pts[0][:3]); d = Vector(pts[-1][:3]) - a; long = d.length_squared; mix = ["Pink", "Orchid", "Purple", "Sky", "Cyan"]
    tint = lambda x, y, z: mix[min(4, max(0, int(((Vector((x, y, z)) - a).dot(d) / long) * 5)))]
    m.part(f"Ribbon{n + 1}", pts[0][:3]); m.grid(f"Ribbon{n + 1}", tube(pts, c, tint), s)
