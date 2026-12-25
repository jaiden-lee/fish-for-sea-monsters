"""Peach Snap, a pink and peach scallop holding a pearl. Sheet 01-Coral-Reef-0m/01-03.png, row 3."""
KIND = "Clam"
m = StudModel("PeachSnap", [("Pink", "FF5C9C", True), ("PinkDeep", "E8407F", True), ("PinkLight", "FF7DB2", True), ("Peach", "FFB892", True), ("Lip", "FFD9B0", True),
    ("Rose", "D9696B", True), ("RoseDeep", "C4545F", True), ("Flesh", "FFE9C6", True), ("Pearl", "DFD2F6", True), ("PearlBlue", "DAE4FF", True), ("White", "FFFFFF", False)], OUT)
c, d, h = .86, 1.0, .62; FRONT = 3.0; HINGE = -3.0      # blocks are a bit flatter than wide. The rim of the bottom shell is at z = 0
m.part("Torso", (0, 0, 0)); m.part("TopShell", (0, HINGE, 0)); m.part("Pearl", (0, .5, -.4))

def plate(rows, k, color):
    """One layer of a shell, front row first. color: (column from the middle, is it on the rim) -> name."""
    on = {(i - 3, -1 - j) for j, row in enumerate(rows) for i, ch in enumerate(row) if ch == "x"}
    return {(i, j, k): color(abs(i), any((i + a, j + b) not in on for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))) for i, j in on}
FAN = [".x.x.x.", ".xxxxx.", "xxxxxxx", "xxxxxxx", ".xxxxx.", "..xxx.."]      # scallops in front, narrow at the hinge
SMALL = [".......", ".xxxxx.", ".xxxxx.", ".xxxxx.", "..xxx..", "..xxx.."]
TIP = [".......", ".......", "..xxx..", "..xxx..", ".......", "......."]
RIBS = ["PinkLight", "Peach", "Pink", "PinkDeep"]
low = {**plate(FAN, -1, lambda i, rim: "Lip" if rim else "Flesh"), **plate(FAN, -2, lambda i, rim: "PinkDeep" if i % 2 else "Pink"), **plate(SMALL, -3, lambda i, rim: "PinkDeep" if i % 2 else "Pink")}
low.update({(i, j, 0): "Flesh" for i in (-2, 2) for j in (-3,)})
low.update({(i, -7, k): "PinkDeep" for i in (-1, 0, 1) for k in (-1, 0)})
m.grid("Torso", low, (c, d, h), at_middle(c, FRONT))
top = {**plate(FAN, 0, lambda i, rim: "Peach" if rim else "RoseDeep" if i % 2 else "Rose"), **plate(FAN, 1, lambda i, rim: RIBS[i]), **plate(SMALL, 2, lambda i, rim: RIBS[i]), **plate(TIP, 3, lambda i, rim: RIBS[i])}
for i, j, k in [b for b in top if b[2] == 0 and top[b] != "Peach" and (b[0], b[1], 2) in top]:      # a hollow with a rose ceiling, so the lid closes over the pearl
    top[i, j, 1] = top.pop((i, j, k))
m.grid("TopShell", top, (c, d, h), Matrix.Translation((0, HINGE, .1)) @ Matrix.Rotation(math.radians(32), 4, "X") @ Matrix.Translation((0, -HINGE, 0)) @ at_middle(c, FRONT))

p = .56; ball_ = {(i, j, k): ("Pearl", "PearlBlue")[k] for i in range(-2, 2) for j in range(-2, 2) for k in range(2) if k < 1 or i in (-1, 0) or j in (-1, 0)}
ball_[-2, 1, 0] = ball_[-1, 1, 1] = "White"
m.grid("Pearl", ball_, (p, p, .74), Matrix.Translation((0, .5, -.03)))
