"""Draws the shared UI pictures: the stud tile, the shine, the sun rays and the icon sheet.

    python .claude/skills/roblox-ui/scripts/make_ui_art.py

Needs Pillow, and Chrome or Edge. Pictures go to docs/concept_art/ui/. After changing one, upload it again
as an Image and put the new ID in src/Client/UiStyle.luau.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from math import cos, pi, sin
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "docs" / "concept_art" / "ui"
BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]
# The menu colors: Palette.Ui in src/Shared/Palette.luau.
INK = "#1F0E06"
WHITE = "#FFFFFF"
GOLD = "#FFC928"
ORANGE = "#F28A1E"
RED = "#D93A34"
BLUE = "#2F63AB"
BLUE_LIGHT = "#4C8FE0"
LEATHER = "#B5713F"
LEATHER_DARK = "#7C4726"
GREEN = "#4DB35A"
LEAF = "#23703A"
SHADE = "#C3CED4"


def render(name, svg, width, height):
    browser = next((b for b in BROWSERS if os.path.exists(b)), None) or shutil.which("chromium")
    if not browser:
        sys.exit("Chrome or Edge not found")
    with tempfile.TemporaryDirectory() as folder:
        page = Path(folder) / "page.html"
        page.write_text(
            "<style>html,body{margin:0;background:transparent}svg{display:block}</style>"
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">{svg}</svg>',
            encoding="utf-8",
        )
        subprocess.run(
            [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={folder}/profile",
             "--default-background-color=00000000", f"--window-size={width},{height}",
             f"--screenshot={OUT / (name + '.png')}", page.as_uri()],
            check=True, capture_output=True,
        )
    print(OUT / (name + ".png"))


def whiten(name, boxes=None):
    """Makes the see-through pixels of white pictures white too, or they get dark edges in the game."""
    picture = Image.open(OUT / (name + ".png")).convert("RGBA")
    for box in boxes or [(0, 0, *picture.size)]:
        part = picture.crop(box)
        white = Image.new("RGBA", part.size, (255, 255, 255, 0))
        white.putalpha(part.getchannel("A"))
        picture.paste(white, box)
    picture.save(OUT / (name + ".png"))


# One square stud per tile: a light top-left edge and a dark bottom-right edge, like the models.
STUD = """
<rect x="34" y="34" width="60" height="60" fill="#000" fill-opacity=".10"/>
<path d="M34 94V34H94L84 44H44V84Z" fill="#fff" fill-opacity=".85"/>
<path d="M94 34V94H34L44 84H84V44Z" fill="#000" fill-opacity=".75"/>
"""

# Slanted light bands. White, so the ImageLabel's transparency decides how strong they are.
SHINE = "".join(
    f'<path d="M{x} 256L{x + 150} 0H{x + 150 + w}L{x + w} 256Z" fill="#fff"/>'
    for x, w in [(60, 90), (185, 34), (520, 60), (610, 110), (850, 40)]
)


def rays():
    count = 14
    parts = []
    for i in range(count):
        a, b = 2 * pi * i / count, 2 * pi * (i + 0.5) / count
        parts.append(f"M256 256L{256 + 400 * cos(a):.1f} {256 + 400 * sin(a):.1f}L{256 + 400 * cos(b):.1f} {256 + 400 * sin(b):.1f}Z")
    return f"""<defs><radialGradient id="f"><stop offset="0" stop-color="#fff"/><stop offset=".45" stop-color="#fff" stop-opacity=".7"/>
<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient><mask id="m"><rect width="512" height="512" fill="url(#f)"/></mask></defs>
<path mask="url(#m)" d="{''.join(parts)}" fill="#fff"/>"""


def shaded(name, color, shade, step=0.62):
    """Two flat colors with a hard edge between them. No soft fades."""
    return (f'<linearGradient id="{name}" x1="0" y1="0" x2="0" y2="1"><stop offset="{step}" stop-color="{color}"/>'
            f'<stop offset="{step}" stop-color="{shade}"/></linearGradient>')


SHADES = "".join([
    shaded("gold", GOLD, "#FFB414"),
    shaded("dieGold", GOLD, "#FFB414", 0.8),
    shaded("leather", LEATHER, "#9C5E31"),
    shaded("green", GREEN, "#379447"),
    shaded("skin", WHITE, "#D5DEE3"),
    shaded("red", RED, RED),
    shaded("silver", WHITE, "#D5DEE3"),
    shaded("orange", ORANGE, "#FF8412"),
    shaded("blue", BLUE_LIGHT, "#3A78C8"),
])


def outlined(shape, width=16):
    """The same shapes twice: once as a thick dark outline, then filled on top."""
    return (f'<g fill="{INK}" stroke="{INK}" stroke-width="{width * 2}" stroke-linejoin="round" stroke-linecap="round">{shape}</g>', shape)


def coin(x, y, r):
    return f"""<circle cx="{x}" cy="{y}" r="{r}" fill="{INK}"/><circle cx="{x}" cy="{y}" r="{r - 13}" fill="{ORANGE}"/>
<circle cx="{x}" cy="{y - 4}" r="{r - 15}" fill="url(#gold)"/>
<circle cx="{x}" cy="{y - 2}" r="{r * .58}" fill="{ORANGE}"/><circle cx="{x}" cy="{y + 3}" r="{r * .53}" fill="{GOLD}"/>
<path d="M{x - r * .26} {y + 3}l{r * .26} {-r * .3}l{r * .26} {r * .3}l{-r * .26} {r * .3}Z" fill="{ORANGE}"/>
<path d="M{x - r * .68} {y - r * .12}A{r * .7} {r * .7} 0 0 1 {x - r * .1} {y - r * .7}" fill="none" stroke="{WHITE}" stroke-width="{r * .11}" stroke-linecap="round"/>"""


def die(name, edge, light):
    # Stepped corners, like the square blocks of the models.
    def block(i, fill):
        a, b = i, 256 - i
        return f'<path d="M{a + 32} {a}H{b - 32}V{a + 16}H{b - 16}V{a + 32}H{b}V{b - 32}H{b - 16}V{b - 16}H{b - 32}V{b}H{a + 32}V{b - 16}H{a + 16}V{b - 32}H{a}V{a + 32}H{a + 16}V{a + 16}H{a + 32}Z" fill="{fill}"/>'
    return (block(8, INK) + block(24, edge)
            + f'<path d="M56 24H200V40H216V56H232V184H216V200H200V208H56V200H40V184H24V56H40V40H56Z" fill="url(#{name})"/>'
            + f'<path d="M56 24H200V40H56ZM24 56H40V184H24ZM40 40H56V56H40Z" fill="{light}"/>')


def clover():
    leaf = "M0 0C-52 -18 -62 -78 -28 -88C-10 -92 0 -78 0 -68C0 -78 10 -92 28 -88C62 -78 52 -18 0 0Z"
    leaves = "".join(f'<path transform="translate(128 118) rotate({45 + 90 * i}) scale(1.02)" d="{leaf}" {{}}/>' for i in range(4))
    stem = '<path d="M128 118C136 160 150 190 176 214" fill="none" stroke="{}" stroke-width="{}" stroke-linecap="round"/>'
    veins = "".join(f'<path transform="translate(128 118) rotate({45 + 90 * i})" d="M0 -14V-56" stroke="{LEAF}" stroke-width="7" stroke-linecap="round"/>' for i in range(4))
    return (stem.format(INK, 50) + leaves.replace("{}", f'fill="{INK}" stroke="{INK}" stroke-width="32" stroke-linejoin="round"')
            + stem.format(LEAF, 20) + leaves.replace("{}", 'fill="url(#green)"') + veins
            + '<path d="M62 74Q66 58 82 56M174 56Q186 58 190 70" fill="none" stroke="#D8F5C8" stroke-width="10" stroke-linecap="round"/>')


def anchor():
    line = """<g fill="none" stroke="{0}" stroke-width="{1}" stroke-linecap="round" stroke-linejoin="round">
<circle cx="128" cy="54" r="22"/><path d="M128 78V212M84 104H172M42 150C46 192 84 214 128 214S210 192 214 150"/>
<path d="M26 168L42 144L64 164M230 168L214 144L192 164"/></g>"""
    return line.format(INK, 56) + line.format("url(#steelLine)", 26) + \
        '<path d="M121 92V196M90 99H112M112 46Q116 38 124 36" fill="none" stroke="#EEF3F5" stroke-width="8" stroke-linecap="round"/>'


def book():
    a, b = outlined('<path d="M52 44Q52 28 68 28H190Q206 28 206 44V196Q206 212 190 212H76Q52 212 52 190Z"/>')
    return a + f"""<path d="M52 44Q52 28 68 28H190Q206 28 206 44V212H76Q52 212 52 190Z" fill="{LEATHER_DARK}"/>
<path d="M66 186Q66 176 78 176H206V204H78Q66 204 66 194Z" fill="{WHITE}"/><path d="M74 190H206" stroke="{SHADE}" stroke-width="5"/>
<path d="M52 44Q52 28 68 28H190Q206 28 206 44V172H76Q60 172 52 184Z" fill="url(#leather)"/>
<path d="M76 28V172" stroke="{LEATHER_DARK}" stroke-width="8"/>
<path d="M94 102C108 74 150 70 166 96L188 80V126L166 110C150 134 108 130 94 102Z" fill="{WHITE}"/><rect x="112" y="90" width="12" height="12" fill="{INK}"/>
<path d="M92 44H176" stroke="{WHITE}" stroke-width="9" stroke-linecap="round"/>
<path d="M150 172H178V236L164 222L150 236Z" fill="{RED}" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>"""


def fish(body="url(#orange)", fin="#F2661B"):
    a, b = outlined('<path d="M24 128C44 68 128 54 176 104L232 66V190L176 152C128 202 44 188 24 128Z"/><path d="M92 74L128 36L152 82Z"/>')
    return a + f"""<path d="M92 80L128 36L154 88Z" fill="{fin}"/><path d="M24 128C44 68 128 54 176 104L232 66V190L176 152C128 202 44 188 24 128Z" fill="{body}"/>
<path d="M30 138C56 156 112 164 160 160C116 196 48 180 30 138Z" fill="#FFFFFF"/><path d="M120 82Q138 128 120 172M190 104L216 90M190 150L216 166" stroke="{fin}" stroke-width="10" fill="none" stroke-linecap="round"/>
<rect x="54" y="98" width="36" height="36" fill="#fff"/><rect x="56" y="106" width="20" height="24" fill="{INK}"/><rect x="62" y="108" width="8" height="8" fill="#fff"/>
<path d="M66 82Q88 68 108 70" stroke="{WHITE}" stroke-width="9" fill="none" stroke-linecap="round"/>"""


def cross():
    line = '<path d="M72 72L184 184M184 72L72 184" fill="none" stroke="{}" stroke-width="{}" stroke-linecap="round"/>'
    return line.format(INK, 88) + line.format("#C3CED4", 54) + '<g transform="translate(0 -5)">' + line.format(WHITE, 48) + "</g>"


def hand():
    shape = "M96 26Q116 26 116 48V108Q116 98 132 98Q148 98 150 112Q152 104 166 104Q182 104 184 120Q188 114 198 116Q214 118 214 138V166Q214 226 150 228H134Q104 228 88 204L46 150Q36 134 50 124Q62 118 76 132V48Q76 26 96 26Z"
    a, _ = outlined(f'<path d="{shape}"/>', 14)
    return a + f'<path d="{shape}" fill="url(#skin)"/><path d="M116 108V142M150 114V144M184 122V146" stroke="{ORANGE}" stroke-width="8" stroke-linecap="round"/>'


def sparkle():
    shape = "M128 14Q138 118 242 128Q138 138 128 242Q118 138 14 128Q118 118 128 14Z"
    return f'<path d="{shape}" fill="#fff"/>'


def bubble():
    return """<rect x="30" y="30" width="196" height="196" rx="34" fill="#fff" fill-opacity=".28" stroke="#fff" stroke-width="18"/>
<path d="M64 108V64H108" fill="none" stroke="#fff" stroke-width="22"/>"""


def glow():
    return '<defs><radialGradient id="g"><stop offset="0" stop-color="#fff"/><stop offset=".4" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs><rect width="256" height="256" fill="url(#g)"/>'


def pond():
    """A pen from above: a wooden ring with posts, and a fish in the water."""
    ring = "M82 40H174L236 96V160L174 216H82L20 160V96Z"
    a, _ = outlined(f'<path d="{ring}"/>', 12)
    posts = "".join(f'<rect x="{x - 19}" y="{y - 21}" width="38" height="42" rx="5" fill="{ORANGE}" stroke="{INK}" stroke-width="9"/>'
                    for x, y in ((82, 42), (174, 42), (234, 98), (234, 162), (22, 98), (22, 162), (82, 214), (174, 214)) if 20 < x < 236)
    small = f'<g transform="translate(62 62) scale(.52)">{fish()}</g>'
    return a + (f'<path d="{ring}" fill="{LEATHER}"/><path d="M92 64H164L212 106V152L164 192H92L44 152V106Z" fill="#2BB9E8" stroke="{INK}" stroke-width="9" stroke-linejoin="round"/>'
                f'<path d="M66 116H88M156 172H184M150 84H172" stroke="{WHITE}" stroke-width="8" stroke-linecap="round"/>') + small + posts


def shop():
    """A market stall with a striped roof."""
    a, _ = outlined('<path d="M40 40H216L240 112H16Z"/><rect x="34" y="100" width="188" height="122" rx="6"/>', 13)
    roof = "".join(f'<path d="M{40 + 35.2 * i:.1f} 40H{40 + 35.2 * (i + 1):.1f}L{16 + 44.8 * (i + 1):.1f} 112H{16 + 44.8 * i:.1f}Z" fill="{RED if i % 2 == 0 else WHITE}"/>'
                   f'<path d="M{16 + 44.8 * i:.1f} 110H{16 + 44.8 * (i + 1):.1f}V124Q{16 + 44.8 * (i + .5):.1f} 146 {16 + 44.8 * i:.1f} 124Z" fill="{RED if i % 2 == 0 else WHITE}" stroke="{INK}" stroke-width="7"/>' for i in range(5))
    return a + (f'<rect x="34" y="100" width="188" height="122" rx="6" fill="{LEATHER_DARK}"/><rect x="58" y="120" width="140" height="50" fill="{INK}"/>'
                f'<rect x="24" y="164" width="208" height="58" rx="6" fill="{LEATHER}" stroke="{INK}" stroke-width="10"/><path d="M36 178H220" stroke="{WHITE}" stroke-opacity=".5" stroke-width="7"/>') + roof + coin(128, 196, 34)


def cart():
    """A white shopping cart with a gold handle and wheels. It sits on a red button, so it has no red."""
    body = "M54 70H240L216 160H76Z"
    frame = '<path d="M22 38H46L84 192H208" fill="none" stroke="{}" stroke-width="{}" stroke-linecap="round" stroke-linejoin="round"/>'
    a, _ = outlined(f'<path d="{body}"/>', 13)
    wires = "".join(f'<path d="M{x} 92L{146 + (x - 146) * .84:.0f} 142" stroke="{INK}" stroke-opacity=".7" stroke-width="13" stroke-linecap="round"/>' for x in (92, 128, 164, 200))
    wheels = "".join(f'<circle cx="{x}" cy="218" r="27" fill="{INK}"/><circle cx="{x}" cy="218" r="15" fill="{GOLD}"/>' for x in (102, 194))
    return (frame.format(INK, 44) + a + wheels + frame.format(SHADE, 18)
            + f'<path d="M22 38H44" stroke="{GOLD}" stroke-width="20" stroke-linecap="round"/>'
            + f'<path d="{body}" fill="url(#silver)" stroke="{WHITE}" stroke-width="6" stroke-linejoin="round"/>' + wires)


def puffy(y=0, color="url(#silver)"):
    shape = f"M66 {168 + y}Q22 {168 + y} 24 {130 + y}Q28 {98 + y} 62 {98 + y}Q70 {50 + y} 116 {46 + y}Q160 {42 + y} 176 {82 + y}Q232 {80 + y} 234 {126 + y}Q234 {168 + y} 190 {168 + y}Z"
    a, _ = outlined(f'<path d="{shape}"/>', 13)
    return a + f'<path d="{shape}" fill="{color}"/><path d="M84 {104 + y}Q90 {76 + y} 118 {72 + y}" fill="none" stroke="{WHITE}" stroke-width="13" stroke-linecap="round"/>'


def lines(paths, color, width):
    return "".join(f'<path d="{p}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>' for c, w in ((INK, width + 26), (color, width)) for p in paths)


def rain():
    return lines(["M78 178L62 220", "M132 178L116 226", "M186 178L170 220"], "#5CB8FF", 18) + puffy(-20)


def wind():
    return lines(["M22 104H150Q196 104 196 68Q196 38 166 38Q142 38 140 60", "M22 150H204Q238 150 236 184Q232 212 204 208Q186 204 188 186", "M40 194H128Q154 194 152 216"], "#A8F0D0", 22)


def snow():
    arms = [f"M128 128L{128 + 98 * sin(k * pi / 3):.0f} {128 - 98 * cos(k * pi / 3):.0f}" for k in range(6)]
    twigs = [f"M{128 + 62 * sin(k * pi / 3):.0f} {128 - 62 * cos(k * pi / 3):.0f}L{128 + 92 * sin(k * pi / 3 + s):.0f} {128 - 92 * cos(k * pi / 3 + s):.0f}" for k in range(6) for s in (-.38, .38)]
    return lines(arms + twigs, "#E8F6FF", 15)


def thunder():
    shape = "M142 118L84 186H122L104 244L176 168H136L164 118Z"
    a, _ = outlined(f'<path d="{shape}"/>', 12)
    return puffy(-26, "#8E9CC8") + a + f'<path d="{shape}" fill="{GOLD}"/>'


def stars():
    shape = "M160 26L180 74L232 78L192 112L204 162L160 134L116 162L128 112L88 78L140 74Z"
    a, _ = outlined(f'<path d="{shape}"/>', 13)
    return lines(["M92 142L34 200", "M118 176L74 222", "M70 112L30 148"], "#C9A2FF", 17) + a + f'<path d="{shape}" fill="{GOLD}"/><path d="M160 60L148 90" stroke="{WHITE}" stroke-width="12" stroke-linecap="round"/>'


def bobber():
    return f"""<circle cx="128" cy="140" r="92" fill="{INK}"/><rect x="104" y="14" width="48" height="60" rx="14" fill="{INK}"/>
<rect x="118" y="28" width="20" height="50" fill="{WHITE}"/><path d="M52 140A76 76 0 0 1 204 140Z" fill="url(#red)"/><path d="M52 140A76 76 0 0 0 204 140Z" fill="url(#silver)"/>
<path d="M50 140H206" stroke="{INK}" stroke-width="14"/><path d="M76 118Q84 88 112 80" stroke="{WHITE}" stroke-width="12" fill="none" stroke-linecap="round"/>"""


# In sheet order: left to right, top to bottom, 256 pixels each. UiStyle.luau uses the same order.
ICONS = [
    ("Coin", coin(128, 128, 114)), ("Coins", coin(80, 92, 72) + coin(176, 92, 72) + coin(128, 170, 78)),
    ("Anchor", anchor()), ("Book", book()),
    ("Fish", fish()), ("Clover", clover()), ("Close", cross()), ("Hand", hand()),
    ("DieGold", die("dieGold", ORANGE, WHITE)), ("DieSilver", die("silver", "#9BABB5", "#FFFFFF")),
    ("Sparkle", sparkle()), ("Bubble", bubble()),
    ("Glow", glow()), ("Pond", pond()), ("Bobber", bobber()), ("Shop", shop()),
]


# The second sheet, because the first is full. MORE_ICONS in UiStyle.luau. It has room for two more.
MORE_ICONS = [("Cart", cart()), ("BlueFish", fish("url(#blue)", BLUE))]


# The third one, the weather. WEATHER_ICONS in UiStyle.luau. It has room for three more.
WEATHER_ICONS = [("Rain", rain()), ("Wind", wind()), ("Snow", snow()), ("Thunder", thunder()), ("Stars", stars())]


def sheet(icons):
    steel = '<linearGradient id="steelLine" gradientUnits="userSpaceOnUse" x1="0" y1="20" x2="0" y2="230"><stop offset=".6" stop-color="#BCC8CF"/><stop offset=".6" stop-color="#8697A1"/></linearGradient>'
    cells = "".join(
        # A little smaller than the cell, so neighbors never bleed in.
        f'<g transform="translate({i % 4 * 256 + 8} {i // 4 * 256 + 8}) scale(.9375)">{svg}</g>'
        for i, (_, svg) in enumerate(icons)
    )
    return f"<defs>{SHADES}{steel}</defs>{cells}"


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    render("stud", STUD, 128, 128)
    render("shine", SHINE, 1024, 256)
    render("rays", rays(), 512, 512)
    render("icons", sheet(ICONS), 1024, 1024)
    render("icons-2", sheet(MORE_ICONS), 1024, 256)
    render("icons-3", sheet(WEATHER_ICONS), 1024, 512)
    whiten("shine")
    whiten("rays")
    names = [name for name, _ in ICONS]
    cells = [names.index(name) for name in ("Sparkle", "Bubble", "Glow")]
    whiten("icons", [(i % 4 * 256, i // 4 * 256, i % 4 * 256 + 256, i // 4 * 256 + 256) for i in cells])
