"""The 20 anchor stations. make_stations.py runs this. Concept art: docs/concept_art/training/anchor-stations.png.

Parts: Body stays still. Drum turns with the rope around DRUM, Wheel at the tip of the arm around TIP, and Anchor hangs from its top at HANG.
Spin1, Spin2 and AnchorSpin turn slowly by themselves. A color that starts with * glows, one glow color per part.
P is the space of the crane: X runs along the arm, Y is up from the base, and +Z looks at the camera. A is the space of the anchor, hanging down from 0.
"""
import math
from mathutils import Matrix, Vector

POST, TIP, DRUM, HANG = (-7.2, -2.3, -3.0), (1, 7, -9), (-6, -.45, .4), (1, 4.6, -9)
YAW = math.degrees(math.atan2(6, 8.2)); REACH = math.hypot(8.2, 6)      # the arm goes from the post to the tip
ARM = 10.8                                                              # height of the middle of the arm in P
P = Matrix.Translation(Vector(POST)) @ Matrix.Rotation(math.radians(YAW), 4, "Y")
A = Matrix.Translation(Vector(HANG)) @ Matrix.Rotation(math.radians(24), 4, "Y")
IRON, IRON2, HANDLE = "#6A7088", "#4A4F66", "#9C3B2C"


def base(s, plank, plank2, foot, trim=None, cap=None):
    """A small platform with four feet, like in the picture."""
    for i in range(3): s.box("Body", plank if i % 2 else plank2, (-6.3, -2.62, -3.8 + i * 2.35), (5.2, .7, 2.35))
    for x in (-8.75, -3.85):
        for z in (-4.65, 1.85):
            s.box("Body", foot, (x, -2.75, z), (1.35, 1.5, 1.35))
            if cap: s.box("Body", cap, (x, -1.9, z), (1.5, .3, 1.5))
    if trim: s.box("Body", trim, (-6.3, -2.55, 2.45), (4, .5, .3)); s.box("Body", trim, (-3.45, -2.55, -1.4), (.3, .5, 5.4))


def drum(s, side, rim, rope, rope2, metal=IRON, handle=HANDLE, hub=None):
    """Two round cheeks on the base, and the drum with the rope and the crank between them."""
    x, y, z = DRUM; s.pivots["Drum"] = DRUM; arch = lambda r, low: [(-r, low), (r, low), (r, .45 * r), (.45 * r, r), (-.45 * r, r), (-r, .45 * r)]
    for k in (-1, 1): s.poly("Body", rim, arch(1.65, -1.55), (x, y, z + k * 1.15), .34); s.poly("Body", side, arch(1.36, -1.5), (x, y, z + k * 1.15), .5)
    for i in range(3): s.prism("Drum", rope if i % 2 else rope2, (x, y, z - .67 + i * .67), 1.2 if i % 2 else 1.06, .68)
    s.prism("Drum", metal, (x, y, z + 1.55), .32, .5, n=6)
    if hub: hub(s, (x, y, z + 1.45))
    s.box("Drum", metal, (x + .5, y - .4, z + 1.75), (1.5, .32, .22), (0, 0, -40)); s.prism("Drum", handle, (x + 1, y - .82, z + 2.2), .24, .9, n=6)


def wheel(s, cheek, rim=IRON2, hub=IRON):
    s.pivots["Wheel"] = TIP; s.prism("Wheel", rim, TIP, .78, .4, "x"); s.box("Wheel", hub, TIP, (.56, .42, .42))
    for k in (-1, 1): s.box("Body", cheek, (TIP[0] + k * .5, TIP[1] + .35, TIP[2]), (.24, 1.5, .9))


def arm(s, colors, thick=1.05, cap=None, brace=None, start=.6, end=None):
    """Colors take turns along the arm."""
    end = end or REACH + .75; n = len(colors); step = (end - start) / n
    for i, c in enumerate(colors): s.box("Body", c, (start + step * (i + .5), ARM, 0), (step, thick, thick), f=P)
    if cap: s.box("Body", cap, (REACH, ARM, 0), (1.7, thick + .22, thick + .22), f=P)
    if brace: s.box("Body", brace, (2.6, 8.7, 0), (.62, 4.7, .62), (0, 0, -46), P)


def anchor(s, main, dark, tip=None, stock=None, gem=None, big=1., ring=None, curl=1.):
    """A chunky anchor. tip: the flukes and the point. gem: what shines in the middle."""
    s.pivots["Anchor"] = HANG; f = A @ Matrix.Scale(big, 4); tip = tip or main; stock = stock or dark
    s.ring("Anchor", ring or dark, (0, -.35, 0), .55, .3, .42, f=f)
    s.box("Anchor", main, (0, -2.75, 0), (.78, 3.9, .82), f=f, taper=(.8, .9)); s.box("Anchor", stock, (0, -1.35, 0), (2.7, .5, .95), f=f)
    for k in (-1, 1): s.box("Anchor", stock, (k * 1.45, -1.35, 0), (.4, .72, 1.05), f=f)
    s.poly("Anchor", tip, [(-.95, -3.95), (.95, -3.95), (1.15, -4.5), (0, -5.6), (-1.15, -4.5)], (0, 0, 0), 1.06, f=f)
    for k in (-1, 1):
        s.box("Anchor", main, (k * 1.45, -4.2, 0), (1.75, .82, .86), (0, 0, k * 27), f); s.box("Anchor", main, (k * 2.42, -3.3, 0), (.74, 1.5, .8), (0, 0, -k * 14 * curl), f)
        s.poly("Anchor", tip, [(k * 1.55, -2.95), (k * 3.45, -3.2), (k * 2.75, -1.5)], (0, 0, 0), .98, f=f)
    if gem: s.diamond("Anchor", gem, (0, -4.4, 0), 1.5, 2.2, 2, f=f)


def bolts(s, color, spots, z, size=.26):
    for x, y in spots: s.box("Body", color, (x, y, z), (size, size, .16), f=P)


def stations():
    out = []
    def new(name): s = Station(name); out.append(s); return s

    # 1
    s = new("Dockside"); W, W2 = "#D98A3A", "#B96E28"
    base(s, "#C98A5A", "#B87848", IRON); s.box("Body", W, (0, 6.1, 0), (1.9, 9.4, 1.9), f=P); s.box("Body", IRON, (0, 1.0, 0), (2.25, 2, 2.25), f=P); s.box("Body", IRON, (0, 10.9, 0), (2.2, 1.5, 2.2), f=P)
    bolts(s, IRON2, [(-.7, 1.6), (.7, 1.6), (-.7, .5), (.7, .5), (-.7, 11.2), (.7, 11.2)], 1.15)
    arm(s, [W], cap=IRON, brace=W2); drum(s, "#9A5A2A", IRON, "#EBC98A", "#D6AE68"); wheel(s, IRON); anchor(s, IRON, IRON2, IRON)

    # 2
    s = new("Bamboo"); G, G2, Y, R = "#8DBB2E", "#6E9A22", "#D9C43A", "#EBD093"
    base(s, "#C98A5A", "#B87848", G2, cap=Y)
    for x, z, h, c in ((-.55, .45, 11.6, G), (.6, .3, 12.3, Y), (0, -.65, 11.9, G2)): s.prism("Body", c, (x, h / 2, z), .62, h, "y", 6, P, studs=False)
    for y in (1.2, 5.2, 9.6): s.box("Body", R, (0, y, 0), (2.7, .75, 2.4), f=P)
    s.prism("Body", Y, (REACH / 2, ARM, 0), .5, REACH + 3, "x", 6, P)
    for x in (2.2, 4.6, 7): s.prism("Body", G2, (x, ARM, 0), .62, .3, "x", 6, P)
    for x in (0, REACH - .1): s.box("Body", R, (x, ARM, 0), (.9, 1.3, 1.3), f=P)
    s.prism("Body", G, (2.6, 8.4, 0), .36, 5.2, "y", 6, P, rot=(0, 0, -46)); drum(s, G, G2, "#EBC98A", "#D6AE68"); wheel(s, G2); anchor(s, "#5C7A2E", "#435C22", "#6E9A22", R)

    # 3
    s = new("Lifeguard"); R, W = "#E0333A", "#FFF6E9"
    base(s, "#F1E3D0", "#FFF6E9", R, cap=W)
    for i in range(6): s.box("Body", W if i % 2 else R, (0, .9 + i * 1.8, 0), (2.1, 1.8, 2.1), f=P)
    s.box("Body", R, (0, 11.1, 0), (2.9, .6, 2.9), f=P); s.box("Body", R, (0, 11.8, 0), (2.5, .9, 2.5), f=P, taper=.45)
    arm(s, [R, W, R, W, R, W], cap=W, brace=W); s.ring("Body", [R, W], (0, 7.2, 1.3), 1.15, .62, .5, 8, (0, 0, 22.5), P)
    drum(s, R, W, "#EBD9B8", "#D8C197"); wheel(s, R); anchor(s, W, "#C9CEDB", R, "#C9CEDB")

    # 4
    s = new("Marina"); B, B2, W = "#2467D6", "#1A4CA8", "#FFF6E9"
    base(s, "#F1E3D0", "#E4D3BC", B, cap=B2); s.box("Body", B, (0, 5.7, 0), (1.9, 11.4, 1.9), f=P); s.box("Body", W, (0, .9, 0), (2.3, 1.8, 2.3), f=P); s.box("Body", W, (0, 9.6, 0), (2.25, 1.5, 2.25), f=P); s.box("Body", B2, (0, 11.6, 0), (2.5, .5, 2.5), f=P)
    bolts(s, W, [(0, y) for y in (3, 4.6, 6.2, 7.8)], 1); arm(s, [B], cap=W, brace=W); s.box("Body", W, (5.2, ARM, 0), (3.4, .35, 1.2), f=P)
    drum(s, B, W, "#F1E3D0", "#D8C197"); wheel(s, W); anchor(s, W, "#C9CEDB", B, "#C9CEDB"); s.box("Anchor", B, (0, -2.6, 0), (.86, .8, .92), f=A)

    # 5
    s = new("Canopy"); G, G2, C, W = "#5E9A3C", "#457A2C", "#FFE9B8", "#A9652F"
    base(s, "#B87848", "#A9652F", G); s.box("Body", G2, (0, 5.4, 0), (1.9, 10.8, 1.9), f=P); s.box("Body", IRON, (0, .9, 0), (2.3, 1.8, 2.3), f=P); arm(s, [W], .9, brace=G)
    for z in (-1.75, 1.75): s.box("Body", G, (4.4, 11.75, z), (13, .5, .5), f=P)
    s.box("Body", G, (4.4, 13.1, 0), (13.2, .5, .6), f=P)
    for k in (-1, 1):
        for i in range(4): s.box("Body", C if i % 2 else "#F4D592", (-.45 + i * 3.23, 12.45, k * .95), (3.23, .22, 2.15), (k * 33, 0, 0), P)
        for i in range(8): s.poly("Body", C if i % 2 else "#F4D592", [(-.78, .3), (.78, .3), (.5, -.5), (-.5, -.5)], (-1.25 + i * 1.62, 11.5, k * 2.05), .16, f=P)
    drum(s, G, G2, "#EBC98A", "#D6AE68"); wheel(s, G2); anchor(s, "#A8842F", "#7F6222", "#C49B3A")

    # 6
    s = new("Driftglass"); F, F2, G, G2 = "#B9C3D1", "#94A1B5", "#4FE0E6", "#28BFCB"
    base(s, "#CBD3DE", "#B9C3D1", F2); s.box("Body", G, (0, 5.6, 0), (1.7, 10.6, 1.7), f=P)
    for x in (-.95, .95): s.box("Body", F, (x, 5.7, .95), (.42, 11.4, .42), f=P); s.box("Body", F, (x, 5.7, -.95), (.42, 11.4, .42), f=P)
    for y in (.5, 5.4): s.box("Body", F, (0, y, 0), (2.4, .7, 2.4), f=P)
    s.box("Body", F, (0, 11.6, 0), (2.5, .8, 2.5), f=P, taper=(.55, 1), lean=(.4, 0)); s.poly("Body", F2, [(1, .9), (2.6, .9), (1, 4.6)], (0, 0, 0), 1.2, f=P); s.poly("Body", G2, [(1.1, 1.2), (2.1, 1.2), (1.1, 3.6)], (0, 0, 0), 1.4, f=P)
    arm(s, [F], .55, brace=F, cap=F2); s.box("Body", G, (5.2, ARM + .55, 0), (7.6, .75, .7), f=P); s.box("Body", F, (5.4, ARM + 1.1, 0), (9.2, .35, .9), f=P)
    drum(s, F, F2, "#4FE0E6", "#28BFCB"); wheel(s, F); anchor(s, G, F2, "#7DF0F0", F)

    # 7
    s = new("Salvage"); R, R2, D = "#C4622D", "#9C4A20", "#6B5A55"
    base(s, "#A8613A", "#8F5230", R2, cap=D); s.box("Body", R, (0, 5.8, 0), (2.4, 11.2, 2.2), f=P, taper=(.72, .85)); s.box("Body", D, (0, 10.6, 0), (2.1, 1.7, 2.2), f=P); s.box("Body", R2, (0, .8, 0), (2.9, 1.6, 2.6), f=P)
    s.box("Body", D, (0, 3.9, 1.08), (1.7, 3, .3), (-2, 0, 0), P)
    for i in range(3): s.box("Body", "#3E3533", (0, 3 + i * .9, 1.2), (1.4, .3, .3), f=P)
    for y, x in ((7.2, -.3), (8.6, .45)): s.box("Body", D, (x, y, .95), (.8, .6, .3), f=P)
    for y in (-.65, .65): s.box("Body", R if y > 0 else R2, (5.6, ARM + y, 0), (10, .42, .8), f=P)
    for i in range(6): s.box("Body", R2 if i % 2 else D, (1.9 + i * 1.35, ARM, 0), (.3, 1.7, .5), (0, 0, 45 if i % 2 else -45), P)
    s.box("Body", R, (REACH, ARM, 0), (1.6, 1.8, 1.2), f=P); s.box("Body", R, (2.5, 8.3, 0), (.55, 4.6, .55), (0, 0, -46), P)
    drum(s, R, R2, "#DDBE8A", "#C09C62"); wheel(s, D); anchor(s, R, D, R2, D); s.box("Anchor", D, (0, -3, 0), (.84, .6, .88), f=A)

    # 8
    s = new("Regalia"); G, G2, O = "#137A54", "#0C5A40", "#F2C23A"
    base(s, "#F6E6C6", "#EAD5AC", G, cap=O); s.box("Body", G, (0, 4.6, 0), (2.1, 9.2, 2.1), f=P); s.box("Body", O, (0, .6, 0), (2.7, 1.2, 2.7), f=P); s.box("Body", O, (0, 9.4, 0), (2.7, .6, 2.7), f=P)
    for x in (-.98, .98): s.box("Body", O, (x, 5, .98), (.3, 8, .3), f=P)
    s.box("Body", G, (-1.6, 3, 0), (1.2, 4.8, 1.7), f=P); s.box("Body", O, (-1.6, 5.5, 0), (1.4, .4, 1.9), f=P)
    for i, a in enumerate((58, 29, 0, -29)): s.box("Body", G if i % 2 else O, (-math.sin(math.radians(a)) * 2, 9.5 + math.cos(math.radians(a)) * 1.9, .1 * (i % 2)), (1.05, 3.6, .9 - .15 * (i % 2)), (0, 0, a), P, taper=(1.5, 1))
    arm(s, [G], .85, cap=O, brace=O)
    for y in (-.5, .5): s.box("Body", O, (5.2, ARM + y, 0), (9, .24, 1), f=P)
    drum(s, G, O, "#F0D9A0", "#D9BC74", O, G2); wheel(s, O, G2, O); anchor(s, O, O, O, G, gem="#1FA873"); s.box("Anchor", G, (0, -2.8, 0), (.5, 2.2, .96), f=A)

    # 9
    s = new("Afterglow"); N, N2, K = "#2E2A66", "#221F4E", "*#FF3FA4"; K2 = "#F0389A"
    base(s, N, N2, N2, cap=K2); s.box("Body", N, (0, 5.4, 0), (2.1, 10.8, 1.9), f=P); s.poly("Body", N2, [(-1.7, 0), (1.9, 0), (1.05, 3.2), (-1.7, 5)], (0, 0, 0), 2.3, f=P); s.poly("Body", K2, [(-1.9, 11), (1.6, 11), (2, 11.7), (-1.9, 12.6)], (0, 0, 0), 2.4, f=P)
    s.poly("Body", K, [(-1.4, .6), (-.7, .6), (-.7, 3.2), (1, 5.4), (1, 6.4), (-1.4, 3.6)], (0, 0, 1.18), .24, f=P)
    for i in range(4):
        for j in range(3): s.box("Body", "#FFFFFF" if (i + j) % 2 else "#14122E", (-.78 + i * .52, 8.1 + j * .52, 1), (.52, .52, .14), f=P)
    arm(s, [N], cap=N2, brace=N2); s.box("Body", K, (5.2, ARM + .1, 0), (6.6, .34, 1.2), f=P); s.box("Body", K2, (5.6, ARM + .62, 0), (9.6, .22, .8), f=P)
    drum(s, N, N2, "#FF5DB4", "#E0338F", handle=K2); wheel(s, N2, K2); anchor(s, N, N2, K2, N2); s.box("Anchor", K, (0, -2.9, 0), (.3, 2.4, .98), f=A)

    # 10
    s = new("Moonrise"); L, L2, C, O = "#7C82D9", "#5C60B8", "#F3E6D0", "#FFB93D"
    base(s, "#B9B8EC", "#A3A3E0", L, cap=C); s.box("Body", L, (0, .9, 0), (2.8, 1.8, 2.2), f=P)
    for i in range(7):                                                    # the crescent, thick in the middle and thin at its ends
        a = math.radians(74 + i * 35); w = .5 + 2 * math.sin(math.pi * (i + .5) / 7); r = 5.1 - w / 2
        s.box("Body", C, (.5 + 5.1 * math.cos(a), 6.6 + 5.1 * math.sin(a), 0), (.5, 3.1, 1.5), (0, 0, math.degrees(a)), P); s.box("Body", L if i % 2 else L2, (.5 + r * math.cos(a), 6.6 + r * math.sin(a), 0), (w, 2.75, 1.25), (0, 0, math.degrees(a)), P)
    s.box("Body", L2, (.9, 6.2, 0), (1.1, 9, .9), f=P); s.star("Body", "*" + O, (-3.1, 6.6, .75), 1.35, .4, .3, f=P); s.star("Body", "*" + O, (-2.2, 9.6, .75), .6, .18, .25, f=P); s.star("Body", "*" + O, (-2, 3.6, .75), .6, .18, .25, f=P)
    arm(s, [L], .8, cap=C, brace=C); s.box("Body", C, (5.4, ARM + .55, 0), (9.6, .34, 1.05), f=P); drum(s, L, C, "#A9ADF5", "#8388E0"); wheel(s, L2, C); anchor(s, L, L2, C, L2, gem="*" + O)

    # 11
    s = new("Pressure"); B, B2, O, O2 = "#3B5A9A", "#2B4478", "#F5B731", "#C98A1E"
    base(s, B2, "#33508A", B, cap=O2); s.box("Body", B, (0, 5.4, 0), (2.1, 10.8, 2.1), f=P)
    for y in (.8, 8.4): s.box("Body", B2, (0, y, 0), (2.6, 1.1, 2.6), f=P)
    bolts(s, O, [(x, y) for y in (.8, 8.4) for x in (-.9, .9)], 1.35); s.prism("Body", O, (0, 11, .3), 1.65, 2.3, f=P); s.prism("Body", "#FFF1C9", (0, 11, 1.5), 1.25, .2, f=P); s.box("Body", "#14183A", (0, 11.4, 1.65), (.2, .9, .14), f=P); s.box("Body", "#E0333A", (.3, 11, 1.65), (.75, .2, .14), f=P)
    s.prism("Body", O, (-1.9, 2.4, .3), .42, 4.8, "y", 6, P); s.prism("Body", O, (-1.3, 4.9, .3), .42, 1.6, "x", 6, P); s.box("Body", O2, (-1.9, 4.9, .3), (1.05, 1.05, 1.05), f=P); s.box("Body", O2, (-1.9, 1.2, .3), (1.1, .4, 1.1), f=P)
    arm(s, [B], cap=B2, brace=B2)
    for x in (4, 7.2): s.prism("Body", O, (x, ARM + .9, 0), .3, .9, "y", 6, P); s.box("Body", O2, (x, ARM + 1.35, 0), (.75, .75, .75), f=P)
    s.prism("Body", O, (5.6, ARM + 1.35, 0), .3, 2.6, "x", 6, P); drum(s, B, B2, "#E8CB94", "#CBA768", handle=O); wheel(s, B2, O2); anchor(s, B, B2, B2, B2); s.prism("Anchor", O, (0, -4.4, 0), .5, 1.3, f=A); s.box("Anchor", O, (0, -2.5, 0), (.3, .3, .95), f=A)

    # 12
    s = new("Rift"); K, K2, M = "#30343F", "#22252E", "*#4DF5C0"; M2 = "#4DF5C0"
    base(s, K2, K, K2); s.box("Body", M2, (-6.3, -2.35, 2.35), (3.6, .3, .3)); s.box("Body", K, (-.2, 3.2, 0), (2.7, 6.4, 2.2), (0, 0, 5), P, taper=(.7, .85)); s.box("Body", K2, (-.2, 8.6, 0), (2, 6, 2), (0, 0, -9), P, taper=(1.45, 1.1))
    s.poly("Body", K, [(-2.2, 11), (-.6, 13.4), (1.6, 12.2), (2.1, 10.4), (0, 9.6)], (0, 0, 0), 1.9, f=P); s.poly("Body", K, [(-1.4, 1), (-2.7, 4.6), (-1.6, 7.4), (-.6, 5)], (0, 0, .2), 1.6, f=P)
    s.poly("Body", M, [(-1.45, 6.2), (-.35, 8.1), (.75, 6.2), (-.35, 4.3)], (0, 0, 1.15), .3, f=P); s.poly("Body", K2, [(-.95, 6.2), (-.35, 7.2), (.25, 6.2), (-.35, 5.2)], (0, 0, 1.2), .36, f=P); s.poly("Body", M, [(-.6, 6.2), (-.35, 6.75), (-.1, 6.2), (-.35, 5.65)], (0, 0, 1.25), .4, f=P)
    s.poly("Body", M, [(.2, 9.4), (.65, 9.6), (.9, 12), (.4, 11.2)], (0, 0, 1.0), .3, f=P); arm(s, [K2, K, K2], cap=K, brace=K); s.poly("Body", M, [(2.6, ARM - .1), (6, ARM + .3), (8.6, ARM + .1), (6, ARM - .15)], (0, 0, 0), 1.25, f=P)
    drum(s, K, K2, "#6FF7CF", "#33CF9E"); wheel(s, K2, K2, M2); anchor(s, K, K2, K, K2, gem=M)

    # 13
    s = new("Foundry"); C, C2, D, F = "#B5622E", "#8E4822", "#6A3A24", "*#FFA51F"
    base(s, C2, "#9C5228", D, cap=C); s.box("Body", D, (0, 1.1, 0), (3, 2.2, 2.7), f=P); s.prism("Body", C, (0, 5.2, 0), 1.75, 6.2, "y", 8, P); s.box("Body", C2, (0, 10.1, 0), (2.2, 3.6, 2.2), f=P)
    for y in (2.6, 8): s.prism("Body", D, (0, y, 0), 1.95, .6, "y", 8, P)
    for x in (-.85, 0, .85): s.box("Body", F, (x, 5.4, 1.5 - .25 * abs(x)), (.5, 3, .4), f=P)
    s.box("Body", D, (0, 12, 0), (2.7, .6, 2.7), f=P); s.prism("Body", C, (-2.9, 6.6, 0), .45, 6.6, "y", 6, P); s.prism("Body", C, (-2, 10, 0), .45, 1.8, "x", 6, P); s.prism("Body", C, (-2.2, 3.4, 0), .45, 1.5, "x", 6, P)
    for y in (3.4, 10): s.box("Body", D, (-2.9, y, 0), (1.1, 1.1, 1.1), f=P)
    arm(s, [C], cap=D, brace=C2); bolts(s, "#F2C23A", [(3, ARM), (5, ARM), (7, ARM)], .58, .34); drum(s, C, D, "#FFB03A", "#E8861C"); wheel(s, D, C2); anchor(s, C, D, C2, D, gem=F)

    # 14
    s = new("Glacier"); I, I2, I3, W = "#7CC8F2", "#4FA6E0", "#A9E2FA", "#FFFFFF"
    base(s, I3, "#8FD3F5", I2, cap=W); s.gem("Body", I2, (0, -.2, -.3), 3, 12, (0, 0, 2), P, .2); s.gem("Body", I3, (-1.2, -.2, .3), 2.1, 13.6, (0, 20, 4), P, .28); s.gem("Body", I, (1.1, 0, .4), 1.9, 8.4, (0, 0, -7), P, .3); s.gem("Body", I, (-2, 0, .6), 1.6, 6, (0, 30, 16), P, .35); s.gem("Body", I3, (1.6, 0, 1), 1.3, 4, (0, 0, -20), P, .4); s.gem("Body", I2, (-.4, 0, 1.3), 1.3, 5, (8, 0, 4), P, .4)
    arm(s, [I2, I, I2], brace=I3, cap=I); s.gem("Body", I3, (1, ARM - .3, .1), 1.5, 5.5, (0, 0, -80), P, .4); s.gem("Body", I, (8.8, ARM + .1, .1), 1.2, 4.4, (0, 0, 84), P, .5)
    for x, w in ((.4, 2.4), (4, 2.6), (7.6, 2.2)): s.box("Body", W, (x, ARM + .6, 0), (w, .55, 1.4), f=P, taper=.8)
    drum(s, I, I2, "#C9EEFC", "#8FD3F5"); s.box("Body", W, (DRUM[0], DRUM[1] + 1.7, DRUM[2] + 1.15), (1.5, .35, .7), taper=.8); s.box("Body", W, (-4.6, -2.2, 2.35), (2.4, .4, .5)); wheel(s, I2, I, W); anchor(s, I, I2, I3, I2, gem="*#7AD4FA")

    # 15
    s = new("Tempest"); K, K2, Y = "#3E404C", "#2A2C36", "*#FFD91F"; Y2 = "#FFD91F"
    base(s, K, "#4A4C5A", K2, cap=Y2); s.box("Body", K, (0, 2.8, 0), (2.4, 5.6, 2.2), (0, 0, 7), P); s.box("Body", K2, (-.4, 7.8, 0), (2.2, 5.6, 2.1), (0, 0, -8), P); s.poly("Body", K, [(-2.1, 9.4), (-1.6, 12.8), (.4, 11.6), (2, 12.2), (1.3, 9.4)], (0, 0, 0), 1.8, f=P); s.poly("Body", K2, [(-1.3, 0), (-2.9, 3.6), (-1.9, 6.6), (-.8, 4)], (0, 0, .1), 1.7, f=P)
    zig = [(.9, 12.3), (-1.5, 7.4), (-.2, 7.4), (-1.3, 3.8), (.1, 4.2), (-.6, .8), (1.4, 5.4), (.2, 5.2), (1.6, 8.8), (.4, 8.6)]; s.poly("Body", Y, zig, (0, 0, 1.15), .4, f=P)
    for i, c in enumerate((K, K2, K)): s.box("Body", c, (2.2 + i * 3.35, ARM + (.25, -.2, .1)[i], 0), (3.7, 1.1, 1.1), (0, 0, (-7, 9, -5)[i]), P)
    s.poly("Body", Y, [(1.4, -.6), (4.6, .35), (4.4, -.25), (8.4, .75), (5.2, -.5), (5.5, .1)], (0, ARM, 0), 1.3, f=P); s.box("Body", K2, (REACH, ARM, 0), (1.6, 1.35, 1.35), f=P); s.box("Body", K, (2.6, 8.6, 0), (.62, 4.6, .62), (0, 0, -46), P)
    drum(s, K, K2, "#FFDF4A", "#E3B512"); wheel(s, K2, K2, Y2); anchor(s, K, K2, K, K2); s.poly("Anchor", Y, [(.35, -2.2), (-.55, -3.9), (0, -3.9), (-.35, -5.2), (.6, -3.5), (.05, -3.5)], (0, 0, 0), 1.24, f=A)

    # 16
    s = new("Magma"); K, K2, K3, L = "#4E3A3C", "#3B2B2E", "#614749", "*#FF6A1A"
    base(s, K2, K, K3); s.box("Body", L, (0, 5.4, 0), (1.5, 10.8, 1.5), f=P)
    for i, (x, y, z, w, h, r, c) in enumerate(((-.6, 1.2, .1, 2.6, 2.5, 8, K), (.7, 3.3, 0, 2, 2, -12, K2), (-.7, 4.9, .1, 2.2, 2.4, 14, K3), (.6, 6.7, 0, 1.9, 1.9, 20, K), (-.8, 8.2, .1, 2.6, 2.7, -14, K2), (.7, 9.8, 0, 2.1, 1.9, 10, K3), (-.6, 11.6, 0, 2.6, 2.2, 12, K))): s.box("Body", c, (x, y, z), (w, h, 2.3), (0, 12 * (-1) ** i, r), P, taper=.8)
    s.box("Body", L, (5.2, ARM, 0), (9.4, .72, .72), f=P)
    for i in range(5): s.box("Body", (K, K3, K2)[i % 3], (2 + i * 1.95, ARM + .1 * (-1) ** i, 0), (1.7, 1.25, 1.25), (12 * (-1) ** i, 0, 9 * (-1) ** i), P, taper=.85)
    s.box("Body", K, (2.7, 8.6, 0), (.8, 4.4, .8), (0, 0, -46), P); s.box("Body", L, (-6.6, -2.4, 2.32), (3.2, .25, .35)); drum(s, K3, K2, "#FF9A3A", "#E8661C"); wheel(s, K2, K2, K3); anchor(s, K, K2, K3, K2); s.poly("Anchor", L, [(.18, -1.8), (-.2, -3.2), (.05, -3.7), (-.5, -4.4), (0, -5.3), (.5, -4.4), (.25, -3.6), (.3, -2.9)], (0, 0, 0), 1.2, f=A)

    # 17
    s = new("Supernova"); R, R2, O, O2 = "#C92A2F", "#9E1F28", "#FFC42E", "#E09A1C"
    base(s, "#D98A3A", "#C27530", R2, cap=O); s.box("Body", O, (0, 4, 0), (1.9, 8, 1.9), f=P); s.box("Body", O2, (0, .8, 0), (2.8, 1.6, 2.6), f=P); s.box("Body", O2, (0, 7.4, 0), (2.5, .6, 2.4), f=P); at = P @ Vector((0, 10.6, .5))
    s.pivots["Spin1"] = tuple(at); s.spins["Spin1"] = dict(axis=list((P.to_3x3() @ Vector((0, 0, 1)))), speed=22); s.box("Body", O2, (0, 9.6, -.5), (1.6, 4.4, 1), f=P)
    s.star("Spin1", O, (0, 10.6, .6), 3.1, 2.05, .7, 10, f=P); s.prism("Spin1", R, (0, 10.6, .8), 1.75, .8, n=10, f=P); s.star("Spin1", "*#FFB52E", (0, 10.6, 1.1), 1.6, .62, .6, 8, f=P)
    for x, y, h in ((-1.75, 6.2, 3.6), (3.6, 10, 2.6)): s.poly("Body", R, [(-.75, 0), (.75, 0), (.75, -h), (0, -h + .8), (-.75, -h)], (x, y, .75), .25, f=P); s.box("Body", O, (x, y, .75), (1.9, .35, .5), f=P); s.diamond("Body", O, (x, y - 1.2, .75), .7, 1, .6, f=P)
    arm(s, [O], cap=O2, brace=O2); s.box("Body", R, (5.6, ARM, 0), (7, .4, 1.2), f=P); drum(s, O, R, "#E8474A", "#B8262C", O, R); wheel(s, O2, R, O); anchor(s, O, O2, O, R); s.box("Anchor", R, (0, -2.7, 0), (.42, 2.2, .98), f=A); s.star("Anchor", "*#FFB52E", (0, -4.4, 0), 1, .3, 1.3, f=A)

    # 18
    s = new("Void"); K, K2, V = "#33254F", "#241A3A", "*#B565FF"; V2, V3 = "#9A4FE8", "#C08BFF"
    base(s, K2, K, K2, cap=V2); s.box("Body", K, (0, 3, 0), (2.6, 6, 2.3), f=P, taper=(.75, .85)); s.box("Body", K2, (0, 8.4, 0), (2, 5.2, 1.9), f=P, taper=(1.5, 1.15)); s.poly("Body", K, [(-1.9, 6), (0, 9.8), (1.9, 6), (0, 2.6)], (0, 0, .3), 2, f=P)
    s.poly("Body", V, [(-1.05, 6.1), (0, 8.2), (1.05, 6.1), (0, 4)], (0, 0, 1.3), .3, f=P); s.poly("Body", K2, [(-.62, 6.1), (0, 7.3), (.62, 6.1), (0, 4.9)], (0, 0, 1.35), .36, f=P); s.poly("Body", V, [(-.3, 6.1), (0, 6.7), (.3, 6.1), (0, 5.5)], (0, 0, 1.4), .4, f=P)
    for x, y, w, h, r, c in ((-.9, 10.4, 1.5, 4.2, 14, V2), (.5, 10.8, 1.2, 3, -8, V3), (-1.7, 8.8, 1.2, 3, 42, V3), (-1.4, 0, 1.4, 3.8, 24, V2), (-2, 0, 1, 2.2, 44, V3)): s.gem("Body", c, (x, y, .3), w, h, (0, 0, r), P, .4)
    arm(s, [K2, K, K2], cap=K, brace=K); s.box("Body", V, (5.4, ARM, 0), (5.6, .28, 1.2), f=P); drum(s, K, K2, "#B468FF", "#8A3FE0"); wheel(s, K2, K2, V2); anchor(s, K, K2, K, K2, gem=V); s.diamond("Anchor", V, (0, -1.35, 0), .6, .9, 1.4, f=A)

    # 19
    s = new("EventHorizon"); K, K2, V = "#2C2152", "#1D1638", "*#C06BFF"; V2 = "#8F4BE0"
    base(s, K2, K, K2, cap=V2); s.box("Body", K, (0, 6, 0), (2.3, 11.6, 2.2), f=P, taper=(.78, .8)); s.box("Body", K2, (0, .9, 0), (3.1, 1.8, 2.8), f=P); s.box("Body", K2, (0, 11.8, 0), (2.4, .7, 2.3), f=P); s.star("Body", V, (0, 6, 1.12), 1.5, .32, .4, f=P)
    for i, (y, r, tilt, v) in enumerate(((9.4, 3.5, 16, 50), (11.6, 2.5, -14, -75))):
        f = s.frame((0, y, 0), (90 + tilt, 0, 10), P); n = f"Spin{i + 1}"; s.pivots[n] = tuple(f.translation); s.spins[n] = dict(axis=list((f.to_3x3() @ Vector((0, 0, 1))).normalized()), speed=v); s.ring(n, V, (0, 0, 0), r, .34, .3, 9, f=f)
        for a in range(1 + i): s.diamond(n, "#F1D6FF", (r * math.cos(a * math.pi), r * math.sin(a * math.pi), 0), .8, .8, 1.1, f=f)
    arm(s, [K], .95, cap=K2, brace=K2); s.box("Body", V, (5.6, ARM + .1, 0), (8, .26, 1.1), f=P); drum(s, K, V2, "#D08BFF", "#9A4FE8"); wheel(s, K2, V2); anchor(s, K, K2, K, K2); s.star("Anchor", V, (0, -4.35, 0), .95, .28, 1.3, f=A)
    f = s.frame((0, -3.6, 0), (90, 0, 0), A); s.pivots["AnchorSpin"] = tuple(f.translation); s.spins["AnchorSpin"] = dict(axis=[0, 1, 0], speed=90); s.ring("AnchorSpin", V, (0, 0, 0), 3.5, .3, .28, 9, f=f); s.diamond("AnchorSpin", "#F1D6FF", (3.5, 0, 0), .8, .8, 1, f=f); s.diamond("AnchorSpin", "#F1D6FF", (-3.5, 0, 0), .8, .8, 1, f=f)

    # 20
    s = new("FirstLight"); W, W2, O, O2, I = "#FFFDF5", "#E8E6F6", "#FFD05A", "#E3AE3C", "*#C98CF2"; Q = ("#FFD3EC", "#CFE0FF", "#CDF7EC")
    base(s, W, W2, O2, cap=W); s.box("Body", W, (0, 5, 0), (1.9, 10, 1.9), f=P)
    for x in (-1, 1): s.box("Body", O, (x, 5.4, .75), (.35, 9.6, .7), f=P)
    s.box("Body", O, (0, .7, 0), (2.9, 1.4, 2.6), f=P); s.box("Body", O, (0, 10.2, 0), (2.7, .6, 2.5), f=P); s.gem("Body", I, (0, 10.4, 0), 1.9, 3.8, f=P, point=.45); s.gem("Body", I, (0, 2.4, .9), 1, 3.8, f=P, point=.4)
    for i in range(5): a = 74 - i * 17; L = 6.4 - i * .85; s.poly("Body", (W, Q[0], W2, Q[1], Q[2])[i], [(0, -.5), (L * .75, -.75), (L, .25), (L * .6, .62), (0, .5)], (-1, 7.4 - i * 1.35, -.35 - .02 * i), .5 + .1 * (i % 2), (0, 0, 180 - a + 20), P)
    f = s.frame((0, 11.6, -.4), (12, 0, 0), P); s.pivots["Spin1"] = tuple(f.translation); s.spins["Spin1"] = dict(axis=list((f.to_3x3() @ Vector((0, 0, 1))).normalized()), speed=18); s.ring("Spin1", O, (0, 0, 0), 3, .34, .4, 12, f=f)
    for a in range(2): s.diamond("Spin1", "*#FFC23D", (3 * math.cos(a * math.pi), 3 * math.sin(a * math.pi), 0), .9, .9, .8, f=f)
    for i, (x, y, r) in enumerate(((2, -1, 26), (4.9, .1, 14), (7.9, .45, -2))): s.box("Body", (Q[0], Q[1], Q[2])[i], (x, ARM + y, 0), (3.3, .7, .9), (0, 0, r), P); s.box("Body", O, (x - .1, ARM + y + .5, 0), (3.3, .3, 1.1), (0, 0, r), P)
    s.box("Body", O, (REACH, ARM + .05, 0), (1.8, 1.3, 1.3), f=P); drum(s, W, O, "#FFE79A", "#F2C95A", O, W2, hub=lambda s, at: s.star("Drum", "*#FFC23D", at, 1.2, .5, .3, 8)); wheel(s, O, W2, O); anchor(s, W, O, O, O, gem=I); s.box("Anchor", Q[1], (0, -2.8, 0), (.4, 2, .94), f=A)
    return out
