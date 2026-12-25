"""Star Chain, a row of glowing jellyfish bells, with a big angry one in front. Sheet 07-The-Void-3000m/58-60.png, row 3."""
BELLS = 5; FRONT, PITCH = -5.4, 4.9       # small bells, where the chain starts behind the big bell, and studs from one bell to the next


def KIND(r):
    """Every bell is stiff and turns at the glowing link in front of it, each one a bit later than the one before, so the chain makes a long S.
    The purple frill under the big bell pulses, and all the tendrils trail."""
    X, Y, Z, beat = r["X"], r["Y"], r["Z"], .85
    fins = [r["hinge"]("Head", "Body", Y, [(Z, 6, 0), (X, 3, .9)])]; fins[0]["bones"][0]["name"] = "Crown"
    fins += r["ring"]("Frill", "Crown", -Z, Y, 12, 6, [(13, .3, r["pulse"])])
    for i in range(BELLS):
        fins.append(r["hinge"](f"Bell{i + 1}", f"Bell{i}" if i else "Crown", -Y, [(Z, (13, 17, 19, 20, 21, 22)[i], beat * (i + 1)), (X, (6, 7, 8, 8, 9, 9)[i], beat * (i + 1) + 1.3)]))
        for side, k in (("Right", 1), ("Left", -1)):
            fins.append(r["limb"](f"{side}Tendrils{i + 1}", f"Bell{i + 1}", -Z, [(X, 5, 7, .4), (Y, 5 * k, 5 * k, 1.5)], bones=2, lag=.9, delay=beat * (i + 1) + .8 + .4 * (k < 0)))
    for i in range(3):
        for side, k in (("Right", 1), ("Left", -1)):
            fins.append(r["limb"](f"{side}Arm{i + 1}", "Crown", -Z, [(X, 5, 6, .4), (Y, 4 * k, 4 * k, 1.6)], bones=3, lag=.9, delay=.9 * i + .4 * (k < 0)))
    return dict(spine=["Head", "Body"], wave=0, turn=(0, 0, 0), lobes=None, seconds=3.4, bob=.35, roll=1.5, fins=fins)


m = StudModel("StarChain", [("Cyan", "5FE3FF", True), ("Sky", "3E9BF7", True), ("Blue", "2F6CEB", True), ("Royal", "2850CC", True), ("Purple", "8C62E6", True), ("PurpleDeep", "6E48C6", True),
    ("Navy", "232A73", True), ("Ink", "161A4A", False), ("Gold", "FFC414", True), ("GoldPlain", "FFC414", False), ("White", "FFFFFF", False)], OUT)
def box(part, size, f, color): m.grid(part, {(0, 0, 0): color}, size, f @ Matrix.Translation([-q / 2 for q in size]))
def at(*p): return Matrix.Translation(p)
def turn(degrees, axis): return Matrix.Rotation(math.radians(degrees), 4, axis)

# ---- the big bell: a dark face, a light rim with a beak, a blue dome and a cap. Every side has a gold star with a white heart
c, h = 1.95, 1.65; big = {(i, j, 0): "Navy" for i in (-1, 0, 1) for j in (0, 1, 2)}
for k in (1, 2, 3):
    big.update({(i, j, k): "Cyan" if k == 1 else "Blue" for i in range(-2, 3) for j in range(-2, 3) if abs(i) + abs(j) < 4})
big.update({(i, j, 4): "Cyan" for i in (-1, 0, 1) for j in (-1, 0, 1)})
for i, j, k in big:
    p, q = max(abs(i), abs(j)), min(abs(i), abs(j))
    if k == 4 and q == 0: big[i, j, k] = "Gold" if p else "White"
    elif k == 4: big[i, j, k] = "Blue"
    elif k == 0 and j == 2 and i: big[i, j, k] = "GoldPlain"
m.part("Head", (0, -4.0, .8)); m.grid("Head", big, (c, c, h), at(-c / 2, -c / 2, -2.4))
for k in (1, -1): box("Head", (2.8, .6, .6), at(k * 1.75, 2.5 * c + .1, -.75) @ turn(-24 * k, "Y"), "Ink")
for a in (0, 90, -90):
    for size, deep, color in ((3.1, .5, "GoldPlain"), (1.5, .8, "White")): box("Head", (size, deep, size), turn(a, "Z") @ at(0, 2.5 * c, 2.55) @ turn(45, "Y"), color)
m.grid("Head", {(0, -j, 0): v for j, v in enumerate(("Sky", "Cyan"))}, (1.1, 2.2, 1.2), at(-.55, -4.2, 4.4) @ turn(-14, "X"))      # a fin that sweeps back
box("Head", (1.6, 1.2, 1.3), at(0, 2.5 * c + .5, 0), "Cyan")        # the beak of the hood
m.part("Frill", (0, 0, .4))
for f in (at(4.2, -.6, -1.7) @ turn(-18, "Y") @ turn(90, "Z"), at(-4.2, -.6, -1.7) @ turn(18, "Y") @ turn(90, "Z"), at(0, -4.2, -1.7) @ turn(-18, "X")):
    m.grid("Frill", {(i, 0, 0): "Purple" if i % 2 else "PurpleDeep" for i in (-1, 0)}, (2.6, 1.1, 2.4), f @ at(0, -.55, -1.2))

# ---- arms with a golden tip: they step outward once on the way down
for n, (x, y, out) in enumerate(((1.5, 3.2, (.5, .86)), (3.0, .6, (.95, .3)), (2.0, -2.4, (.75, -.66))), 1):
    both_sides(m, f"Arm{n}", (x, y, -1.6), {(0, 0, 0): "Royal", (0, -1, 0): "Blue", (1, -1, 0): "Cyan", (1, -2, 0): "Gold"}, (1.35, (2.4, 2.0, 2.0)[n - 1], 1.2),
        frame((x, y, -1.6), (*out, 0), (0, 0, 1)) @ turn(12, "Z") @ at(-.6, -1.9, -.6))

# ---- the chain: a blue bell with a light cap and a gold star on each, hung on a golden link
for n in range(BELLS):
    y0 = FRONT - PITCH * n; mid = y0 - 2.55; part = f"Bell{n + 1}"; m.part(part, (0, y0, .7))
    m.grid(part, {(i, j, 0): "Blue" for i in (-1, 0) for j in (-1, 0)}, (2.15, 1.85, 1.6), at(0, mid, 0)); box(part, (3.0, 2.6, 1.1), at(0, mid, 2.05), "Cyan"); box(part, (1.35, 1.35, .5), at(0, mid, 2.6) @ turn(45, "Z"), "GoldPlain")
    box(part, (1.1, 1.9, 1.1), at(0, y0 + .1, .75) @ turn(45, "Y"), "GoldPlain")
    for side, k in (("Right", 1), ("Left", -1)):
        name = f"{side}Tendrils{n + 1}"; m.part(name, (1.2 * k, mid, .1)); m.grid(name, {(0, 0, -1): "Sky", (0, 0, -2): "Gold"}, (1.0, 1.0, 1.5), at(1.2 * k, mid, .15) @ turn(-10 * k, "Y") @ at(-.5, -.5, 0))

K = .855                                   # the whole creature a little smaller, to fit the Void
for name, (pivot, grids) in list(m.parts.items()): m.parts[name] = (pivot * K, [(cells, scale, Matrix.Scale(K, 4) @ f) for cells, scale, f in grids])
