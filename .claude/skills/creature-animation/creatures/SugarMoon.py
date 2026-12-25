"""Sugar Moon, a moon jelly with a glowing four-petal flower on its bell. Sheet 04-Midnight-Zone-400m/28-30.png, row 2."""
KIND = "Jellyfish"
m = StudModel("SugarMoon", [("Pink", "FE62BB", True), ("Glow", "FFF3B4", True), ("Orchid", "D66CEB", True), ("Lilac", "F0A2F6", True), ("Cream", "FDE3A4", True), ("Purple", "B364F7", True), ("Sky", "7F9FFB", True), ("Cyan", "7CF0FA", True)], OUT)
c = .93

# the bell: four round layers, each smaller than the one below
bell = {}
for k, reach in enumerate((20, 17, 13, 5)):
    for i in range(-4, 5):
        for j in range(-4, 5):
            if i * i + j * j > reach: continue
            a, b = max(abs(i), abs(j)), min(abs(i), abs(j)); rim = math.cos(8 * math.atan2(i, j)) > 0
            bell[i, j, k] = ("Cream" if i * i + j * j < 13 or rim else "Lilac") if k == 0 else "Glow" if k > 1 and (a, b) in ((1, 0), (2, 0), (3, 0), (3, 1)) else "Orchid" if k == 1 else "Pink"
m.part("Bell", (0, 0, 2.4)); m.grid("Bell", bell, (c, c, c), Matrix.Translation((-c / 2, -c / 2, 0)))
t = 1.35; m.part("Torso", (0, 0, .6)); m.grid("Torso", {(i, j, 0): "Glow" for i in range(3) for j in range(3)}, (t, t, .8), Matrix.Translation((-1.5 * t, -1.5 * t, -.7)))

# ribbons: steps from the top, "d" is down and "b" is back. Left and right differ, as in the art
w, long = .68, .95; TINT = ["Pink", "Orchid", "Purple", "Sky", "Cyan"]
for n, (x, y, steps) in enumerate([(2.1, 1.5, "dddbdd"), (1.5, -.7, "ddbddbb"), (.6, -1.3, "dbbdbbb"), (-.6, -.1, "dddbdbb"), (-1.5, -1.3, "dbbbdbb"), (-2.1, .5, "ddbdbdb")]):
    j = k = 0; cells = {(0, 0, 0): "Pink"}
    for q, step in enumerate(steps, 1): j -= step == "b"; k -= step == "d"; cells[0, j, k] = TINT[round(q / len(steps) * 4)]
    m.part(f"Ribbon{n + 1}", (x, y, -.2)); m.grid(f"Ribbon{n + 1}", cells, (w, long, w), Matrix.Translation((x, y, -.1)) @ Matrix.Rotation(math.radians(-8 * x), 4, "Y") @ Matrix.Translation((-w / 2, -long / 2, -w)))
