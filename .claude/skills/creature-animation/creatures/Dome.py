"""Dome, a barreleye fish with a clear glass head and two lime tube eyes inside. Sheet 04-Midnight-Zone-400m/28-30.png, row 1."""
KIND = "Fish"
m = StudModel("Dome", [("Indigo", "3A22A0", True), ("IndigoDeep", "261673", True), ("Violet", "6540F0", True), ("VioletDeep", "4F2FCB", True), ("Orchid", "A862FA", True), ("Glass", "3FDCFA", True), ("GlassDeep", "2A8CC6", True),
    ("Shine", "B4F6FF", True), ("Lime", "BEF625", True), ("LimeDeep", "93CF12", True), ("LimeRim", "BEF625", False), ("White", "FFFFFF", False), ("Ink", "14183A", False)], OUT)
c = .32; s = (c, c, c); S = 37.5
Y = lambda px: (330 - px) / S            # sheet pixels to studs, side view
Z = lambda py: (262 - py) / S
P = lambda *pts: [(Y(a), Z(b)) for a, b in pts]

# body: (pixel along the side view, top, bottom, half width in pixels)
rows = [(142, 254, 316, 36), (152, 230, 328, 54), (172, 208, 338, 68), (205, 190, 341, 78), (255, 182, 342, 80), (311, 180, 343, 81), (312, 169, 355, 92), (352, 174, 354, 91), (400, 190, 348, 78), (440, 208, 332, 58), (475, 228, 306, 38), (505, 238, 292, 26)]
FACE = Y(312); BACK = FACE - 2 * c       # the glass ends here, then a collar of body color
def tube_at(y):                          # the lime tubes run back from the eyes, and up and out, just under the glass
    t = min(1, max(0, (Y(178) - y) / (Y(178) - Y(280)))); return math.radians(12 + 24 * t)
def skin(x, y, z):
    x = abs(x); a = math.atan2(z, x)
    if y > FACE:
        far = math.hypot(x, z)
        if Y(284) < y < Y(168) and abs(a - tube_at(y)) * far < .66 and x > .6: return "Lime" if a > tube_at(y) - .1 else "LimeDeep"
        if y < FACE + 2 * c or z < -.95: return "Glass"                    # the rim, the chin and a ring around the face catch the light
        if y > Y(176): return "Shine" if z > 1.05 else "GlassDeep" if far < 1.5 else "Glass"
        if y > Y(202): return "Glass"
        return "Shine" if y > Y(238) and x < 1 and z > 1 else "GlassDeep"
    if y > BACK: return "IndigoDeep"
    if abs(a) < .66 or a > .9:                                              # three arrows on each flank, and on the back
        k = math.floor((Y(348) - y) / c) + (.38 < abs(a) < 1.2)
        if 0 <= k < 10 and k % 4 < 2: return "Orchid"
    return "IndigoDeep" if z < -1.35 or y < Y(478) else "Indigo"
body = hull([(Y(a), Z(b), Z(t), w / S) for a, t, b, w in rows], c, skin, power=2.2)
head = {b: v for b, v in body.items() if (b[1] + .5) * c > BACK}; torso = {b: v for b, v in body.items() if b not in head}
m.part("Head", (0, BACK, 0)); m.part("Torso", (0, 0, 0))
ROUND = [". . W W W W W . .", ". W W W W W W W .", "W W I I I I I W W", "W W I G G I I W W", "W W I G G I I W W", "W W I I I I I W W", "W W I I I I I W W", ". W W I I I W W .", ". . W W W W W . ."]
eyes(m, "Head", head, c, at=(1.05, Y(172), .25), out=(.45, .89, .04), size=1.65, pattern=ROUND, colors={"W": "LimeRim"}, skin="LimeDeep")
mouth(m, "Head", head, c, z=-1.0, size=.15, pattern=["X.....X", "XX...XX", ".XXXXX."])
m.grid("Head", head, s); m.grid("Torso", torso, s)

def fin(name, pivot, poly, color): m.part(name, pivot); m.grid(name, upright(poly, c, color), s)
fin("Tail", (0, Y(490), Z(263)), P((472, 250), (490, 236), (520, 204), (545, 188), (574, 186), (570, 214), (556, 258), (576, 316), (572, 336), (545, 330), (515, 312), (490, 290), (472, 276)), rays((Y(455), Z(263)), 15, "Violet", "Orchid"))
def bands(y, z): q = (330 - y * S - 352) * .82 + (z * S - 90) * .58; return "Orchid" if 22 < q < 36 or 52 < q < 66 else "Violet" if q > -8 else "VioletDeep"
fin("DorsalFin", (0, Y(380), Z(196)), P((322, 200), (322, 178), (338, 140), (352, 126), (400, 119), (438, 121), (446, 140), (432, 178), (424, 212)), bands)
fin("BellyFin", (0, Y(300), Z(340)), P((268, 335), (280, 362), (292, 380), (312, 384), (318, 366), (320, 335)), rays((Y(290), Z(320)), 24, "Violet", "VioletDeep"))
fin("AnalFin", (0, Y(425), Z(326)), P((390, 325), (412, 344), (430, 356), (452, 360), (458, 344), (446, 312)), rays((Y(400), Z(310)), 18, "Violet", "VioletDeep"))
side = flat([(-.3, -.5), (-.3, .5), (.6, .95), (1.5, 1.2), (2.2, 1.0), (2.75, .3), (2.7, -.6), (2.1, -1.0), (1.2, -.95), (.4, -.7)], c, lambda a, b: "Orchid" if abs(b - .55) < .17 or abs(b + .4) < .17 else "Violet")
both_sides(m, "Fin", (1.95, Y(322), Z(306)), side, (c, c, .24), frame((1.95, Y(322), Z(306)), (.74, -.55, -.42), (.2, -.3, 1)))
