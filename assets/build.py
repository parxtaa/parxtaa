"""Draws the Gotham-style night scenes in the README, in a light and a dark version.

Backgrounds are transparent and the edges fade out, so the drawings sit in the page.

    npm i @fontsource/league-gothic @fontsource/barlow-condensed
    pip install fonttools brotli
    python assets/build.py path/to/node_modules/@fontsource
"""
import random
import sys
from pathlib import Path

from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

SRC = Path(sys.argv[1])
SIGN = TTFont(SRC / "league-gothic/files/league-gothic-latin-400-normal.woff2")
BODY = TTFont(SRC / "barlow-condensed/files/barlow-condensed-latin-500-normal.woff2")
SIGNAL, INK = "#ffcf33", "#07090d"
THEMES = {
    "dark": dict(text="#f0f3f6", soft="#a9b1bb", far="#18202b", mid="#232d3a", near="#030406", rim="#3a4757", haze="#ffcf33", hazeop=.16, beam=.42, off="#39434f"),
    "light": dict(text="#0f1319", soft="#4d5661", far="#dfe3e8", mid="#aab2bd", near="#11151b", rim="#11151b", haze="#ffcf33", hazeop=.38, beam=.6, off="#aab2bd"),
}


def text(s, x, y, size, fill, font=BODY, middle=False, track=0.2):
    glyphs, cmap, k = font.getGlyphSet(), font.getBestCmap(), size / font["head"].unitsPerEm
    names = [cmap[ord(c)] for c in s]
    if middle:
        x -= (sum(glyphs[n].width for n in names) * k + track * (len(names) - 1)) / 2
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in names:
        glyphs[n].draw(TransformPen(pen, Transform(k, 0, 0, -k, x, y)))
        x += glyphs[n].width * k + track
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def roof(kind, x, y, w):
    """Gothic rooftops, drawn left to right along the top of a building."""
    m = x + w / 2
    return {
        "flat": f"V{y}H{x+w}",
        "steps": f"V{y}H{x+w*.18:.0f}V{y-14}H{x+w*.34:.0f}V{y-30}H{x+w*.66:.0f}V{y-14}H{x+w*.82:.0f}V{y}H{x+w}",
        "spire": f"V{y}H{m-w*.26:.0f}V{y-20}H{m-w*.14:.0f}L{m:.0f} {y-78}L{m+w*.14:.0f} {y-20}H{m+w*.26:.0f}V{y}H{x+w}",
        "gable": f"V{y}L{x+3} {y-24}L{x+8} {y}L{m:.0f} {y-w*.55:.0f}L{x+w-8} {y}L{x+w-3} {y-24}L{x+w} {y}",
        "tank": f"V{y}H{m-13:.0f}V{y-12}H{m-16:.0f}V{y-34}L{m:.0f} {y-46}L{m+16:.0f} {y-34}V{y-12}H{m+13:.0f}V{y}H{x+w}",
        "crown": f"V{y-12}H{x+w*.12:.0f}V{y}H{x+w*.3:.0f}V{y-12}H{x+w*.42:.0f}V{y}H{x+w*.58:.0f}V{y-12}H{x+w*.7:.0f}V{y}H{x+w*.88:.0f}V{y-12}H{x+w}V{y}",
    }[kind]


def skyline(seed, base, low, high, fill, widths, lights=0.0):
    rng, x, d, lit, last = random.Random(seed), -20, "", "", ""
    while x < 860:
        w, top = rng.randint(*widths), base - rng.randint(low, high)
        kind = last = rng.choice([k for k in ("flat", "steps", "spire", "gable", "tank", "crown") if k != last])
        d += f"M{x} {base}{roof(kind, x, top, w)}V{base}Z"
        for wy in range(top + 14, base - 24, 15):
            for wx in range(x + 9, x + w - 9, 11):
                if rng.random() < lights:
                    lit += f"M{wx} {wy}h4v7h-4z"
        x += w + rng.choice([0, 0, 4])
    return f'<path d="{d}" fill="{fill}"/>' + (f'<path d="{lit}" fill="{SIGNAL}"/>' if lit else "")


def cape(x, y, s, fill, flip=1, edge=""):
    """Someone in a long cape on a rooftop, feet at (x, y), 100 tall, cape blowing one way."""
    body = ("M0-100C6-100 9-95 8-89C8-85 6-82 4-80C13-78 19-74 21-67C25-50 32-34 50-23C62-16 75-15 88-19C79-8 68-3 57-4"
            "C60 0 64 2 69 3C52 7 37 4 27-5L25 0H12L9-9L5 0H-17C-20-18-23-46-20-67C-18-74-12-78-4-80C-6-82-8-85-8-89C-9-95-6-100 0-100Z")
    return f'<path transform="translate({x} {y}) scale({s*flip} {s})" d="{body}" fill="{fill}" {edge}/>'


def signal(cx, cy, r, mark=True):
    k = r / 60
    glyph = f'<g transform="translate({cx} {cy}) scale({k})"><path d="M-36-24L-8 0L-36 24" fill="none" stroke="{INK}" stroke-width="13"/><path d="M2 13H38V26H2Z" fill="{INK}"/></g>' if mark else ""
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{r*1.18:.0f}" ry="{r}" fill="{SIGNAL}"/>{glyph}'


def balloon(x, y, w, s, tail, fill="#fff", ink=INK):
    """A comic speech balloon; tail is the point it speaks from."""
    tx, ty = tail
    base = min(max(tx, x + 30), x + w - 30)
    return (f'<path d="M{base-11} {y+44}L{tx} {ty}L{base+11} {y+44}Z" fill="{fill}" stroke="{ink}" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="50" rx="6" fill="{fill}" stroke="{ink}" stroke-width="2.5"/>'
            f'<path d="M{base-9} {y+46}H{base+9}V{y+49.5}H{base-9}Z" fill="{fill}"/>{text(s, x + w/2, y + 35, 29, ink, middle=True)}')


def save(name, theme, h, c, sky, city):
    """sky is drawn as is; city fades out at the bottom and both sides."""
    (Path(__file__).parent / f"gotham-{name}-{theme}.svg").write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{h}" viewBox="0 0 840 {h}">
<defs><linearGradient id="v" x2="0" y2="1"><stop offset=".78" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<linearGradient id="s"><stop stop-color="#000"/><stop offset=".04" stop-color="#000" stop-opacity="0"/><stop offset=".96" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000"/></linearGradient>
<mask id="fade" maskUnits="userSpaceOnUse" x="0" y="0" width="840" height="{h}"><rect width="840" height="{h}" fill="url(#v)"/><rect width="840" height="{h}" fill="url(#s)"/></mask>
<radialGradient id="haze"><stop stop-color="{c["haze"]}" stop-opacity="{c["hazeop"]}"/><stop offset="1" stop-color="{c["haze"]}" stop-opacity="0"/></radialGradient>
<linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop stop-color="{SIGNAL}" stop-opacity="{c["beam"]}"/><stop offset="1" stop-color="{SIGNAL}" stop-opacity=".1"/></linearGradient></defs>
{sky}
<g mask="url(#fade)">{city}</g>
</svg>
''')


for theme, c in THEMES.items():
    near = lambda seed, base, low, high: skyline(seed, base, low, high, c["near"], (54, 96), .13)
    edge = f'stroke="{c["rim"]}" stroke-width="1.2"' if theme == "dark" else ""

    # The city, with a signal in the sky: a terminal prompt
    save("city", theme, 460, c,
         f'<ellipse cx="662" cy="118" rx="178" ry="118" fill="url(#haze)"/>'
         + text("Parthasarathy", 6, 92, 100, c["text"], SIGN, track=1) + text("Venkidusamy M", 6, 188, 100, c["text"], SIGN, track=1)
         + text("Software engineer. AI agents and developer tools.", 8, 232, 30, c["soft"]),
         skyline(3, 460, 70, 128, c["far"], (46, 84))
         + skyline(12, 460, 44, 92, c["mid"], (50, 90))
         + f'<path d="M508 368L577 134L748 122L536 368Z" fill="url(#beam)"/>' + signal(662, 118, 74)
         + near(5, 460, 34, 80) + f'<path d="M480 460V384H566V460ZM506 384L512 366H532L538 384Z" fill="{c["near"]}" {edge}/>'
         + f'<path d="M190 460V356H182V346H296V356H288V460Z" fill="{c["near"]}" {edge}/>' + cape(236, 347, .98, c["near"], 1, edge))

    # sidekick: it offers, you decide
    save("sidekick", theme, 330, c,
         f'<ellipse cx="420" cy="170" rx="330" ry="150" fill="url(#haze)"/>',
         skyline(21, 330, 90, 160, c["far"], (46, 84)) + skyline(8, 330, 50, 100, c["mid"], (50, 90))
         + f'<path d="M196 330V262H188V250H652V262H644V330Z" fill="{c["near"]}" {edge}/>'
         + cape(548, 251, 1.32, c["near"], 1, edge) + cape(296, 251, .92, SIGNAL, -1, f'stroke="{INK}" stroke-width="2.5"')
         + balloon(120, 60, 350, "Found the bug. Run the fix?", (296, 146)) + balloon(500, 24, 112, "Do it.", (550, 106)))

    # streak: one signal a night, tonight's still to light
    nights, xs = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "tonight"], [78 + i * 114 for i in range(7)]
    lamps = "".join(f'<path d="M{x-5} 262L{x-37} 74H{x+37}L{x+5} 262Z" fill="url(#beam)"/>' + signal(x, 74, 32) for x in xs[:6])
    save("streak", theme, 330, c,
         f'<ellipse cx="{xs[6]}" cy="74" rx="37" ry="31" fill="none" stroke="{c["soft"]}" stroke-width="2.5" stroke-dasharray="7 6"/>',
         skyline(17, 330, 80, 130, c["far"], (46, 84)) + skyline(30, 330, 50, 80, c["mid"], (50, 90)) + near(9, 330, 30, 56) + lamps
         + "".join(f'<path d="M{x-24} 330V268H{x+24}V330ZM{x-9} 268L{x-6} 256H{x+6}L{x+9} 268Z" fill="{c["near"]}" {edge}/>' for x in xs)
         + "".join(text(n, x, 140, 27, c["text"], middle=True) for n, x in zip(nights, xs)))
