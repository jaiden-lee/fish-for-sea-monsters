"""Scissor, a teal lobster with one big and one small leaf for claws. Sheet 02-Kelp-Forest-50m/16-18.png, row 2."""
KIND = "Lobster"
m = StudModel("Scissor", [("Teal", "23897C", True), ("TealDeep", "1C7469", True), ("Dark", "185A5E", True), ("DarkDeep", "124A4F", True), ("Leaf", "96C814", True), ("LeafDeep", "82B30E", True),
    ("Vein", "DDEB4E", True), ("Yellow", "F5DC34", True), ("YellowDeep", "E6C722", True), ("Cream", "E9DFA6", True), ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Tongue", "FF7F96", False)], OUT)
c = .25; s = (c, c, c)

# head and shell. Rows are (y, bottom, top, half width)
head = hull([(2.55, -.2, .5, .55), (2.3, -.5, .85, .85), (1.8, -.65, 1.08, 1.05), (1.2, -.7, 1.15, 1.08), (.75, -.7, 1.15, 1.0)], c, lambda x, y, z: "Dark" if z < -.5 or y < 1.0 else "Teal")
belly = hull([(1.75, -.9, .3, .7), (1.3, -1.05, .3, .85), (.4, -1.1, .3, 1.02), (-.6, -1.08, .3, 1.0), (-1.4, -.65, .3, .7)], c, lambda x, y, z: "Cream")
shell = lambda x, y, z: "Dark" if y > .75 else "TealDeep" if y < -1.25 or z < 0 else "Teal"
top = hull([(.95, -1.0, 1.15, 1.0), (.6, -1.1, 1.35, 1.25), (-.2, -1.1, 1.45, 1.38), (-.9, -1.1, 1.3, 1.25), (-1.45, -.9, 1.0, .95)], c, shell, power=2.3)
torso = {**belly, **{b: v for b, v in top.items() if (b[2] + .5) * c > -.3}}; torso = {b: v for b, v in torso.items() if b not in head}
m.part("Head", (0, .9, .2)); m.part("Torso", (0, 0, .2))
eyes(m, "Head", head, c, at=(.85, 1.9, .5), out=(.82, .56, .08), size=1.05)
mouth(m, "Head", head, c, z=.0, pattern=["XXXXXXXX", "XXXXXXXX", ".XTTTTX.", ".XTTTTX.", "..XTTX.."], colors={"T": "Tongue"}, size=.11)
m.grid("Head", head, s); m.grid("Torso", torso, s)
# the sprig on the shell: thin plates that follow the steps. One half is drawn, from the middle line out, front row first
SPRIG = ["X", "XX", "XXXX", "X.XXX", "X..XXX", "XX..XX", "XXXX", "X.XXXX", "X..XXXX", "XX...XX", "XXXX", "X.XXX", "X..XX", "XX", "XX", "X"]
high = {}
for i, j, k in torso: high[i, j] = max(high.get((i, j), -99), k)
plates = {(q, 5 - r, (high[q // 2, (5 - r) // 2] + 1) * 5): "Vein" for r, row in enumerate(SPRIG) for i, ch in enumerate(row) if ch == "X" for q in (i, -1 - i)}
m.grid("Torso", plates, (c / 2, c / 2, c / 5))

# tail: four stepped rings, then a fan that lies flat
def ring(y): t = (-1.25 - y) / 2.0; return t, 1 - .1 * (int(t * 8) % 2)
def in_tail(x, y, z): t, k = ring(y); return (abs(x) / ((.98 - .3 * t) * k)) ** 2.6 + (abs(z - .1 + .1 * t) / ((.8 - .3 * t) * k)) ** 2.6 <= 1
def tail_skin(x, y, z):
    n = int(ring(y)[0] * 8)
    return "Vein" if n % 2 == 0 and n and z > .1 and abs(x) > .25 else "Dark" if n % 2 == 0 else "DarkDeep"
tail = solid(in_tail, (-1.2, -3.25, -1), (1.2, -1.25, 1.2), c, tail_skin)
for i in range(-9, 9):
    for j in range(-22, -11):
        x, y = (i + .5) * c, (j + .5) * c + 2.9; r = math.hypot(x, y); a = math.degrees(math.atan2(abs(x), -y)); petal = abs((a + 19) % 38 - 19) / 19; edge = 2.1 - .6 * petal ** 2
        if a > 95 or r > edge: continue
        for k in (-1, 0) if r < edge - .3 else (-1,): tail.setdefault((i, j, k), "Vein" if r > 1.4 and petal < .8 else "Dark" if petal > .66 else "Teal")
m.part("Tail", (0, -1.25, .1)); m.grid("Tail", tail, s)

# legs and feelers
b = .2
for n, (y, back) in enumerate(((.35, .25), (-.3, 0), (-.95, -.3)), 1):
    leg = tube([(.75, y, -.6, .24), (1.25, y + back * .5, -.95, .24), (1.5, y + back, -1.6, .22), (1.55, y + back, -2.3, .13)], b, lambda x, y, z: "Vein" if z < -1.8 else "Dark" if -1.3 < z < -1.1 else "TealDeep")
    m.part(f"RightLeg{n}", (.75, y, -.6)); m.grid(f"RightLeg{n}", leg, (b, b, b))
    m.part(f"LeftLeg{n}", (-.75, y, -.6)); m.grid(f"LeftLeg{n}", mirrored(leg), (b, b, b))
feeler = tube([(.4, 1.85, .95, .17), (.55, 1.5, 1.6, .16), (1.0, .8, 2.1, .16), (1.6, -.1, 2.3, .16)], b, lambda x, y, z: "Vein" if y < .3 else "Dark")
m.part("RightWhisker", (.4, 1.85, .95)); m.grid("RightWhisker", feeler, (b, b, b))
m.part("LeftWhisker", (-.4, 1.85, .95)); m.grid("LeftWhisker", mirrored(feeler), (b, b, b))

# claws: a leaf on a jointed arm. The half under the middle vein is the pincer, so the leaf snips like scissors
def claw(side, poly, tip, gap, upper, lower, at, along, up, elbow):
    def skin(a, b):
        mid = tip[1] * a / tip[0]; i, j = int(a / .2), int(abs(b - mid) / .2)
        if a < .35 + .25 * abs(b): return "Teal"
        if j == 0 and b >= mid: return "Vein"
        low = b < mid; v = (i - j) % gap
        return "Vein" if v == 0 and 0 < j and a < tip[0] - .5 else lower + "Deep" if low and lower == upper else lower if low else upper
    leaf = flat(poly, b, skin, thick=3); under = {q: k for q, k in leaf.items() if (q[0] + .5) * b > .8 and (q[1] + .5) * b < tip[1] * (q[0] + .5) * b / tip[0] - .11}
    f = frame(at, along, up); root = Vector((.85 * side, 1.0, -.45)); n = "Right" if side > 0 else "Left"
    arm = {}
    for p, r, color in ((root, .42, "Dark"), ((root + Vector(elbow)) / 2, .36, "Teal"), (Vector(elbow), .46, "TealDeep"), ((Vector(elbow) + Vector(at)) / 2, .36, "Dark"), (Vector(at), .44, "Teal")): arm.update(ball(p, r, b, color))
    m.part(n + "Claw", root); m.grid(n + "Claw", arm, (b, b, b)); m.grid(n + "Claw", {q: k for q, k in leaf.items() if q not in under}, (b, b, .18), f)
    m.part(n + "Pincer", f @ Vector((.8, -.1, -.18))); m.grid(n + "Pincer", under, (b, b, .18), f)
claw(1, [(0, -.35), (0, .35), (.5, .85), (1.3, 1.2), (2.2, 1.1), (3.0, .6), (3.5, -.1), (3.7, -.85), (3.2, -1.2), (2.55, -1.35), (2.35, -.75), (1.95, -1.45), (1.3, -1.4), (.6, -.95)], (3.7, -.6), 6, "Leaf", "Leaf",
     (1.75, 1.75, -.85), (.12, 1, -.5), (.72, .2, .7), (1.5, 1.2, -.6))
claw(-1, [(0, -.35), (0, .35), (.5, .75), (1.2, .85), (2.0, .6), (2.7, -.1), (2.2, -.3), (1.95, -.6), (1.75, -.25), (1.5, -.75), (1.2, -.3), (.95, -.8), (.5, -.75)], (2.7, 0), 5, "Leaf", "Yellow",
     (-1.7, 1.7, -.9), (-.1, 1, -.5), (-.5, .25, .85), (-1.45, 1.2, -.6))
