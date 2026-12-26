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
# The colors in src/Shared/Palette.luau.
INK = "#14183A"
PEARL = "#FFF6E9"
BUTTER = "#FFD66B"
LURE = "#FF7466"
ORANGE = "#F59A55"
RED = "#E85D5D"
BLUE = "#5B9BE8"
DEEP_BLUE = "#2A4B94"  # WreckBottom
GREEN = "#62C07A"
LEAF = "#1F837F"
SAND = "#FFE3B0"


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


def gradient(name, *colors):
    stops = "".join(f'<stop offset="{i / (len(colors) - 1)}" stop-color="{c}"/>' for i, c in enumerate(colors))
    return f'<linearGradient id="{name}" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient>'


GRADIENTS = "".join([
    gradient("gold", "#FFE7A8", BUTTER, "#FFC93C"),
    gradient("dieGold", BUTTER, "#FFC93C", "#F4B23F"),
    gradient("blue", "#8AB9F0", BLUE, "#4A83CC"),
    gradient("green", "#8FE3C0", GREEN, "#4DA568"),
    gradient("skin", "#FFFFFF", PEARL, SAND),
    gradient("red", "#FF9C91", LURE, RED),
    gradient("silver", "#FFFFFF", "#E4E7F2", "#BFC5DC"),
    gradient("orange", "#FFB47F", "#FF9A55", "#F0703F"),
])


def outlined(shape, width=16):
    """The same shapes twice: once as a thick dark outline, then filled on top."""
    return (f'<g fill="{INK}" stroke="{INK}" stroke-width="{width * 2}" stroke-linejoin="round" stroke-linecap="round">{shape}</g>', shape)


def coin(x, y, r):
    return f"""<circle cx="{x}" cy="{y}" r="{r}" fill="{INK}"/><circle cx="{x}" cy="{y}" r="{r - 13}" fill="{ORANGE}"/>
<circle cx="{x}" cy="{y - 4}" r="{r - 15}" fill="url(#gold)"/>
<circle cx="{x}" cy="{y - 2}" r="{r * .58}" fill="{ORANGE}"/><circle cx="{x}" cy="{y + 3}" r="{r * .53}" fill="{BUTTER}"/>
<path d="M{x - r * .26} {y + 3}l{r * .26} {-r * .3}l{r * .26} {r * .3}l{-r * .26} {r * .3}Z" fill="{ORANGE}"/>
<path d="M{x - r * .68} {y - r * .12}A{r * .7} {r * .7} 0 0 1 {x - r * .1} {y - r * .7}" fill="none" stroke="{PEARL}" stroke-width="{r * .11}" stroke-linecap="round"/>"""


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
            + '<path d="M62 74Q66 58 82 56M174 56Q186 58 190 70" fill="none" stroke="#C8FFD4" stroke-width="10" stroke-linecap="round"/>')


def anchor():
    line = """<g fill="none" stroke="{0}" stroke-width="{1}" stroke-linecap="round" stroke-linejoin="round">
<circle cx="128" cy="54" r="22"/><path d="M128 78V212M84 104H172M42 150C46 192 84 214 128 214S210 192 214 150"/>
<path d="M26 168L42 144L64 164M230 168L214 144L192 164"/></g>"""
    return line.format(INK, 56) + line.format("url(#steelLine)", 26) + \
        '<path d="M121 92V196M90 99H112M112 46Q116 38 124 36" fill="none" stroke="#E4E7F2" stroke-width="8" stroke-linecap="round"/>'


def book():
    a, b = outlined('<path d="M52 44Q52 28 68 28H190Q206 28 206 44V196Q206 212 190 212H76Q52 212 52 190Z"/>')
    return a + f"""<path d="M52 44Q52 28 68 28H190Q206 28 206 44V212H76Q52 212 52 190Z" fill="{DEEP_BLUE}"/>
<path d="M66 186Q66 176 78 176H206V204H78Q66 204 66 194Z" fill="{PEARL}"/><path d="M74 190H206" stroke="{SAND}" stroke-width="5"/>
<path d="M52 44Q52 28 68 28H190Q206 28 206 44V172H76Q60 172 52 184Z" fill="url(#blue)"/>
<path d="M76 28V172" stroke="{DEEP_BLUE}" stroke-width="8"/>
<path d="M94 102C108 74 150 70 166 96L188 80V126L166 110C150 134 108 130 94 102Z" fill="{PEARL}"/><rect x="112" y="90" width="12" height="12" fill="{INK}"/>
<path d="M92 44H176" stroke="{PEARL}" stroke-width="9" stroke-linecap="round"/>
<path d="M150 172H178V236L164 222L150 236Z" fill="{RED}" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>"""


def fish():
    a, b = outlined('<path d="M24 128C44 68 128 54 176 104L232 66V190L176 152C128 202 44 188 24 128Z"/><path d="M92 74L128 36L152 82Z"/>')
    return a + f"""<path d="M92 80L128 36L154 88Z" fill="#F0703F"/><path d="M24 128C44 68 128 54 176 104L232 66V190L176 152C128 202 44 188 24 128Z" fill="url(#orange)"/>
<path d="M30 138C56 156 112 164 160 160C116 196 48 180 30 138Z" fill="#FFE8D0"/><path d="M120 82Q138 128 120 172M190 104L216 90M190 150L216 166" stroke="#F0703F" stroke-width="10" fill="none" stroke-linecap="round"/>
<rect x="54" y="98" width="36" height="36" fill="#fff"/><rect x="56" y="106" width="20" height="24" fill="{INK}"/><rect x="62" y="108" width="8" height="8" fill="#fff"/>
<path d="M66 82Q88 68 108 70" stroke="{PEARL}" stroke-width="9" fill="none" stroke-linecap="round"/>"""


def cross():
    line = '<path d="M72 72L184 184M184 72L72 184" fill="none" stroke="{}" stroke-width="{}" stroke-linecap="round"/>'
    return line.format(INK, 88) + line.format("#D9CDBF", 54) + '<g transform="translate(0 -5)">' + line.format(PEARL, 48) + "</g>"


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


def crown():
    shape = "M36 196L24 80L82 124L128 48L174 124L232 80L220 196Q220 208 206 208H50Q36 208 36 196Z"
    a, _ = outlined(f'<path d="{shape}"/>', 14)
    return a + f'<path d="{shape}" fill="url(#gold)"/><path d="M38 172H218" stroke="{ORANGE}" stroke-width="10"/><rect x="114" y="140" width="28" height="28" fill="{RED}"/><rect x="62" y="148" width="20" height="20" fill="{BLUE}"/><rect x="174" y="148" width="20" height="20" fill="{BLUE}"/><path d="M44 112L80 140" stroke="{PEARL}" stroke-width="9" stroke-linecap="round"/>'


def bobber():
    return f"""<circle cx="128" cy="140" r="92" fill="{INK}"/><rect x="104" y="14" width="48" height="60" rx="14" fill="{INK}"/>
<rect x="118" y="28" width="20" height="50" fill="{PEARL}"/><path d="M52 140A76 76 0 0 1 204 140Z" fill="url(#red)"/><path d="M52 140A76 76 0 0 0 204 140Z" fill="url(#silver)"/>
<path d="M50 140H206" stroke="{INK}" stroke-width="14"/><path d="M76 118Q84 88 112 80" stroke="{PEARL}" stroke-width="12" fill="none" stroke-linecap="round"/>"""


# In sheet order: left to right, top to bottom, 256 pixels each. UiStyle.luau uses the same order.
ICONS = [
    ("Coin", coin(128, 128, 114)), ("Coins", coin(80, 92, 72) + coin(176, 92, 72) + coin(128, 170, 78)),
    ("Anchor", anchor()), ("Book", book()),
    ("Fish", fish()), ("Clover", clover()), ("Close", cross()), ("Hand", hand()),
    ("DieGold", die("dieGold", ORANGE, PEARL)), ("DieSilver", die("silver", "#8D95B8", "#FFFFFF")),
    ("Sparkle", sparkle()), ("Bubble", bubble()),
    ("Glow", glow()), ("Crown", crown()), ("Bobber", bobber()),
]


def sheet():
    steel = '<linearGradient id="steelLine" gradientUnits="userSpaceOnUse" x1="0" y1="20" x2="0" y2="230"><stop offset="0" stop-color="#B4BDE8"/><stop offset=".5" stop-color="#7480BD"/><stop offset="1" stop-color="#4A5590"/></linearGradient>'
    cells = "".join(
        # A little smaller than the cell, so neighbors never bleed in.
        f'<g transform="translate({i % 4 * 256 + 8} {i // 4 * 256 + 8}) scale(.9375)">{svg}</g>'
        for i, (_, svg) in enumerate(ICONS)
    )
    return f"<defs>{GRADIENTS}{steel}</defs>{cells}"


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    render("stud", STUD, 128, 128)
    render("shine", SHINE, 1024, 256)
    render("rays", rays(), 512, 512)
    render("icons", sheet(), 1024, 1024)
    whiten("shine")
    whiten("rays")
    names = [name for name, _ in ICONS]
    cells = [names.index(name) for name in ("Sparkle", "Bubble", "Glow")]
    whiten("icons", [(i % 4 * 256, i // 4 * 256, i % 4 * 256 + 256, i // 4 * 256 + 256) for i in cells])
