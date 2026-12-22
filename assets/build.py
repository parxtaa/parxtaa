"""Draws the film noir stills in the README. Lettering becomes outlines, so it looks the same everywhere.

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

BLACK, RED = "#0a0a0b", "#d7263d"
SRC = Path(sys.argv[1])
SIGN = TTFont(SRC / "league-gothic/files/league-gothic-latin-400-normal.woff2")
SUBS = TTFont(SRC / "barlow-condensed/files/barlow-condensed-latin-500-normal.woff2")


def text(s, x, y, size, fill, font, middle=False, track=0):
    glyphs, cmap, k = font.getGlyphSet(), font.getBestCmap(), size / font["head"].unitsPerEm
    names = [cmap[ord(c)] for c in s]
    if middle:
        x -= (sum(glyphs[n].width for n in names) * k + track * (len(names) - 1)) / 2
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in names:
        glyphs[n].draw(TransformPen(pen, Transform(k, 0, 0, -k, x, y)))
        x += glyphs[n].width * k + track
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def subtitle(s, y):
    return text(s, 420, y, 31, "#f2f2ef", SUBS, middle=True, track=0.3)


def save(name, h, body):
    (Path(__file__).parent / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{h}" viewBox="0 0 840 {h}">\n'
        f'<rect width="840" height="{h}" fill="{BLACK}"/>\n{body}\n</svg>\n')


# Someone in a hat, standing on (0, 0), 170 tall
FIGURE = ("M-30-139Q-31-145-20-147L-17-163Q-15-171-7-169Q0-166 7-169Q15-171 17-163L20-147Q31-145 30-139Q0-131-30-139Z"
          "M-13-140L13-140Q14-124 7-117L8-111Q26-106 31-97L37-52Q38-44 32-43L27-45L31-16L16-14L15 0L2 0L1-14L-1-14L-2 0L-15 0L-16-14L-31-16L-27-45L-32-43Q-38-44-37-52L-31-97Q-26-106-8-111L-7-117Q-14-124-13-140Z")

# 1. The office door
slats = "".join(f'<path d="M80 {y}L700 {y-46}V{y-32}L80 {y+14}Z"/>' for y in range(40, 420, 30))
save("door", 420, f'''<defs>
<radialGradient id="glow" cx=".78" cy=".42" r=".85"><stop stop-color="#f4f4f1"/><stop offset=".5" stop-color="#c4c4c1"/><stop offset="1" stop-color="#77777a"/></radialGradient>
<linearGradient id="wood" x2="0" y2="1"><stop stop-color="#242427"/><stop offset="1" stop-color="#141416"/></linearGradient>
<radialGradient id="knob" cx=".35" cy=".3" r=".8"><stop stop-color="#e8e8e4"/><stop offset=".4" stop-color="#77777a"/><stop offset="1" stop-color="#1b1b1d"/></radialGradient>
<filter id="far" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.2"/></filter>
<filter id="soft"><feGaussianBlur stdDeviation="3"/></filter>
<clipPath id="glass"><rect x="80" y="36" width="610" height="300"/></clipPath></defs>
<rect x="36" width="768" height="420" fill="url(#wood)"/>
<path d="M36 0V420M804 0V420" stroke="#000" stroke-width="5"/>
<rect x="72" y="28" width="626" height="316" fill="#050506"/>
<g clip-path="url(#glass)"><rect x="80" y="36" width="610" height="300" fill="url(#glow)"/>
<g filter="url(#soft)" opacity=".16">{slats}</g>
<g transform="translate(600 545) scale(2.7)" opacity=".9"><path d="{FIGURE}" fill="#111113" filter="url(#far)"/></g></g>
<path d="M72 344H698V28" fill="none" stroke="#4a4a4e" stroke-width="1.5"/>
<rect x="80" y="374" width="610" height="60" fill="none" stroke="#000" stroke-width="3"/><path d="M80 376H690" stroke="#38383c"/>
<rect x="735" y="196" width="28" height="92" rx="3" fill="#2f2f33" stroke="#000"/><circle cx="749" cy="226" r="19" fill="url(#knob)"/><path d="M749 260a4 4 0 0 1 2 7l2 10h-8l2-10a4 4 0 0 1 2-7" fill="#000"/>
{text("Parthasarathy", 112, 132, 87, "#0c0c0d", SIGN, track=1)}
{text("Venkidusamy M", 112, 218, 87, "#0c0c0d", SIGN, track=1)}
<path d="M114 244H270" stroke="{RED}" stroke-width="4"/>
{text("Software engineer", 113, 281, 31, "#0c0c0d", SUBS, track=.4)}
{text("AI agents and developer tools", 113, 314, 31, "#0c0c0d", SUBS, track=.4)}''')

# 2. sidekick: the partner under the streetlamp is a terminal cursor
rng = random.Random(7)
rain = "".join(f"M{x} {y}l-4 {rng.randint(14, 26)}" for x, y in ((rng.randint(0, 840), rng.randint(-10, 235)) for _ in range(90)))
save("sidekick", 340, f'''<defs>
<linearGradient id="cone" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".95"/><stop offset="1" stop-color="#d8d8d4" stop-opacity=".5"/></linearGradient>
<radialGradient id="pool"><stop stop-color="#d9d9d5"/><stop offset=".65" stop-color="#8b8b8a"/><stop offset="1" stop-color="{BLACK}" stop-opacity="0"/></radialGradient>
<filter id="fog" x="-20%" width="140%"><feGaussianBlur stdDeviation="7"/></filter></defs>
<style>.cursor{{animation:b 1.2s steps(1) infinite}}@keyframes b{{50%{{opacity:.25}}}}@media (prefers-reduced-motion:reduce){{.cursor{{animation:none}}}}</style>
<path d="M0 0H190V238H0ZM650 0H840V238H650Z" fill="#131315"/><path d="M190 0V238M650 0V238" stroke="#29292c" stroke-width="2"/>
<path d="M40 60h34v52H40zM112 60h34v52h-34zM694 60h34v52h-34zM766 60h34v52h-34zM40 150h34v52H40zM766 150h34v52h-34z" fill="#1d1d20"/>
<path d="M394 26H446L640 246H200Z" fill="url(#cone)" filter="url(#fog)"/>
<ellipse cx="420" cy="244" rx="290" ry="34" fill="url(#pool)"/>
<path d="{rain}" stroke="#fff" stroke-opacity=".22" stroke-width="1"/>
<path d="M420 0V12M386 28Q390 10 420 10T454 28Z" fill="#000" stroke="#4a4a4e" stroke-width="2"/>
<path d="M320 240H354L292 286H224ZM482 242H532L604 286H540Z" fill="#000" opacity=".72"/>
<g transform="translate(336 242) scale(1.06)"><path d="{FIGURE}" fill="#060607"/></g>
<path d="M424 160L460 192L424 224" fill="none" stroke="{RED}" stroke-width="15"/><rect class="cursor" x="482" y="142" width="50" height="100" fill="{RED}"/>
{subtitle("“I can fix it. Say yes and I’ll run the command.”", 318)}''')

# 3. streak: a lit window for every day you showed up
lit = {0, 1, 3, 7, 8, 9, 10, 12, *range(14, 27)}
windows = "".join(
    f'<rect x="{238 + i%7*54}" y="{54 + i//7*50}" width="34" height="34" fill="{RED if i == 27 else "#ecece7" if i in lit else "#1c1c1f"}"/>'
    + (f'<path d="M{238 + i%7*54} {71 + i//7*50}h34m-17-17v34" stroke="#0a0a0b" stroke-width="2"/>')
    for i in range(28))
save("streak", 340, f'''<defs><radialGradient id="sky" cx=".5" cy=".75" r=".7"><stop stop-color="#4b4b4f"/><stop offset="1" stop-color="{BLACK}"/></radialGradient>
<filter id="spill" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9"/></filter></defs>
<rect width="840" height="270" fill="url(#sky)"/>
<path d="M0 270V120H70V96H128V270ZM128 270V160H206V270ZM636 270V138H700V110H768V270ZM768 270V72H840V270Z" fill="#101012"/>
<path d="M206 270V32H262V14H318V32H634V270Z" fill="#070708"/><path d="M540 32V6M528 12h24" stroke="#070708" stroke-width="3"/>
<g filter="url(#spill)" opacity=".35">{windows}</g>{windows}
<rect y="262" width="840" height="78" fill="{BLACK}"/>
{subtitle("“One light for every day you showed up. Tonight’s is red.”", 312)}''')
