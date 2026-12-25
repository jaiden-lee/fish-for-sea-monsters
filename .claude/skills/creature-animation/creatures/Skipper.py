"""Skipper, a yellow watchman goby with plump cheeks and blue dots. Sheet 01-Coral-Reef-0m/04-06.png, row 1."""
KIND = "Fish"
m = StudModel("Skipper", [("Yellow", "FFD200", True), ("YellowDeep", "F2BE00", True), ("Cream", "FEE6BA", True), ("CreamDeep", "F3D49C", True),
    ("Blue", "007AFB", True), ("Cheek", "FF9478", True), ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Tongue", "FF6F8E", False)], OUT)
c = .2; s = (c, c, c); S = 64
Y = lambda px: (375 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (290 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]

# body: (pixel along the side view, top, bottom, half width in studs)
rows = [(150, 246, 284, .3), (165, 226, 306, .62), (195, 208, 328, .95), (240, 200, 345, 1.12), (300, 202, 350, 1.12), (360, 210, 346, 1.0), (420, 226, 334, .8), (470, 244, 322, .55), (528, 262, 316, .32)]
DOTS = [(1.45, 1.15, .2), (.95, 1.0, .2), (.4, .85, .22), (1.0, .35, .2), (-.2, .55, .2), (.35, .25, .16), (-.8, .5, .2), (-1.3, .15, .18), (-1.85, .1, .16), (-.55, .05, .16)]
def skin(x, y, z):
    if (y - 1.75) ** 2 + (z + .2) ** 2 < .24 and abs(x) > .5: return "Cheek"
    if any((y - a) ** 2 + (z - b) ** 2 < r * r for a, b, r in DOTS) and abs(x) > .25: return "Blue"
    return "Cream" if z < -.32 - .1 * (y < 0) else "Yellow"
body = hull([(Y(a), Z(b), Z(t), w) for a, t, b, w in rows], c, skin)
head = {b: v for b, v in body.items() if (b[1] + .5) * c > 1.0}; torso = {b: v for b, v in body.items() if b not in head}
m.part("Head", (0, 1.0, .2)); m.part("Torso", (0, 0, .2))
eyes(m, "Head", head, c, at=(.85, 2.4, .7), out=(.86, .5, .1), size=1.0)
mouth(m, "Head", head, c, z=.05, pattern=["X......X", "XXXXXXXX", ".XXTTXX.", "..XXXX.."], colors={"T": "Tongue"})
m.grid("Head", head, s); m.grid("Torso", torso, s)

band = lambda oy, oz, near, far, main="Yellow": lambda y, z: "Blue" if near < math.hypot(y - oy, z - oz) < far and int(math.degrees(math.atan2(z - oz, y - oy)) // 13) % 3 else rays((oy, oz), 13, main, main + "Deep")(y, z)
def fin(name, pivot, poly, color): m.part(name, pivot); m.grid(name, upright(poly, c, color), s)
fin("Tail", (0, Y(518), Z(290)), P((505, 272), (540, 236), (572, 212), (596, 234), (604, 282), (596, 328), (574, 352), (540, 330), (505, 308)), band(Y(480), Z(290), .8, 1.3))
fin("DorsalFin", (0, Y(335), Z(212)), P((272, 215), (282, 165), (315, 132), (350, 126), (385, 142), (406, 178), (392, 235)), band(Y(345), Z(250), .5, 1.25))
fin("BackFin", (0, Y(455), Z(238)), P((408, 240), (424, 200), (455, 176), (484, 192), (503, 232), (495, 262)), band(Y(455), Z(270), .3, .95))
fin("AnalFin", (0, Y(442), Z(325)), P((398, 325), (408, 350), (440, 372), (474, 368), (490, 335), (485, 312)), rays((Y(420), Z(300)), 14, "Cream", "CreamDeep"))

side = flat([(0, -.18), (0, .18), (.6, .55), (1.2, .68), (1.6, .45), (1.7, 0), (1.5, -.45), (1.05, -.66), (.5, -.45)], c, rays((-.4, 0), 13, "Yellow", "YellowDeep"))
both_sides(m, "Fin", (.95, .85, -.25), side, (c, c, .15), frame((.85, .9, -.25), (.76, -.65, -.05), (-.2, -.2, 1)))
belly = flat([(0, -.2), (0, .2), (.5, .38), (.95, .3), (1.05, -.05), (.85, -.35), (.4, -.36)], c, rays((-.3, 0), 16, "Cream", "CreamDeep"))
both_sides(m, "Pelvic", (.35, 1.15, -.8), belly, (c, c, .15), frame((.35, 1.15, -.75), (.35, -.45, -.85), (0, 1, -.5)))
