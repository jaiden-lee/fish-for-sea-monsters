"""Fanfare, a pennant butterflyfish with wavy stripes and a long sweeping crest. Sheet 01-Coral-Reef-0m/07-09.png, row 1."""
KIND = "Fish"
m = StudModel("Fanfare", [("Yellow", "FDE108", True), ("Amber", "FCBF02", True), ("Cream", "FBE8CB", True), ("CreamDeep", "EBD2B0", True),
    ("Black", "2D2A2E", True), ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Tongue", "FF6F7E", False)], OUT)
c = .2; s = (c, c, c); S = 54
Y = lambda px: (345 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (270 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]
def line(*pts):                          # a wavy stripe edge: x at each height, from (height, x) points in sheet pixels
    def at(py):
        if py <= pts[0][0]: return pts[0][1]
        for (a, x), (b, w) in zip(pts, pts[1:]):
            if py <= b: return x + (w - x) * (py - a) / (b - a)
        return pts[-1][1]
    return at

STRIPES = [(line((160, 275), (195, 272), (215, 270), (250, 277), (280, 279), (310, 275), (342, 261), (360, 255)), "Cream"),
    (line((165, 321), (185, 315), (210, 312), (240, 314), (270, 319), (300, 320), (330, 317), (357, 310)), "Black"),
    (line((152, 360), (170, 345), (190, 336), (215, 340), (260, 346), (300, 350), (340, 345), (360, 340), (372, 345)), "Cream"),
    (line((152, 381), (170, 370), (195, 365), (215, 373), (250, 381), (280, 385), (320, 378), (345, 368), (360, 365), (380, 373)), "Yellow"),
    (line((160, 399), (180, 390), (200, 389), (225, 400), (250, 412), (280, 420), (310, 414), (340, 403), (358, 400), (385, 410)), "Black"),
    (line((175, 424), (200, 419), (225, 424), (255, 436), (262, 475), (308, 475), (315, 434), (340, 428), (358, 430), (380, 439)), "Cream")]
notch = line((202, 462), (255, 443), (282, 449), (312, 437), (340, 446), (372, 462))      # the body ends in two corners with the tail between them
def skin(x, y, z):
    px, py = 345 - y * S, 270 - z * S
    if px > notch(py): return None
    if smile(x, y, z): return smile(x, y, z)
    return next((name for edge, name in STRIPES if px < edge(py)), "Black")
def smile(x, y, z):                      # wraps around the snout, one block thick
    k = math.floor(z / c)
    if y < Y(226): return None
    if k == -3 and abs(x) < .4 or k == -2 and .4 < abs(x) < .8: return "Ink"
    if k == -4 and abs(x) < .2: return "Tongue"
rows = [(172, 276, 291, .16), (188, 272, 299, .24), (205, 264, 309, .48), (225, 245, 321, .78), (245, 215, 333, .9), (270, 193, 347, 1.08), (320, 168, 361, 1.24),
        (360, 153, 376, 1.2), (383, 152, 383, 1.1), (410, 163, 387, .9), (440, 187, 382, .55), (462, 200, 374, .32)]
body = hull([(Y(a), Z(b), Z(t), w) for a, t, b, w in rows], c, skin, power=2.2)
head = {b: v for b, v in body.items() if (b[1] + .5) * c > Y(278)}; torso = {b: v for b, v in body.items() if b not in head}
m.part("Head", (0, Y(278), Z(275))); m.part("Torso", (0, 0, Z(275)))
eyes(m, "Head", head, c, at=(.8, Y(249), Z(264)), out=(.88, .46, .08), size=.95)
for plate, *_ in m.parts["Head"][1][-2:]:  # only the front of each eye is white: its thick edge looks like skin
    for b in plate: plate[b] = plate[b] if b[2] == 0 else "Cream"
m.grid("Head", head, s); m.grid("Torso", torso, s)

def fin(name, pivot, poly, color, half=1): m.part(name, pivot); m.grid(name, upright(poly, c, color, half), s)
# The crest: its front half belongs to the body, and the free end is the fin, so it streams behind like a pennant.
under = line((330, 142), (380, 134), (420, 126), (460, 122), (500, 125), (545, 140))      # the darker lower half
crest = upright(P((216, 248), (222, 232), (238, 202), (265, 174), (299, 151), (340, 132), (380, 118), (420, 111), (462, 109), (505, 114), (530, 124), (547, 138), (543, 147), (520, 137), (490, 134), (460, 135),
    (430, 142), (405, 152), (390, 175), (320, 190), (270, 210), (238, 242)), c, lambda y, z: "Amber" if y < Y(335) and 270 - z * S > under(345 - y * S) else "Yellow", half=2)
crest = {b: v for b, v in crest.items() if b[0] in (-1, 0) or Y(465) < (b[1] + .5) * c < Y(262)}
m.grid("Torso", {b: v for b, v in crest.items() if (b[1] + .5) * c > Y(345) and b not in body}, s)
m.part("DorsalFin", (0, Y(383), Z(230))); m.grid("DorsalFin", {b: v for b, v in crest.items() if (b[1] + .5) * c < Y(345)}, s)
fin("Tail", (0, Y(445), Z(281)), P((436, 266), (470, 243), (497, 219), (513, 226), (523, 245), (528, 278), (522, 316), (510, 334), (495, 341), (470, 320), (436, 298)), rays((Y(425), Z(281)), 15, "Yellow", "Amber"))
side = flat([(-.2, -.2), (-.2, .25), (.2, .36), (.75, .68), (1.15, .82), (1.4, .6), (1.5, 0), (1.4, -.5), (1.15, -.74), (.7, -.6), (.2, -.3)], c, rays((-.6, 0), 12, "Yellow", "Amber"))
both_sides(m, "Fin", (1.1, Y(300), Z(303)), side, (c, c, .15), frame((1.08, Y(300), Z(303)), (.74, -.67, -.02), (-.1, -.1, 1)))
belly = flat([(-.3, -.2), (-.3, .25), (.3, .4), (.8, .38), (1.2, .1), (1.2, -.15), (.8, -.35), (.3, -.35)], c, rays((-.5, 0), 15, "Yellow", "Amber"))
both_sides(m, "Pelvic", (.35, Y(300), Z(346)), belly, (c, c, .15), frame((.38, Y(300), Z(350)), (.35, -.55, -.85), (0, 1, -.6)))
