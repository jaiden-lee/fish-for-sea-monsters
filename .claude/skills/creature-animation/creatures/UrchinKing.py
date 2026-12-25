"""UrchinKing, a jolly purple sea urchin in a mossy stone crown. Sheet 03-Sunken-City-150m/19-21.png, row 3."""
# Spines: (degrees from the front toward the side, degrees up, length in studs). The ones in PAIRS are on both sides.
MIDDLE = [(0, 41, 2.1), (0, -44, 2.3), (180, 32, 2.3), (180, 0, 2.6), (180, -42, 2.4)]
PAIRS = [(62, 40, 2.5), (74, 2, 2.6), (55, -40, 2.4), (128, 33, 2.4), (143, -6, 2.4), (125, -42, 2.4), (80, -72, 2.0)]
def spikes():
    """(name, direction, length, degrees around)"""
    out = [(f"Spike{i + 1}", a, e, n) for i, (a, e, n) in enumerate(MIDDLE)]
    for i, (a, e, n) in enumerate(PAIRS): out += [(f"RightSpike{i + 1}", a, e, n), (f"LeftSpike{i + 1}", -a, e, n)]
    for name, a, e, n in out:
        a, e = math.radians(a), math.radians(e); yield name, Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))), n, a
def KIND(r):
    """The body is stiff and bobs. Each spine circles slowly at its base, and the wave travels around the body."""
    fins = []
    for name, d, n, a in spikes():
        across = d.cross(r["Z"]).normalized(); fins.append(r["limb"](name, "Body", d, [(across, 11, 0, 0), (d.cross(across), 9, 0, 1.4)], bones=1, delay=a + 1.6 * d.z))
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=2.3, bob=.28, roll=4, fins=[*fins, r["hinge"]("Crown", "Body", r["Z"], [(r["Y"], 3, 2.0), (r["X"], 2.5, .9)])])


m = StudModel("UrchinKing", [("Lilac", "C76AE0", True), ("Purple", "A544C4", True), ("Violet", "7E2C9E", True), ("Gold", "FFD21E", True), ("Stone", "DCC29C", True), ("StoneMid", "BFA282", True),
    ("Moss", "8A9A10", True), ("Mark", "FFE6C4", True), ("Cheek", "FF8096", True), ("Tongue", "FF5C6C", False), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
m.part("Head", (0, 1.5, 0))
# body: a stepped ball, 7 blocks each way. It gets darker toward the back and the bottom
c = 1.14; body = {}
for k, rows in enumerate(["0033300", "0555550", "3577753", "3577753", "3577753", "0555550", "0033300"]):
    for j, w in enumerate(rows):
        for i in range(-(int(w) // 2), int(w) // 2 + 1) if w != "0" else ():
            lit = (3 - j) + (3 - k) * .8; body[i, -1 - j, -k] = "Lilac" if lit > 1.9 else "Purple" if lit > -2 else "Violet"
for i in (-2, 2): body[i, -2, -2] = body[i, -2, -3] = "Ink"; body[i, -2, -4] = "Cheek"
for i in (-3, 3): body[i, -4, -3] = body[i, -5, -3] = "Mark"
place = at_middle(c, 3.5 * c, 2.5 * c); m.grid("Head", body, (c, c, c), place)
E = .5; f = Matrix.Translation((2.5 * c + .05 - E, 2.5 * c + .05 - E, 1.36 * c - E))
for g in (f, MIRROR @ f): m.grid("Head", {(0, 0, 0): "White"}, (E, E, E), g)
a = .66; m.grid("Head", {(i, 0, k): "Tongue" if (i, k) == (0, -1) else "Ink" for i in (-1, 0, 1) for k in (0, -1)}, (a, .16, a), Matrix.Translation((-a / 2, 3.5 * c - .02, -.75)))

for name, d, n, _ in spikes():
    # a thick purple foot and a gold tip, turned as a whole so they point straight out
    out = min(3.45 / max(abs(d.x), abs(d.y), abs(d.z)), 4.05); base = d * (out - .5); f = frame(base, d, (0, 0, 1)); m.part(name, base)
    for w, start, end, color in ((1.45, 0, 1.5, "Violet"), (.95, 1.45, n + .55, "Gold")): m.grid(name, {(0, 0, 0): color}, (end - start, w, w), f @ Matrix.Translation((start, -w / 2, -w / 2)))

# crown: a square ring of old stone, tilted back, with a tall front point that holds a gem
CROWN = Vector((0, -.6, 3.05)); s = 1.02; m.part("Crown", CROWN)
ring = {(i, j, 0): "Stone" for i in range(-2, 3) for j in range(-2, 3) if max(abs(i), abs(j)) == 2}
ring.update({(i, j, 1): "StoneMid" for i, j in ((-2, -2), (2, -2), (-2, 0), (2, 0), (0, -2))}); ring[-2, 2, 1] = ring[2, 2, 1] = "Stone"; ring[0, 2, 1] = "Lilac"; ring[0, 2, 2] = "Stone"; del ring[0, -2, 1]
for q in ((-2, 2, 0), (-2, 2, 1), (-2, 1, 0), (2, 0, 1), (2, 0, 0), (2, -2, 0), (0, -2, 0), (-2, -2, 1)): ring[q] = "Moss"
m.grid("Crown", ring, (s, s, s * 1.15), Matrix.Translation(CROWN) @ Matrix.Rotation(math.radians(13), 4, "X") @ Matrix.Translation((-s / 2, -s / 2, 0)))
