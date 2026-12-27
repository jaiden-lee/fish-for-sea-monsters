"""The bobber of every rod, as stud blocks: coral on top, pearl below, a dark belt, a tip that glows and a steel hook.

make_rods.py runs this after stud_blocks.py. `bobber(name, out)` returns the model. With glow the tip is its own mesh, for Neon.
The middle of the ball is at 0, 0, 0, and the string is tied on at BOB_TOP above it.
"""
C, H = .165, .13              # width and height of one block. The ball is 5 blocks wide and 6 high
BOB_TOP = .84
COLORS = [("Lure", "#FF7466", True), ("LureLight", "#FF9A86", True), ("Pearl", "#FFF6E9", True), ("PearlDark", "#E3D5C4", True),
          ("Ink", "#14183A", False), ("Butter", "#FFD66B", False), ("Steel", "#A9B0C2", False), ("Glow", "#FF7466", False), ("Stem", "#FFF6E9", False)]


def bobber(name, out, glow=False):
    m = StudModel(name, COLORS, out); m.part(name, (0, 0, 0)); tip = name
    if glow: tip = name + "Glow"; m.part(tip, (0, 0, 0))
    at = lambda x, y, z: Matrix.Translation(Vector((x, y, z)))
    def box(color, size, mid, part=name): m.grid(part, {(0, 0, 0): color}, size, at(*(b - a / 2 for a, b in zip(size, mid))))
    wide = lambda color, k: {(i, j, k): color for i in range(-2, 3) for j in range(-2, 3) if abs(i) + abs(j) < 4}      # 5 x 5 without its corners
    small = lambda color, k: {(i, j, k): color for i in range(-1, 2) for j in range(-1, 2)}
    m.grid(name, {**small("PearlDark", -3), **wide("Pearl", -2), **wide("Pearl", -1), **wide("Lure", 0), **wide("Lure", 1), **small("LureLight", 2)}, (C, C, H), at(-C / 2, -C / 2, 0))
    b = .035                                                                      # the belt sticks out this much
    box("Ink", (5 * C + 2 * b, 3 * C + 2 * b, .1), (0, 0, 0)); box("Ink", (3 * C + 2 * b, 5 * C + 2 * b, .1), (0, 0, 0))
    box("Butter", (.27, .27, .08), (0, 0, .42)); box("Stem", (.12, .12, .2), (0, 0, .55)); box("Glow", (.19, .19, .19), (0, 0, .735), tip)
    box("Butter", (.2, .2, .07), (0, 0, -.415))
    w = .075                                                                      # the hook is a J of square bars with a barb
    for size, mid in (((w, w, .3), (0, 0, -.58)), ((w, .33, w), (0, .1275, -.76)), ((w, w, .17), (0, .255, -.64)), ((w, .1, w), (0, .215, -.59))): box("Steel", size, mid)
    return m
