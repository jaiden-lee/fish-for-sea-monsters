"""The bobber of every fishing rod, as stud blocks. make_rods.py runs this after rods.py. They get fancier in shop order.

Every bobber keeps the glowing coral *Tip on top, so players always find their hook (style guide). The rest takes the colors and the idea of its rod.
The middle is 0, 0, 0 and the hook points to the front (+Y). The string is tied on at `top`. Colors with * glow and become their own Neon mesh.
Parts: Body stays still. Spin1 and Spin2 turn around the string, each its own way. See BobberMoves in GameConfig.
"""
C, H = .165, .13              # one block of a normal ball: width and height
LURE = "#FF7466"


def disc(n):
    """The blocks of a round shape, n wide, around 0, 0."""
    if n == 1: return [(0, 0)]
    if n == 3: return [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    c = n // 2; return [(i, j) for i in range(-c, c + 1) for j in range(-c, c + 1) if i * i + j * j <= (n / 2) ** 2 - (.3 if n > 5 else 1)]


def rim(n):
    d = set(disc(n)); return [(i, j) for i, j in d if not {(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)} <= d]


class Bobber(Rod):
    def __init__(self, name, colors):
        super().__init__(name, {**colors, "*Tip": LURE}); self.colors.pop("Line"); self.pivots = {k: (0, 0, 0) for k in ("Body", "Spin1", "Spin2")}; self.M = Matrix.Identity(4); self.top = 0

    def put(self, part, cells, scale, frame): super().put(part, cells, scale, self.M @ frame)

    def around(self, n, start=0):
        """for _ in b.around(4): whatever is put here is made n times around the string."""
        for k in range(n): self.M = Matrix.Rotation(math.radians(start + 360 * k / n), 4, "Z"); yield k
        self.M = Matrix.Identity(4)

    def ball(self, layers, part="Body", c=C, h=H, z=None, turn=None):
        """layers: (width, color) from the bottom up. A color can be a function of i, j, where None leaves a hole."""
        z = -len(layers) * h / 2 if z is None else z; cells = {}
        for k, (n, color) in enumerate(layers):
            for i, j in disc(n):
                v = color(i, j) if callable(color) else color
                if v: cells[i, j, k] = v
        self.put(part, cells, Vector((c, c, h)), (turn or Matrix.Identity(4)) @ Matrix.Translation(Vector((-c / 2, -c / 2, z))))

    def belt(self, color, z=0, wide=5, c=C, out=.035, h=.1):
        a, b = wide * c + 2 * out, (wide - 2) * c + 2 * out
        self.box("Body", color, (0, 0, z), (a, b, h)); self.box("Body", color, (0, 0, z), (b, a, h))

    def ring(self, part, color, n=7, cell=.2, h=.09, turn=None, z=0):
        """A flat ring around the string. color can be a function of i, j. turn: (axis, degrees), ..."""
        m = Matrix.Translation(Vector((0, 0, z)))
        for axis, deg in turn or (): m = m @ Matrix.Rotation(math.radians(deg), 4, axis)
        self.put(part, {(i, j, 0): color(i, j) if callable(color) else color for i, j in rim(n)}, Vector((cell, cell, h)), m @ Matrix.Translation(Vector((-cell / 2, -cell / 2, -h / 2))))

    def tie(self, collar, stem, z):
        """The collar, stem and glowing tip on top of whatever ends at height z."""
        self.box("Body", collar, (0, 0, z + .03), (.27, .27, .08)); self.box("Body", stem, (0, 0, z + .16), (.12, .12, .2)); self.box("Body", "*Tip", (0, 0, z + .345), (.19, .19, .19)); self.top = round(z + .44, 3)

    def hook(self, color, z, peg=None, sides=1):
        """A J with a barb under whatever ends at height z."""
        w = .075; self.box("Body", peg or color, (0, 0, z - .025), (.2, .2, .07)); self.box("Body", color, (0, 0, z - .19), (w, w, .3))
        for _ in self.around(sides):
            for size, mid in (((w, .33, w), (0, .1275, -.37)), ((w, w, .17), (0, .255, -.25)), ((w, .1, w), (0, .215, -.2))): self.box("Body", color, (mid[0], mid[1], z + mid[2]), size)


def bobbers():
    out = []
    def new(name, **colors): b = Bobber(name, {("*" + k[4:] if k.startswith("glow") else k): v for k, v in colors.items()}); out.append(b); return b
    turned = lambda deg, axis="X": Matrix.Rotation(math.radians(deg), 4, axis)

    # 1. The classic red and white ball
    b = new("Dockside", Lure=LURE, LureLight="#FF9A86", Pearl="#FFF6E9", PearlDark="#E3D5C4", Ink="#14183A", Butter="#FFD66B")
    b.ball([(3, "PearlDark"), (5, "Pearl"), (5, "Pearl"), (5, "Lure"), (5, "Lure"), (3, "LureLight")]); b.belt("Ink"); b.tie("Butter", "Pearl", .39); b.hook("Steel", -.39, "Butter")

    # 2. A blue racer with a white wave and swept fins
    b = new("Surge", Blue="#1450DC", Navy="#1D2E66", White="#F6F1E6", Cyan="#35E3F5")
    wave = lambda up, down: lambda i, j: up if (i + j) % 2 else down
    b.ball([(1, "Navy"), (3, "Navy"), (5, "White"), (5, wave("White", "Blue")), (5, "Blue"), (5, "Blue"), (3, "Navy")]); b.belt("Cyan", .2); b.tie("Cyan", "White", .455)
    for _ in b.around(3, 60): b.box("Body", "Cyan", (0, .5, .02), (.08, .24, .3), ("X", -28)); b.box("Body", "Blue", (0, .6, -.16), (.08, .16, .22), ("X", -28))
    b.hook("Steel", -.455, "Cyan")

    # 3. A black sun in a gold ring, with violet light coming out behind it
    b = new("Eclipse", Black="#2B2B38", Grey="#56536B", Gold="#EBB12C", glowViolet="#8A35FF")
    b.ball([(3, "Grey"), (5, "Black"), (5, "Black"), (5, "Black"), (5, "Black"), (3, "Grey")]); b.ring("Body", "*Violet", 7, .17, .11); b.ring("Body", "Gold", 7, .2, .08, (("X", 90),))
    b.tie("Gold", "Grey", .57); b.box("Body", "Gold", (0, 0, .48), (.16, .16, .24)); b.hook("Gold", -.6, "Gold")

    # 4. An acorn with leaves
    b = new("Canopy", Green="#2B6B26", Lime="#A6E01E", LimeDark="#7DB81C", Bark="#8A4F2A", BarkDark="#5F3419", Gold="#C79A3C")
    b.ball([(1, "LimeDark"), (3, "LimeDark"), (5, "Lime"), (5, "Lime"), (5, "Lime")], z=-.62); check = lambda i, j: "Bark" if (i + j) % 2 else "BarkDark"
    b.ball([(7, "BarkDark"), (7, check), (5, check), (3, "BarkDark")], c=.15, h=.12, z=0.03); b.belt("Gold", .0, out=.02, h=.09); b.tie("Gold", "Bark", .5)
    for s, turn in ((1, 25), (-1, 205), (.8, 115)):
        for _ in b.around(1, turn): b.box("Body", "Green", (0, .2 * s if s > 0 else .2, .66), (.2, .36, .06), ("X", 28)); b.box("Body", "Lime", (0, .46, .74), (.13, .22, .06), ("X", 8))
    b.hook("Steel", -.62, "Gold")

    # 5. A glass float in a rope net
    b = new("Driftglass", Glass="#6FDCC4", GlassLight="#B4F5E6", White="#EEF3F5", Teal="#24AFA6", Silver="#C3C8D2")
    shine = lambda i, j: "GlassLight" if i - j > 1 else "Glass"
    b.ball([(3, "Teal"), (5, "Glass"), (7, "Glass"), (7, shine), (7, shine), (5, "GlassLight"), (3, "GlassLight")], c=.14, h=.13)
    for z in (-.2, .2): b.belt("White", z, 7, .14 if z == 0 else .13, .03, .06)
    for _ in b.around(4, 0):
        b.box("Body", "White", (0, .52, 0), (.07, .06, .5)); b.box("Body", "Silver", (0, .54, .2), (.13, .08, .13)); b.box("Body", "Silver", (0, .54, -.2), (.13, .08, .13)); b.box("Body", "White", (0, .36, .39), (.07, .36, .06), ("X", -42)); b.box("Body", "White", (0, .36, -.39), (.07, .36, .06), ("X", 42))
    b.box("Body", "Silver", (0, 0, .48), (.36, .36, .1)); b.tie("Teal", "Silver", .53); b.box("Body", "Silver", (0, 0, -.48), (.3, .3, .08)); b.hook("Silver", -.5, "Teal")

    # 6. An old sea mine
    b = new("Salvage", Rust="#CF6420", RustDark="#9C4414", Teal="#1C6070", Iron="#83858D", Black="#33343C", Yellow="#FFC81A")
    rust = lambda i, j: "RustDark" if (i * 2 + j) % 5 == 0 else "Rust"; hazard = lambda i, j: "Yellow" if (i - j) % 4 < 2 else "Black"
    b.ball([(3, "Teal"), (5, "Teal"), (7, rust), (7, hazard), (7, rust), (5, rust), (3, "RustDark")], c=.14, h=.14)
    for _ in b.around(4, 45): b.box("Body", "Iron", (0, .53, 0), (.19, .14, .19)); b.box("Body", "Yellow", (0, .66, 0), (.1, .16, .1))
    for _ in b.around(4): b.box("Body", "Iron", (0, .42, .36), (.15, .2, .15), ("X", 45)); b.box("Body", "Black", (0, .52, .46), (.09, .13, .09), ("X", 45)); b.box("Body", "Iron", (0, .42, -.36), (.15, .2, .15), ("X", -45))
    b.box("Body", "Iron", (0, 0, .52), (.32, .32, .1)); b.tie("Yellow", "Iron", .56); b.hook("Iron", -.49, "Black", 2)

    # 7. A royal jewel with a crown
    b = new("Regalia", Green="#12694A", GreenLight="#2FA878", Gold="#E8B136", GoldDark="#B98420", Ivory="#F8E7CC")
    cut = lambda i, j: "GreenLight" if abs(i) == abs(j) or i * j == 0 else "Green"
    b.ball([(1, "GoldDark"), (3, "Green"), (5, cut), (7, "Green"), (7, cut), (5, "Gold")], c=.15, h=.14, z=-.56)
    b.belt("Gold", -.0, 7, .15, .0, .09)
    for _ in b.around(4): b.box("Body", "Gold", (0, .5, -.13), (.13, .1, .34)); b.box("Body", "Ivory", (0, .54, .0), (.17, .1, .17)); b.box("Body", "Gold", (0, .34, -.42), (.1, .1, .34), ("X", 40))
    b.ring("Body", "GoldDark", 5, .17, .12, z=.33)
    for k in b.around(8): b.box("Body", "Gold", (0, .36 if k % 2 == 0 else .38, .46 if k % 2 == 0 else .4), (.12, .1, .3 if k % 2 == 0 else .14)); k % 2 == 0 and b.box("Body", "Ivory", (0, .36, .64), (.1, .1, .1))
    b.box("Body", "GreenLight", (0, 0, .4), (.4, .4, .16)); b.tie("Gold", "Gold", .5); b.hook("Gold", -.56, "GoldDark", 2)

    # 8. A lantern of neon bars
    b = new("Afterglow", Navy="#26264E", NavyLight="#3D3D73", glowPink="#FF3FB0", glowOrange="#FF8A14")
    b.ball([(3, "Navy"), (5, "Navy")], z=-.62); b.ball([(5, "NavyLight"), (5, "Navy"), (3, "Navy")], z=.33); b.box("Body", "*Orange", (0, 0, 0), (.42, .42, .8))
    for _ in b.around(4): b.box("Body", "NavyLight", (.29, .29, -.02), (.1, .1, .74)); b.box("Body", "*Pink", (0, .35, -.02), (.09, .07, .74))
    for z in (-.18, .14): b.belt("Navy", z, 5, .165, -.045, .07)
    b.ring("Spin1", lambda i, j: "*Pink" if i * j >= 0 else "*Orange", 7, .21, .08, (("X", 14),)); b.tie("*Pink", "Steel", .72); b.hook("Steel", -.62, "*Orange", 2)

    # 9. A ball resting in a glowing moon, with stars going around
    b = new("Moonrise", Silver="#D3D3DC", White="#F6F4F2", Lilac="#7C82DC", LilacDark="#5F63BC", Sky="#8FE2FF", glowMoon="#62D3FF")
    b.ball([(3, "LilacDark"), (5, "Lilac"), (5, "Sky"), (5, "White"), (5, "White"), (3, "White")]); b.belt("Silver", -.13)
    b.plate("Body", ["..........", "M........M", "MM......MM", "MM......MM", "MMM....MMM", ".MMMMMMMM.", "..MMMMMM..", "...MMMM..."], dict(M="*Moon"), -.09, .09, .135, at=(0, 0, -.16), turn=turned(90, "Z"))
    for _ in b.around(3): b.put("Spin1", {(i, 0, k): "Silver" for i, k in ((0, 1), (1, 0), (1, 1), (1, 2), (2, 1))}, Vector((.085, .085, .085)), Matrix.Translation(Vector((-.13, .78, .2)))); 
    b.box("Body", "Lilac", (0, 0, .43), (.36, .36, .09)); b.tie("Silver", "Silver", .47); b.hook("Silver", -.7, "Lilac", 2)

    # 10. A deep-sea diving helmet with a propeller
    b = new("Pressure", Blue="#1746C8", Black="#2F3038", Grey="#9A9DA8", Yellow="#FFEB1F", YellowDark="#D9B814", glowDial="#FFE81A")
    b.ball([(5, "YellowDark"), (7, "Yellow"), (7, "Yellow"), (7, "Yellow"), (7, "Yellow"), (5, "Yellow"), (3, "YellowDark")], c=.15, h=.14); b.belt("Blue", -.36, 5, .15, .07, .16)
    for _ in b.around(4):
        b.box("Body", "Grey", (.52, 0, .06), (.14, .54, .36)); b.box("Body", "Grey", (.52, 0, .06), (.14, .36, .54)); b.box("Body", "Black", (.59, 0, .06), (.06, .36, .36)); b.box("Body", "*Dial", (.62, 0, .06), (.06, .22, .22)); b.box("Body", "Grey", (.36, .36, -.36), (.13, .13, .13))
    b.box("Body", "Blue", (0, 0, .52), (.4, .4, .1)); b.tie("Grey", "Black", .56); b.box("Body", "Black", (0, 0, -.55), (.24, .24, .16))
    for k in b.around(4): b.box("Spin1", "Blue" if k % 2 else "Grey", (0, .3, -.6), (.2, .4, .06), ("Y", 28))
    b.box("Spin1", "Black", (0, 0, -.62), (.2, .2, .14)); b.hook("Grey", -.68, "Grey", 2)

    # 11. A stone that has torn open around a glowing core
    b = new("Rift", Black="#2A2B36", BlackLight="#444658", Green="#1E8F6E", glowRift="#3DFFA2")
    b.ball([(3, "Black"), (5, "Black"), (7, lambda i, j: "BlackLight" if (i + 2 * j) % 3 == 0 else "Black")], c=.15, h=.15, z=-.62); b.ball([(7, lambda i, j: "BlackLight" if (2 * i + j) % 3 == 0 else "Black"), (5, "Black"), (3, "BlackLight")], c=.15, h=.15, z=.17)
    b.ball([(3, "*Rift")] * 2, c=.2, h=.17); 
    for k in b.around(4, 45): b.box("Body", "BlackLight" if k % 2 else "Black", (0, .4, .22 if k % 2 else -.22), (.16, .16, .22)); b.box("Body", "*Rift", (0, .52, .39 if k % 2 else -.39), (.07, .06, .3))
    for k in b.around(6): b.box("Spin1", "Black" if k % 2 else "Green", (0, .78, .1 if k % 2 else -.08), (.14, .14, .2 if k % 2 else .15), ("X", 35))
    for k in b.around(3, 30): b.box("Spin1", "*Rift", (0, .72, 0), (.09, .09, .09), ("X", 45))
    b.tie("*Rift", "Green", .62); b.hook("BlackLight", -.62, "*Rift", 2)

    # 12. A coal furnace inside a turning copper gear
    b = new("Foundry", Coal="#43444E", CoalLight="#666874", Copper="#D98650", CopperDark="#A85C30", Wine="#8E2A30", glowMolten="#FF8A0F")
    crack = lambda s: lambda i, j: "*Molten" if (i, j) in rim(7) and (i * 2 + j * 3 + s) % 4 == 0 else "Coal"      # only outside, or it leaves holes inside
    b.ball([(3, "CoalLight"), (5, "Coal"), (7, "Coal"), (7, "Coal"), (7, crack(2)), (5, "Coal"), (3, "CoalLight")], c=.15, h=.16)
    b.ring("Spin1", "Copper", 7, .21, .12)
    for _ in b.around(8): b.box("Spin1", "CopperDark", (0, .76, 0), (.2, .17, .16))
    for _ in b.around(3, 60): b.box("Body", "Wine", (0, .22, .66), (.15, .15, .24)); b.box("Body", "*Molten", (0, .22, .8), (.1, .1, .05))
    b.box("Body", "Copper", (0, 0, .57), (.54, .54, .1)); b.box("Body", "Coal", (0, 0, .65), (.18, .18, .14)); b.tie("Copper", "CoalLight", .7); b.box("Body", "Copper", (0, 0, -.57), (.4, .4, .08)); b.hook("Copper", -.6, "*Molten", 2)

    # 13. An exploding star
    b = new("Supernova", Red="#D42626", RedDark="#96161B", Gold="#FFC21F", GoldDark="#D9920F", glowCore="#FFB01F")
    b.ball([(3, "RedDark"), (5, "Red"), (7, "Red"), (7, "*Core"), (7, "Red"), (5, "Red"), (3, "RedDark")], c=.14, h=.14)
    for _ in b.around(4, 45): b.box("Body", "Gold", (0, .43, .4), (.17, .3, .17), ("X", 42)); b.box("Body", "*Core", (0, .57, .53), (.09, .16, .09), ("X", 42)); b.box("Body", "GoldDark", (0, .43, -.4), (.17, .26, .17), ("X", -42))
    for k in b.around(8):
        if k % 2: b.box("Spin1", "GoldDark", (0, .62, 0), (.17, .3, .11))
        else: b.box("Spin1", "Gold", (0, .66, 0), (.22, .38, .13)); b.box("Spin1", "Red", (0, .95, 0), (.13, .2, .1))
    b.box("Body", "Gold", (0, 0, .5), (.34, .34, .14)); b.tie("GoldDark", "Gold", .56); b.box("Body", "Gold", (0, 0, -.5), (.3, .3, .1)); b.hook("Gold", -.54, "Red", 2)

    # 14. A black hole with its glowing disk
    b = new("EventHorizon", Black="#231F30", BlackLight="#443C5C", Violet="#8A38E8", glowHorizon="#D64BFF", glowHot="#FFD9FF")
    b.ball([(3, "Black"), (5, "Black"), (7, "Black"), (7, "Black"), (7, "Black"), (5, "Black"), (3, "Black")], c=.14, h=.14); b.belt("*Hot", 0, 7, .14, .05, .06)
    b.ring("Spin1", lambda i, j: "*Horizon" if (i + 2 * j) % 5 else "Violet", 9, .185, .07, (("X", 16),)); b.ring("Spin2", lambda i, j: "Violet" if (i - j) % 3 else "*Horizon", 7, .2, .07, (("X", 66),))
    for k in b.around(3): b.box("Spin2", "BlackLight", (0, .98, .12 * (k - 1)), (.17, .17, .17), ("X", 40))
    for z, s in ((.52, 1), (-.52, -1)): b.box("Body", "Violet", (0, 0, z), (.36, .36, .1)); b.box("Body", "*Horizon", (0, 0, z + s * .07), (.26, .26, .06))
    for _ in b.around(4, 45): b.box("Body", "BlackLight", (0, .3, .52), (.1, .1, .34), ("X", 24))
    b.tie("Violet", "BlackLight", .62); b.hook("Violet", -.62, "BlackLight", 2)

    # 15. The first sunrise: wings, two halos and a crystal heart
    b = new("FirstLight", Ivory="#FFF3E2", IvoryDark="#E8D3B4", Gold="#F0B32E", Aqua="#6FEAF5", Rose="#FF9FE0", glowDawn="#FFF0B0", glowAqua="#74F0FF")
    b.ball([(3, "Gold"), (5, "Ivory"), (5, "IvoryDark")], c=.16, h=.14, z=-.6); b.ball([(5, "IvoryDark"), (5, "Ivory"), (3, "Gold")], c=.16, h=.14, z=.18)
    b.box("Body", "*Aqua", (0, 0, -.1), (.48, .48, .18)); b.box("Body", "*Dawn", (0, 0, .09), (.48, .48, .2))
    for _ in b.around(4, 45): b.box("Body", "Gold", (0, .4, 0), (.12, .1, .46)); b.box("Body", "Rose", (0, .45, 0), (.16, .07, .16))
    for s in (1, -1):      # feathers, longest on top
        for long, z, deg, color, end in ((.8, .4, 42, "Ivory", "Gold"), (.66, .24, 24, "IvoryDark", "Aqua"), (.5, .1, 6, "Ivory", "Rose")):
            a = math.radians(deg); at = lambda far: (s * (.3 + far * math.cos(a)), 0, z + far * math.sin(a)); b.box("Body", color, at(long / 2), (long, .13, .2), ("Y", -s * deg)); b.box("Body", end, at(long + .05), (.13, .15, .16), ("Y", -s * deg))
    b.ring("Spin1", lambda i, j: "*Dawn" if i * j == 0 else "Gold", 7, .22, .08, z=-.12); b.ring("Spin2", lambda i, j: "*Dawn" if i * j == 0 else "Gold", 5, .17, .08, z=.98)
    b.tie("Rose", "Gold", .6); b.hook("Gold", -.6, "Aqua", 2)
    return out
