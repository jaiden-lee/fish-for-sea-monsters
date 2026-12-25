"""Flicker, a peacock mantis shrimp with club fists and eyes on stalks. Sheet 02-Kelp-Forest-50m/13-15.png, row 1."""
KIND = "Lobster"       # the clubs are the Pincer parts, so they punch from the wrist
m = StudModel("Flicker", [("Teal", "12C795", True), ("TealDark", "008C78", True), ("Lime", "8FDC6E", True), ("Cream", "FDEAC2", True), ("Yellow", "FFDA04", True), ("Blue", "014EBB", True), ("Red", "F13D34", True),
    ("Belly", "C93A40", True), ("Stripe", "FFA283", True), ("Pink", "FBA9A4", True), ("White", "FFFFFF", False), ("Ink", "14183A", False), ("Mouth", "4A1218", False), ("Tongue", "FF6F8E", False)], OUT)
c = .6; s = (c, c, c); NOSE, LOW = 2.9, .6; NAMES = {"t": "Teal", "d": "TealDark", "l": "Lime", "c": "Cream", "y": "Yellow", "b": "Blue", "r": "Belly"}
m.part("Head", (0, 2.2, 1.7)); m.part("Torso", (0, 0, 1.6)); m.part("Tail", (0, NOSE - 8 * c, 1.6))

# face, collar and shell: dark plates with yellow bands between them, each with a big blue spot on top
dark, band = ("3553", "ddlr"), ("3553", "yylr")
body = slices([("0333", "ttcc"), ("3553", "ttcr"), ("3553", "ttcr"), dark, band, dark, band, ("3333", "ddlr")], NAMES)
for j in (-5, -7):
    body[0, j, 3] = "Blue"
    for i in (-2, 2): body[i, j, 2] = "Blue"
m.grid("Torso", body, s, at_middle(c, NOSE, LOW))
a = .3; m.grid("Head", {(-1, 0, 0): "Mouth", (0, 0, 0): "Mouth", (1, 0, 0): "Mouth", (0, 0, -1): "Tongue"}, (a, .1, a), Matrix.Translation((-a / 2, NOSE - .02, LOW + 1.5 * c)))
m.grid("Tail", {(i, -j, 0): ch for j, row in enumerate([("TealDark",) * 3, ("Teal", "TealDark") * 2 + ("Teal",), ("Yellow", None) * 2 + ("Yellow",)]) for i, ch in enumerate(row, -(len(row) // 2)) if ch}, s, Matrix.Translation((-c / 2, NOSE - 9 * c, 1.3)))

for q, x in (("Right", 1), ("Left", -1)):
    g = Matrix.Identity(4) if x > 0 else MIRROR
    # eyes on stalks. The pupil is one block that wraps the front corner
    m.part(q + "Eye", (.5 * x, 2.1, 2.9)); w = .42; e = .55
    m.grid(q + "Eye", {(0, 0, k): "TealDark" for k in range(2)}, (w, w, w), g @ frame((.45, 1.9, 2.9), (1, 0, -.35), (0, 1, 0)))
    m.grid(q + "Eye", {(i, j, k): "Pink" for i in range(2) for j in range(2) for k in range(2)}, (e, e, e), g @ Matrix.Translation((.38, 1.75, 3.55)))
    m.grid(q + "Eye", {(0, 0, 0): "Ink"}, (.62, .62, .72), g @ Matrix.Translation((.38 + 1.1 + .05 - .62, 1.75 + 1.1 + .05 - .62, 3.74)))
    m.grid(q + "Eye", {(0, 0, 0): "White"}, (.26, .26, .26), g @ Matrix.Translation((.38 + 1.1 + .09 - .26, 1.75 + 1.1 + .09 - .26, 4.12)))
    # arms and club fists with a pale stripe
    m.part(q + "Claw", (.85 * x, 2.2, 1.35)); m.grid(q + "Claw", {(i, 0, 0): "Yellow" for i in range(3)}, (.44, .44, .44), g @ frame((.85, 2.1, 1.3), (.62, 1, .15), (-1, .62, 0)) @ Matrix.Translation((0, -.22, -.22)))
    f = .62; m.part(q + "Pincer", (1.45 * x, 3.1, 1.5)); m.grid(q + "Pincer", {(i, j, k): "Red" for i in range(2) for j in range(2) for k in range(3)}, (f, f, f), g @ Matrix.Translation((.95, 3.0, 0)))
    m.grid(q + "Pincer", {(0, 0, 0): "Stripe"}, (f * 2 + .1, f * 2 + .1, .34), g @ Matrix.Translation((.95 + f, 3 + f, .95)) @ Matrix.Rotation(math.radians(-14), 4, "X") @ Matrix.Translation((-f - .05, -f - .05, -.17)))
    # walking legs
    for i, (y, back) in enumerate(((1.45, .3), (.7, .1), (-.05, -.1), (-.8, -.3))):
        m.part(f"{q}Leg{i + 1}", (.8 * x, y, 1.05)); m.grid(f"{q}Leg{i + 1}", {(j, 0, 0): "TealDark" if j else "Yellow" for j in range(2)}, (.66, .36, .36), g @ frame((1.0, y, 1.2), (.55, back, -1), (0, 1, 0)) @ Matrix.Translation((0, -.18, -.18)))
