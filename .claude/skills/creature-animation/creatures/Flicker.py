"""Flicker, a peacock mantis shrimp with club fists and eyes on stalks. Sheet 02-Kelp-Forest-50m/13-15.png, row 1."""
KIND = "Lobster"       # the clubs are the Pincer parts, so they punch from the wrist
m = StudModel("Flicker", [("Teal", "12C795", True), ("TealDark", "008C78", True), ("Green", "3ECC6A", True), ("Lime", "8FDC6E", True), ("Cream", "FDEAC2", True), ("Yellow", "FFDA04", True),
    ("YellowDeep", "F0BC00", True), ("Blue", "014EBB", True), ("Red", "F13D34", True), ("RedDeep", "C93A40", True), ("Stripe", "FFA283", True), ("Pink", "FBA9A4", True),
    ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Mouth", "4A1218", False), ("Tongue", "FF6F8E", False)], OUT)
c = .2; s = (c, c, c)
line = lambda pts, v: next((a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:]) if a[0] <= v <= b[0]), pts[0][1] if v < pts[0][0] else pts[-1][1])
# Heights are from the ground. Seen from above, the sheet is 60 pixels per stud.

# soft body under the shell, with the face in front
soft = hull([(2.9, 1.3, 2.05, .5), (2.7, 1.1, 2.3, .72), (2.3, .9, 2.45, .85), (1.6, .72, 2.4, .88), (.6, .65, 2.4, .9), (-.4, .7, 2.3, .85), (-1.4, .95, 2.1, .7), (-2.0, 1.2, 1.9, .5)], c,
    lambda x, y, z: ("Cream" if z < 1.75 else "Lime" if z < 2.0 else "Teal") if y > 2.15 else "TealDark" if y < -1.6 else "Pink" if z < .95 else "RedDeep", power=2.5)
# the shell: a collar, then four plates that each flare out over the next one. (front, back, half width in front and back, top in front and back)
PLATES = [(2.2, 1.2, .95, 1.32, 2.5, 2.78), (1.2, .2, 1.08, 1.3, 2.6, 2.82), (.2, -.8, 1.04, 1.25, 2.55, 2.72), (-.8, -1.8, .92, 1.12, 2.4, 2.56), (-1.8, -2.4, .74, .9, 2.12, 2.24)]
def plate(y):
    n = next((n for n, q in enumerate(PLATES) if q[1] <= y < q[0]), None)
    if n is None: return None
    f, b, w0, w1, t0, t1 = PLATES[n]; t = (f - y) / (f - b); return n, w0 + (w1 - w0) * t, t0 + (t1 - t0) * t, 1.9 - .8 * t if n == 0 else 1.4 if t < .35 else 1.2, t
def shell(x, y, z):
    q = plate(y)
    if not q: return False
    n, w, top, rim, t = q; return z > rim and (abs(x) / w) ** 2.4 + ((z - 1.1) / (top - 1.1)) ** 2.4 <= 1
def paint(x, y, z):
    n, w, top, rim, t = plate(y); ax = abs(x)
    if z < rim + c and ax > w * .7: return "Cream"
    if n == 0: return "Teal"
    if z < rim + 2 * c and ax > w * .7: return "Green"
    a = abs(y - (PLATES[n][0] + PLATES[n][1]) / 2 + (c / 2 if n < 4 else 0))                              # peacock spots: one on top of each plate, and one on each side
    if ax < .75 and z > (2 if n < 4 else 1.8): return "Blue" if a < .15 and ax < .35 else "Yellow" if ax < (.75 if a < .15 else .55) and a < .35 else "TealDark"
    if ax > w * .72 and n < 4: return "Blue" if a < .15 and 1.8 < z < 2.2 else "Yellow" if a < .15 and z < 2.4 or a < .35 and 1.8 < z < 2.2 else "TealDark"
    return "TealDark"
arch = solid(shell, (-1.4, -2.4, 1), (1.4, 2.2, 3), c, paint)
body = {**soft, **arch}
head = {b: v for b, v in body.items() if (b[1] + .5) * c > 2.2}; torso = {b: v for b, v in body.items() if b not in head}
m.part("Head", (0, 2.2, 1.7)); m.part("Torso", (0, 0, 1.6))
mouth(m, "Head", head, c, z=1.75, pattern=["XXXXXXXXXX", "XXXXXXXXXX", ".XXTTTTXX.", "..XTTTTX.."], colors={"X": "Mouth", "T": "Tongue"}, size=.1)
m.grid("Head", head, s); m.grid("Torso", torso, s)

# eyes on stalks
stalk = tube([(.32, 2.1, 2.3, .22), (.72, 2.35, 3.2, .2)], c, "TealDark"); globe = ball((.8, 2.45, 3.7), .54, c, "Pink", power=2.2)
class Catch:                                                                           # collects the two eye plates and backs them with skin instead of white
    def __init__(self, lid): self.lid, self.plates = lid, []
    def grid(self, part, plate, scale, f): self.plates.append(({**{(i, j, k - 4): self.lid for i, j, k in plate}, **{b: v if b[2] > -2 else self.lid for b, v in plate.items()}}, scale, f))
both = {**globe, **mirrored(globe)}; k = Catch("Pink"); eyes(k, "", both, c, at=(.95, 2.85, 3.7), out=(.55, .83, .06), size=.85)
right = {**stalk, **{b: v for b, v in both.items() if b[0] >= 0}}
for name, x, cells, face in (("RightEye", .34, right, k.plates[0]), ("LeftEye", -.34, mirrored(right), k.plates[1])):
    m.part(name, (x, 2.1, 2.35)); m.grid(name, *face); m.grid(name, cells, s)

# arms and club fists
arm = tube([(.6, 2.2, 1.35, .22), (1.15, 2.75, 1.75, .22), (1.3, 3.1, 1.45, .22)], c, lambda x, y, z: "YellowDeep" if y < 2.4 else "Yellow")
def club(x, y, z):
    k = (z - .85) * .8 + (y - 3.45) * .6
    return "Stripe" if abs(k - .12) < .11 else "RedDeep" if z < .45 else "Red"
fist = ball((1.35, 3.45, .85), (.62, .8, .85), c, club, power=2.5)
for side, x, a, b in (("Right", 1, arm, fist), ("Left", -1, mirrored(arm), mirrored(fist))):
    m.part(side + "Pincer", (1.3 * x, 3.05, 1.5)); m.grid(side + "Pincer", b, s); m.part(side + "Claw", (.6 * x, 2.2, 1.35)); m.grid(side + "Claw", a, s)

# four walking legs on each side
for i, (y, back) in enumerate(((1.5, .35), (.75, .1), (0, -.15), (-.75, -.4))):
    leg = tube([(.75, y, 1.05, .22), (1.35, y + back * .5, .95, .22), (1.75, y + back, .12, .2)], c, lambda x, y, z: "TealDark" if z < .4 else "Yellow")
    m.part(f"RightLeg{i + 1}", (.8, y, 1.05)); m.grid(f"RightLeg{i + 1}", leg, s); m.part(f"LeftLeg{i + 1}", (-.8, y, 1.05)); m.grid(f"LeftLeg{i + 1}", mirrored(leg), s)

# tail fan: five blades with yellow tips, the outer ones a little lower
def fan(x, y, z):
    ax, dy = abs(x), -1.7 - y; r = math.hypot(ax, dy); a = math.degrees(math.atan2(ax, dy)); h = 1.65 - .35 * (ax / 1.4) ** 1.5
    return dy > 0 and a < 50 and r < 2.25 - .15 * ((a + 10) // 20) and (r < 1.3 or min(abs(a - 10), abs(a - 30)) > 2.8) and h - c < z <= h + c
blades = solid(fan, (-1.8, -4.1, 1), (1.8, -1.6, 2), c, lambda x, y, z: "Yellow" if math.hypot(x, -1.7 - y) > 1.55 else "Teal" if int((math.degrees(math.atan2(abs(x), -1.7 - y)) + 10) // 20) % 2 else "TealDark")
m.part("Tail", (0, -2.0, 1.6)); m.grid("Tail", blades, s)
