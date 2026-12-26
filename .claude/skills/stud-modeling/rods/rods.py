"""The 15 fishing rods as stud models. make_rods.py runs this. Sheets: docs/concept_art/rods/.

Blender space: the pole goes up (+Z), the reel hangs in front (+Y) and the crank is on the right (+X). The middle of the grip is 0, 0, 0.
That is the space of ReplicatedStorage.ToolModels in Studio: up is +Y there and the front is -Z.
Parts: Body stays still. Reel turns around X at REEL. Any other part, such as Halo, moves on its own. A color that starts with * glows
and becomes its own mesh, because Neon can't come from the texture. All rods share the string and the bobber of make_rods.py.
"""
REEL = (0, .97, 1.5)          # the middle of the reel
TIP = 6.4                     # height of the tip
BACK = [".OOO.", "OOOOO", "OOOOO", "OOOOO", ".OOO."]          # the far side of a reel: fewer, bigger blocks
STEEL, STEEL2, LINE = "#8D93A3", "#5E6475", "#FFF6E9"


class Rod:
    def __init__(self, name, colors):
        """colors: name -> hex. Names that start with * glow."""
        self.name, self.colors, self.pivots, self.grids = name, {"Steel": STEEL, "SteelDark": STEEL2, "Line": LINE, **colors}, {"Body": (0, 0, 0), "Reel": REEL}, []

    def put(self, part, cells, scale, frame):
        for glow in {c for c in cells.values()}:
            key = part + "_" + glow[1:] if glow[0] == "*" else part
            if glow[0] == "*": self.grids.append((key, part, {k: v for k, v in cells.items() if v == glow}, scale, frame))
        plain = {k: v for k, v in cells.items() if v[0] != "*"}
        if plain: self.grids.append((part, part, plain, scale, frame))

    def box(self, part, color, at, size, turn=None):
        """One box, cut into blocks along its longest side so the studs stay square. turn: (axis, degrees) around its middle."""
        size = Vector(size); long = max(range(3), key=lambda k: size[k]); mid = sorted(size)[1]; n = max(1, round(size[long] / max(mid * 2.1, .3)))
        s = size.copy(); s[long] /= n; f = Matrix.Translation(Vector(at)) @ (Matrix.Rotation(math.radians(turn[1]), 4, turn[0]) if turn else Matrix.Identity(4)) @ Matrix.Translation(-size / 2)
        self.put(part, {tuple(i if k == long else 0 for k in range(3)): color for i in range(n)}, s, f)

    def plate(self, part, rows, colors, x0, x1, cell=.18, at=REEL, turn=None):
        """A picture made of blocks, standing upright and seen from the right. Left to right is back to front. A dot is a hole."""
        w, h = len(rows[0]), len(rows); f = Matrix.Translation(Vector(at)) @ (turn or Matrix.Identity(4)) @ Matrix.Translation(Vector((x0, -w * cell / 2, -h * cell / 2)))
        self.put(part, {(0, i, h - 1 - r): colors[ch] for r, row in enumerate(rows) for i, ch in enumerate(row) if ch != "."}, Vector((x1 - x0, cell, cell)), f)

    # ---- the pieces every rod has
    def grip(self, main, band, cap, stripes=None, wide=.46):
        """From the end of the rod up to the reel."""
        self.box("Body", cap, (0, 0, -.93), (wide + .1, wide + .1, .2)); self.box("Body", band, (0, 0, -.78), (wide + .05, wide + .05, .12))
        for i in range(5): self.box("Body", (stripes or main) if i % 2 else main, (0, 0, -.58 + i * .29), (wide - (.05 if i % 2 else 0), wide - (.05 if i % 2 else 0), .29))
        self.box("Body", band, (0, 0, .78), (wide + .06, wide + .06, .14))

    def pole(self, parts, end, guides=(2.75, 4.0, 5.2), ring="Steel", band=None):
        """parts: (top, width, color) from the grip up. guides: heights of the eyes the line goes through."""
        z = .85; width = lambda h: next((w for t, w, _ in parts if h <= t), parts[-1][1])
        for top, w, color in parts: self.box("Body", color, (0, 0, (z + top) / 2), (w, w, top - z)); z = top
        self.box("Body", end, (0, 0, TIP), (parts[-1][1] + .09,) * 3); path = [Vector((0, REEL[1] - .1, REEL[2] + .55))]
        for n, h in enumerate(guides):
            c = .12 - .02 * n; w = width(h); y = w / 2 + c * 1.5 + .02
            if band: self.box("Body", band, (0, 0, h), (w + .09, w + .09, .17))
            self.put("Body", {(i, j, 0): ring for i in range(3) for j in range(3) if (i, j) != (1, 1)}, Vector((c, c, .09)), Matrix.Translation(Vector((-c * 1.5, y - c * 1.5, h - .045)))); path.append(Vector((0, y, h)))
        path.append(Vector((0, parts[-1][1] / 2 + .03, TIP)))
        for a, b in zip(path, path[1:]):
            d = b - a; self.put("Body", {(0, 0, 0): "Line"}, Vector((.035, .035, d.length)), Matrix.Translation(a) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4() @ Matrix.Translation(Vector((-.0175, -.0175, 0))))

    def foot(self, color, wide=.3, long=.8): self.box("Body", color, (0, .27, REEL[2]), (wide, .2, long))

    def spool(self, color, part="Reel", r=.3, half=.2):
        for turn in (0, 45): self.box(part, color, REEL, (half * 2 - (.03 if turn else 0), r * 1.7, r * 1.7), ("X", turn))

    def crank(self, arm, hold, end, x=.36, both=False, length=.62):
        c = Vector(REEL); d = Vector((0, .77, -.64)); self.box("Reel", arm, c + Vector((x, 0, 0)), (.2, .24, .24))
        for s in (1, -1) if both else (1,):
            at = c + d * length * s; self.box("Reel", arm, c + d * length * s / 2 + Vector((x + .1, 0, 0)), (.1, length + .1, .15), ("X", -39.8)); self.box("Reel", hold, at + Vector((x + .32, 0, 0)), (.34, .25, .25)); self.box("Reel", end, at + Vector((x + .53, 0, 0)), (.08, .19, .19))


def rods():
    out = []
    def new(name, **colors): r = Rod(name, {("*" + k[4:] if k.startswith("glow") else k): v for k, v in colors.items()}); out.append(r); return r
    def reel(r, front, colors, back=None, thick=.13, half=.2, spin="Body", cell=.18):
        rows = back or BACK; r.plate("Body", rows, colors, -half - thick, -half, cell * len(front[0]) / len(rows[0])); r.plate(spin, front, colors, half, half + thick, cell)

    r = new("Dockside", Bamboo="#F2A81D", BambooDark="#D08A14", Cork="#7A4A2B", CorkDark="#5E361D", Wrap="#F7E3BF", Iron="#4C5160", Gold="#E0AC35")
    r.grip("Cork", "Wrap", "Iron", "CorkDark"); r.pole([(2.1, .32, "Bamboo"), (2.25, .37, "BambooDark"), (3.5, .28, "Bamboo"), (3.62, .33, "BambooDark"), (4.8, .23, "Bamboo"), (4.9, .28, "BambooDark"), (TIP, .17, "Bamboo")], "Gold", band="Wrap")
    r.foot("Iron"); r.spool("Wrap"); reel(r, ["..OOO..", ".OXXXO.", "OXBXBXO", "OXXXXXO", "OXBXBXO", ".OXXXO.", "..OOO.."], dict(O="SteelDark", X="Iron", B="Steel", H="Steel")); r.crank("Steel", "Gold", "BambooDark")

    r = new("Surge", Blue="#1450DC", Navy="#1D2E66", White="#F6F1E6", Cyan="#35E3F5")
    r.grip("Navy", "Cyan", "Blue", "Blue"); r.pole([(1.95, .4, "Navy"), (2.1, .43, "Cyan"), (3.3, .3, "Blue"), (3.42, .32, "White"), (3.52, .3, "Blue"), (3.64, .32, "White"), (4.9, .23, "Blue"), (TIP, .16, "Blue")], "Cyan", band="Cyan")
    r.foot("Navy"); r.spool("Cyan"); reel(r, ["..WWBBB.", ".WBBBBBB", "WWBCBCBB", "WBBCBCBB", "WWBBBBWW", ".WWWWWW."], dict(W="White", B="Blue", C="Cyan", O="Blue"), thick=.16); r.box("Body", "Blue", (0, .97 + .02, 2.03), (.42, .8, .13)); r.crank("Steel", "Navy", "Cyan", x=.4, both=True, length=.5)

    r = new("Eclipse", Black="#2B2B38", Grey="#56536B", Gold="#EBB12C", glowViolet="#8A35FF", Violet="#7A2BEB")
    r.grip("Black", "Gold", "Gold", "Grey"); r.pole([(2.0, .36, "Black"), (2.15, .41, "Gold"), (2.5, .3, "Black"), (3.4, .3, "Black"), (4.6, .24, "Black"), (TIP, .17, "Black")], "Gold", band="Gold")
    for z, h, w in ((3.4, .75, .3), (4.6, .75, .24)): r.box("Body", "*Violet", (0, 0, z), (w + .05, .1, h))
    r.foot("Gold"); r.spool("Violet"); reel(r, ["..OOO..", ".OGGGO.", "OGXXXGO", "OGXXXGO", "OGXXXGO", ".OGGGO.", "..OOO.."], dict(O="Grey", G="Gold", X="Black")); r.crank("Gold", "Black", "Gold")

    r = new("Canopy", Green="#2B6B26", GreenDark="#1E4F1C", Wrap="#F7E3BF", Lime="#A6E01E", Bark="#8A4F2A", BarkDark="#5F3419", Gold="#C79A3C")
    r.grip("Bark", "Wrap", "Steel", "BarkDark"); r.pole([(1.1, .34, "Green"), (1.22, .39, "Gold"), (2.2, .32, "Green"), (2.32, .37, "Gold"), (3.4, .27, "Green"), (3.5, .32, "Gold"), (4.6, .22, "Green"), (4.7, .27, "Gold"), (TIP, .17, "Green")], "Gold", band="Lime")
    r.foot("Steel"); r.spool("Lime"); reel(r, ["..OOO..", ".DDDDD.", "OOOOOOO", "DDDDDDD", "OOOOOOO", ".DDDDD.", "..OOO.."], dict(O="Bark", D="BarkDark")); r.crank("Steel", "Bark", "Lime")
    for s, z in ((1, 2.62), (-1, 3.8)): r.box("Body", "Lime", (s * .26, 0, z), (.3, .06, .2), ("Y", -s * 35))

    r = new("Driftglass", Glass="#6FDCC4", GlassLight="#B4F5E6", White="#EEF3F5", Teal="#24AFA6", Silver="#C3C8D2")
    r.grip("White", "Silver", "GlassLight", "Teal"); r.pole([(1.4, .3, "Glass"), (1.85, .42, "GlassLight"), (2.4, .32, "Glass"), (3.1, .28, "GlassLight"), (3.6, .36, "Glass"), (4.3, .24, "GlassLight"), (4.8, .29, "Glass"), (TIP, .17, "GlassLight")], "Teal", band="Teal")
    r.foot("Silver"); r.spool("Glass"); wheel = ["..OOO..", ".O.O.O.", "O.OOO.O", "OOOHOOO", "O.OOO.O", ".O.O.O.", "..OOO.."]; reel(r, wheel, dict(O="Silver", H="White"), back=wheel, thick=.12, spin="Reel"); r.crank("Silver", "Glass", "GlassLight")

    r = new("Salvage", Rust="#CF6420", RustDark="#9C4414", Teal="#1C6070", Iron="#83858D", Black="#33343C", Yellow="#FFC81A")
    r.grip("Black", "Yellow", "Iron", "Iron"); r.pole([(1.5, .36, "Teal"), (2.1, .42, "Rust"), (2.5, .32, "Teal"), (3.3, .34, "Rust"), (3.6, .3, "RustDark"), (4.4, .24, "Teal"), (5.0, .26, "Rust"), (TIP, .18, "Teal")], "Rust", band="Iron")
    r.foot("Rust"); r.spool("Teal"); reel(r, ["BOOOOOB", "OX...XO", "O.X.X.O", "O..X..O", "O.X.X.O", "OX...XO", "BOOOOOB"], dict(O="Iron", X="Iron", B="Steel"), back=["OOOOO", "O...O", "O...O", "O...O", "OOOOO"], cell=.17)
    for y in (-.51, .51):
        for z in (-.51, .51): r.box("Body", "SteelDark", (0, REEL[1] + y, REEL[2] + z), (.4, .15, .15))
    r.crank("Yellow", "Black", "Yellow")

    r = new("Regalia", Green="#12694A", GreenLight="#2FA878", Gold="#E8B136", GoldDark="#B98420", Ivory="#F8E7CC")
    r.grip("Ivory", "Gold", "Gold", "Ivory"); r.pole([(1.2, .33, "Green"), (1.35, .4, "Gold"), (2.0, .34, "Green"), (2.15, .4, "Gold"), (3.5, .28, "Green"), (4.6, .23, "Green"), (TIP, .17, "Green")], "Gold", band="Gold")
    r.plate("Body", ["G.G.G", "GGGGG", ".GGG."], dict(G="Gold"), -.2, .2, .13, at=(0, 0, 3.25)); r.foot("Gold", .36); r.spool("GreenLight")
    reel(r, ["..GGG..", ".GEEEG.", "GEGEGEG", "GEGGGEG", "GEEGEEG", ".GEEEG.", "..GGG.."], dict(G="Gold", E="Green", O="GoldDark")); r.crank("Gold", "Green", "Gold")

    r = new("Afterglow", Navy="#26264E", NavyLight="#3D3D73", Orange="#FF9518", glowPink="#FF3FB0", glowOrange="#FF8A14")
    r.grip("Navy", "*Pink", "Navy", "NavyLight"); r.pole([(2.1, .38, "Navy"), (3.4, .3, "Navy"), (4.7, .24, "Navy"), (TIP, .17, "Navy")], "Steel")
    for color, z, h, w in (("*Orange", 1.85, .3, .38), ("*Pink", 2.45, .4, .3), ("*Orange", 3.25, .3, .3), ("*Pink", 3.75, .3, .24), ("*Orange", 4.45, .4, .24), ("*Pink", 4.95, .3, .17), ("*Orange", 5.6, .3, .17)): r.box("Body", color, (0, 0, z), (w + .04, w + .04, h) if h < .35 else (w + .05, .12, h))
    r.foot("Navy"); r.spool("Orange"); reel(r, [".NNNNNN.", "NP....NN", "N..NNNOO", "N.NNNOO.", "NNNNNN..", "NPNPNPN.", ".NNNNNN."], dict(N="Navy", P="*Pink", O="*Orange"), back=[".NNN", "N..N", "N.N.", "NNN."], thick=.14, cell=.17); r.crank("Steel", "Navy", "*Pink")

    r = new("Moonrise", Silver="#D3D3DC", White="#F6F4F2", Lilac="#7C82DC", LilacDark="#5F63BC", glowMoon="#62D3FF", Sky="#8FE2FF")
    r.grip("Lilac", "Silver", "Silver", "LilacDark"); r.pole([(1.95, .36, "Lilac"), (2.1, .42, "Silver"), (3.4, .29, "Sky"), (4.6, .23, "Sky"), (TIP, .17, "Sky")], "Silver", band="Silver")
    for z, w in ((2.42, .29), (3.4, .29), (4.55, .23)): r.plate("Body", [".M.", "MMM", ".M."], dict(M="*Moon"), -w / 2 - .03, w / 2 + .03, .1, at=(0, 0, z))
    r.foot("Silver"); r.spool("Sky"); r.plate("Body", ["..SSS..", ".SWWWS.", "SWWLWWS", "SWLLLWS", "SWWLWWS", ".SWWWS.", "..SSS.."], dict(S="Silver", W="White", L="Lilac"), .2, .34, .165)
    r.plate("Body", ["..SSSS", ".SMMS.", "SMMS..", "SMMS..", "SMMS..", ".SMMS.", "..SSSS"], dict(S="Silver", M="*Moon"), -.36, -.2, .22, at=(0, REEL[1], REEL[2])); r.crank("Silver", "Lilac", "*Moon")

    r = new("Pressure", Blue="#1746C8", Black="#2F3038", Grey="#9A9DA8", Yellow="#FFEB1F", glowDial="#FFE81A", Dark="#3E4110")
    r.grip("Black", "Blue", "*Dial", "SteelDark", .5); r.pole([(1.2, .42, "Blue"), (2.1, .46, "Black"), (2.25, .5, "Grey"), (3.6, .31, "Blue"), (4.8, .25, "Blue"), (TIP, .18, "Blue")], "Yellow", band="Grey")
    for z in (1.45, 1.8): r.box("Body", "Yellow", (0, 0, z), (.49, .49, .13))
    r.foot("Black", .4); r.spool("Yellow"); reel(r, ["..OOO..", ".OGGGO.", "OGYDYGO", "OGDDDGO", "OGDDDGO", ".OGGGO.", "..OOO.."], dict(O="Blue", G="Grey", D="Dark", Y="Yellow"), cell=.19, thick=.16)
    r.pivots["Needle"] = (.37, REEL[1], REEL[2]); r.box("Needle", "*Dial", (.38, REEL[1], REEL[2] + .2), (.05, .07, .36)); r.crank("Grey", "Black", "*Dial", x=.42)

    r = new("Rift", Black="#2A2B36", BlackLight="#444658", Green="#1E8F6E", glowRift="#3DFFA2")
    r.grip("Black", "*Rift", "BlackLight", "BlackLight", .48); z = .85; parts = []
    for i, (w, h) in enumerate(((.5, .5), (.36, .35), (.44, .5), (.3, .4), (.38, .5), (.25, .4), (.32, .5), (.2, .4), (.27, .5), (.17, .4), (.21, .4), (.14, .7))): z += h; parts.append((min(z, TIP), w, "BlackLight" if i % 2 else "Black"))
    r.pole(parts, "*Rift", guides=(2.95, 4.2, 5.35))
    for h, w in ((1.7, .46), (2.7, .4), (3.7, .33), (4.7, .3)): r.box("Body", "*Rift", (0, 0, h), (w, w, .1))
    r.foot("Black"); r.spool("*Rift"); reel(r, ["...XXX...", "...XGX...", "..XXXXX..", "..XX.XX..", ".XX...XX.", ".XX...XX.", "XXX...XXX", "XGXXXXXGX", "XXXXXXXXX"], dict(X="Black", G="*Rift"), back=["..X..", ".X.X.", ".X.X.", "XX.XX", "XXXXX"], cell=.155); r.crank("Steel", "Black", "*Rift")

    r = new("Foundry", Coal="#43444E", CoalLight="#666874", Copper="#D98650", CopperDark="#A85C30", Wine="#8E2A30", glowMolten="#FF8A0F")
    r.grip("Wine", "Copper", "Copper", "Coal", .5); r.pole([(2.2, .4, "Coal"), (3.5, .31, "Coal"), (4.8, .25, "Coal"), (TIP, .18, "Coal")], "Copper", band="Copper")
    for z in (1.15, 1.4, 1.65, 1.9): r.box("Body", "Copper", (0, -.04, z), (.5, .5, .12))
    for z, w in ((2.45, .31), (3.35, .31), (4.55, .25), (5.55, .18)): r.box("Body", "*Molten", (0, 0, z), (w + .05, .1, .45))
    r.foot("Copper", .36); r.spool("*Molten"); reel(r, ["..OOO..", ".OCMCO.", "OCCMCCO", "OMMCMMO", "OCCMCCO", ".OCMCO.", "..OOO.."], dict(O="CoalLight", C="Coal", M="*Molten"), cell=.19, spin="Reel", thick=.15); r.crank("Steel", "Coal", "*Molten")

    r = new("Supernova", Red="#D42626", RedDark="#96161B", Gold="#FFC21F", GoldDark="#D9920F")
    r.grip("Red", "Gold", "Gold", "RedDark"); r.pole([(1.1, .32, "Red"), (1.8, .42, "Red"), (2.6, .36, "Red"), (3.6, .29, "Red"), (4.9, .23, "Red"), (TIP, .16, "Red")], "Gold", band="Gold")
    for z, h, w, d in ((1.75, .9, .47, 14), (2.45, .8, .41, -12), (3.55, .8, .33, 12), (4.6, .8, .27, -8)): r.box("Body", "Gold", (0, .04, z), (w, .13, h), ("X", d))
    r.box("Body", "Gold", (0, -.3, 2.2), (.16, .16, .55), ("X", 32)); r.foot("RedDark"); r.spool("Gold")
    reel(r, ["..OOO..", ".OXSXO.", "OXSSSXO", "OSSGSSO", "OXSSSXO", ".OXSXO.", "..OOO.."], dict(O="Red", X="RedDark", S="Gold", G="GoldDark"), cell=.19, spin="Reel"); r.crank("Gold", "Red", "Gold")

    r = new("EventHorizon", Black="#231F30", BlackLight="#443C5C", Violet="#8A38E8", glowHorizon="#D64BFF")
    r.grip("Black", "BlackLight", "BlackLight", "BlackLight", .5); r.pole([(1.9, .44, "Black"), (3.2, .3, "Violet"), (4.5, .24, "Violet"), (TIP, .16, "Violet")], "*Horizon", guides=(3.55, 5.3), band=None)
    for z, w in ((2.15, .48), (3.1, .46), (4.0, .4), (4.9, .34), (5.7, .28)): r.box("Body", "Black", (0, 0, z), (w, w, .24))
    for z, h, w in ((-.05, .9, .5), (1.45, .5, .44), (2.65, .5, .3), (3.55, .5, .28), (4.45, .5, .24)): r.box("Body", "*Horizon", (0, 0, z), (w + .04, .1, h))
    r.foot("Black"); r.box("Reel", "Black", REEL, (.42, .42, .42)); r.box("Reel", "Black", REEL, (.4, .44, .44), ("X", 45)); reel(r, ["..OOO..", ".O...O.", "O.....O", "O.....O", "O.....O", ".O...O.", "..OOO.."], dict(O="BlackLight"), back=[".OOO.", "O...O", "O...O", "O...O", ".OOO."], thick=.1, half=.24)
    ring = ["..OOO..", ".O...O.", "O.....O", "O.....O", "O.....O", ".O...O.", "..OOO.."]
    for n, (axis, deg) in {"Ring1": ("Y", 72), "Ring2": ("Y", -58)}.items(): r.pivots[n] = REEL; r.plate(n, ring, dict(O="*Horizon"), -.04, .04, .255, turn=Matrix.Rotation(math.radians(deg), 4, axis))
    r.crank("BlackLight", "Black", "*Horizon", x=.42)

    r = new("FirstLight", Ivory="#FFF3E2", IvoryDark="#E8D3B4", Gold="#F0B32E", Aqua="#6FEAF5", Rose="#FF9FE0", glowDawn="#FFF0B0", glowAqua="#74F0FF")
    r.grip("Ivory", "Gold", "Gold", "IvoryDark"); r.plate("Body", [".A.", "ARA", ".A."], dict(A="Aqua", R="Rose"), -.14, .14, .16, at=(0, 0, -1.12))
    r.pole([(2.1, .33, "Ivory"), (2.25, .42, "Gold")], "Gold", guides=()); r.grids = r.grids[:-1]      # the pole splits in two around the crystal, so its line is drawn below
    r.grids = [g for g in r.grids if not (g[2] == {(0, 0, 0): "Gold"} and abs(g[4].translation.z - (TIP - .255)) < .02)]
    for s in (1, -1):
        r.box("Body", "Ivory", (0, s * .27, 2.55), (.17, .17, .75), ("X", -s * 35)); r.box("Body", "Gold", (0, s * .45, 3.05), (.22, .2, .55)); r.box("Body", "Ivory", (0, s * .27, 3.55), (.17, .17, .75), ("X", s * 35))
    whole = Rod("x", {}); whole.pole([(3.85, .1, "Gold"), (4.0, .36, "Gold"), (5.2, .23, "Ivory"), (TIP, .16, "Ivory")], "Gold", guides=(4.05, 5.4), band="Gold"); r.grids += [g for g in whole.grids if not (list(g[2].values())[0] == "Gold" and abs(g[3][0] - .1) < .001 and g[4].translation.z < 1)]
    r.box("Body", "Rose", (0, 0, 4.5), (.26, .1, .5)); r.pivots["Crystal"] = (0, 0, 3.05); r.plate("Crystal", ["..A..", ".AAA.", "AARRA", ".RRR.", "..R.."], dict(A="*Aqua", R="Rose"), -.12, .12, .115, at=(0, 0, 3.05))
    r.foot("Gold", .36); r.plate("Reel", ["..S..", ".SSS.", "SSSSS", ".SSS.", "..S.."], dict(S="*Dawn"), -.24, .24, .165); r.spool("Ivory", half=.17, r=.27)
    r.pivots["Halo1"] = r.pivots["Halo2"] = REEL
    for n, deg in (("Halo1", 24), ("Halo2", 66)): r.plate(n, ["..OOO..", ".O...O.", "O.....O", "A.....A", "O.....O", ".O...O.", "..OOO.."], dict(O="Gold", A="Aqua" if n == "Halo1" else "Rose"), -.045, .045, .212, turn=Matrix.Rotation(math.radians(deg), 4, "Z"))
    r.crank("Gold", "Ivory", "Aqua", x=.5)
    return out
