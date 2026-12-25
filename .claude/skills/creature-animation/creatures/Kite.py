"""Kite, a blue-ringed stingray with a striped tail. Sheet 02-Kelp-Forest-50m/13-15.png, row 2."""
KIND = "Ray"
m = StudModel("Kite", [("Orange", "F9AE2B", True), ("OrangeDeep", "EE9C1A", True), ("Cream", "FEE9BC", True), ("CreamDeep", "EBCB92", True),
    ("Blue", "1F86F5", True), ("Navy", "0050C8", True), ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Mouth", "4A1218", False), ("Tongue", "FF6F8E", False), ("Lid", "F9AE2B", False)], OUT)
c = .21; s = (c, c, c); S = 53
Y = lambda px: (1250 - px) / S           # sheet pixels to studs, top view
line = lambda pts, v: next((a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:]) if a[0] <= v <= b[0]), pts[0][1] if v < pts[0][0] else pts[-1][1])

WIDE = [(1056, 16), (1063, 32), (1076, 48), (1095, 62), (1110, 78), (1130, 101), (1155, 125), (1175, 135), (1200, 135), (1217, 128), (1232, 112), (1250, 92), (1280, 60), (1305, 36), (1325, 20)]
TOP = [(1056, .4), (1068, .62), (1090, .82), (1120, .92), (1190, .92), (1240, .66), (1290, .36), (1326, .22)]     # height along the middle: back and belly
LOW = [(1056, .3), (1068, .48), (1090, .6), (1120, .66), (1180, .62), (1240, .42), (1290, .28), (1326, .2)]
# rings: (pixel along, pixels from the middle, outer and inner radius in blocks)
snap = lambda v, half: (math.floor(v / c) + half) * c
RINGS = [(snap(Y(1185), 0), 0, 3.9, 3.0), (snap(Y(1187), .5), snap(86 / S, .5), 2.4, 1.6), (snap(Y(1136), 0), snap(62 / S, 1), 1.7, 1.0), (snap(Y(1230), .5), snap(58 / S, .5), 1.5, .9), (snap(Y(1272), .5), snap(30 / S, .5), 1.5, .9)]
droop = lambda x: -.42 * (x / 2.55) ** 1.7                                             # the wings hang lower toward the tips
bell = lambda t: .5 + .5 * math.cos(math.pi * min(1, t))
def sheet(x, y):
    """Bottom and top of the ray at one spot: a plump middle that flows into wings, thinner toward every edge."""
    px, ax = 1250 - y * S, abs(x)
    if not 1056 < px < 1326: return None
    w = line(WIDE, px) / S
    if ax > w: return None
    a, b, *_ = next(((q[0] - .2, .3) if not q[1] else q for q in RINGS if math.hypot(y - q[0], ax - q[1]) / c < q[2]), (y, ax))    # each ring lies flat, so it reads as a circle
    qx = 1250 - a * S; e = min(1, (w - ax) / .8); round_ = max(0, 1 - (ax / w) ** 2.1) ** .5; k = min(1, max(0, (px - 1078) / 60))
    up = line(TOP, qx) * (round_ * (1 - k) + bell(b / 2.4) * k); down = line(LOW, px) * (round_ * (1 - k) + bell(ax / 1.5) * k)
    return droop(ax) - max(.12, down) - .1 * e * (ax < 2), droop(b) + max(.11, up)
def ray(x, y, z): q = sheet(x, y); return bool(q) and q[0] <= z <= q[1]
def skin(x, y, z):
    px, ax = 1250 - y * S, abs(x); w = line(WIDE, px) / S
    if ray(x, y, z + c) and z < droop(ax) + .02: return "Cream"
    if px > 1156 and w - ax < .21 and 1165 < px < 1296: return "Navy"
    if not ray(x, y, z + c) and any(r1 < math.hypot(y - a, ax - b) / c < r0 for a, b, r0, r1 in RINGS): return "Blue"
    return "Orange"
body = solid(ray, (-2.7, Y(1330), -1.6), (2.7, Y(1050), 1.6), c, skin)
bump = ball((.62, 2.66, .4), (.5, .55, .55), c, "Orange"); body = {**bump, **mirrored(bump), **body}      # the eyes sit on two bumps
wing = {b: v for b, v in body.items() if b[0] >= (4 if (b[1] + .5) * c < 2.2 else 5 if (b[1] + .5) * c < 2.55 else 7)}
head = {b: v for b, v in body.items() if (b[1] + .5) * c > 2.2 and abs(b[0] + .5) < (5 if (b[1] + .5) * c < 2.55 else 7)}
torso = {b: v for b, v in body.items() if b not in head and b not in wing and (-1 - b[0], b[1], b[2]) not in wing}
class Catch:                                                                           # collects the two eye plates and backs them with skin instead of white
    def __init__(self, lid): self.lid, self.plates = lid, []
    def grid(self, part, plate, scale, f): self.plates.append(({**{(i, j, k - 4): self.lid for i, j, k in plate}, **{b: v if b[2] > -2 else self.lid for b, v in plate.items()}}, scale, f))
m.part("Head", (0, 2.2, .1)); m.part("Torso", (0, 0, 0))
k = Catch("Lid"); eyes(k, "", head, c, at=(.82, 2.95, .55), out=(.6, .7, .38), size=.85)
for q in k.plates: m.grid("Head", *q)
mouth(m, "Head", head, c, z=.0, pattern=["XXXXXXXX", "XXXXXXXX", ".XTTTTX.", "..XTTX.."], colors={"X": "Mouth", "T": "Tongue"})
m.grid("Head", head, s); m.grid("Torso", torso, s)
root = sum((b[1] + .5) * c for b in wing) / len(wing)                       # the joint sits level with the middle of the wing, so it flaps straight out
m.part("RightWing", (4 * c, root, -.05)); m.grid("RightWing", wing, s)
m.part("LeftWing", (-4 * c, root, -.05)); m.grid("LeftWing", mirrored(wing), s)

def whip(x, y, z):
    px = 1250 - y * S; k = 2 if px < 1400 else 1
    return abs(x) < c and 1312 < px < 1512 and -c * (k - 1) < z < c
stripe = lambda x, y, z: "Blue" if any(a < 1250 - y * S < b for a, b in ((1334, 1356), (1377, 1392), (1410, 1440))) else "Orange"
tail = solid(whip, (-c, Y(1520), -c), (c, Y(1300), c), c, stripe)
m.part("Tail", (0, Y(1318), 0)); m.grid("Tail", {b: v for b, v in tail.items() if b not in torso}, s)
