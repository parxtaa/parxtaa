"""Draws every tile in this folder, and the README that lays them out.

    pip install fonttools brotli
    python tiles/build.py <folder holding the portfolio's node_modules>

Each tile comes in dark and light, and in a phone size so the words stay readable.
"""
import re, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

here = Path(__file__).parent
fonts = Path(sys.argv[1]) / "node_modules/@fontsource-variable"
themes = {
    "dark": dict(ink="#fff", dim="#a3a3a8", card="#1a1a1c", raised="#2a2a2d", play="#fff", play_ink="#000"),
    "light": dict(ink="#000", dim="#5c5c61", card="#f0f0ee", raised="#fff", play="#000", play_ink="#fff"),
}
RED = "#d71921"
SITE = "https://parxtaa.github.io/portfolio/"


class Face:
    def __init__(self, file, weight, tracking=0):
        self.font = instantiateVariableFont(TTFont(fonts / file), {"wght": weight})
        self.glyphs, self.cmap, self.em = self.font.getGlyphSet(), self.font.getBestCmap(), self.font["head"].unitsPerEm
        self.tracking = tracking

    def width(self, text, size):
        return sum(self.glyphs[self.cmap[ord(c)]].width / self.em + self.tracking for c in text) * size

    def draw(self, text, x, y, size, fill):
        """Words as outlines: GitHub loads no fonts inside pictures"""
        pen, k = SVGPathPen(self.glyphs, lambda v: f"{v:.1f}".rstrip("0").rstrip(".")), size / self.em
        for c in text:
            glyph = self.glyphs[self.cmap[ord(c)]]
            glyph.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += glyph.width * k + self.tracking * size
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'

    def wrap(self, text, size, width):
        lines = [""]
        for word in text.split():
            longer = f"{lines[-1]} {word}".strip()
            if self.width(longer, size) > width: lines.append(word)
            else: lines[-1] = longer
        return lines


dots = Face("doto/files/doto-latin-wght-normal.woff2", 900, -0.03)
sans = Face("archivo/files/archivo-latin-wght-normal.woff2", 400)

icons = {
    "sidekick": ".........|#........|.#.......|..#......|...#.....|..#......|.#.......|#...____.|.........",
    "streak": "....#....|...##....|...###...|.#.####..|.######..|########.|########.|.######..|..####...",
    "source": "..#####..|.#######.|###...###|##.....##|##.....##|###...###|.##...##.|.##...##.|.#.....#.",
    "portfolio": "....#....|...###...|..#####..|.#######.|#########|.###.###.|.##...##.|.##...##.|.##...##.",
    "resume": ".#####...|.#...##..|.#...###.|.#.....#.|.#.###.#.|.#.....#.|.#.###.#.|.#.....#.|.#######.",
    "linkedin": "##.......|##.......|.........|##.#####.|##.##..##|##.##..##|##.##..##|##.##..##|##.##..##",
    "email": ".........|#########|##.....##|#.#...#.#|#..#.#..#|#...#...#|#.......#|#########|.........",
}


def icon(name, cx, cy, size, fill):
    u = size / 9
    def spots(mark):
        return "".join(f'<circle cx="{cx - size/2 + (x+.5)*u:.2f}" cy="{cy - size/2 + (y+.5)*u:.2f}" r="{.41*u:.2f}"/>'
                       for y, row in enumerate(icons[name].split("|")) for x, c in enumerate(row) if c == mark)
    cursor = spots("_")
    out = f'<g fill="{fill}">{spots("#")}'
    if cursor: out += f'<style>@keyframes blink{{50%{{opacity:0}}}}.c{{animation:blink 1.2s step-end infinite}}@media(prefers-reduced-motion:reduce){{.c{{animation:none}}}}</style><g class="c">{cursor}</g>'
    return out + "</g>"


# ── The runner from the portfolio's Play widget ──
body = """....HHHHH...|..HHHHHHHH..|.HHHHHHHHHH.|.HHhKKKKKKH.|.HHhSSSSSS..|.HHhSKSSKS..|.HHhSKSSKS..|.HHhSSSSSS..|..HHhSssS...|..hhHHHHH...|gghHHHHHHH..|gghHHHHhHH..|gghHHHHhHH..|gghHHHHhSS..|.ghHHHHHHH..|..TTTTTTT..."""
strides = [".TTT...TTT..|.TTt....TTT.|WWT.....tTWW|WW.......WW.", "..TTTTTT....|...TTTTt....|...TTttW....|...WWWWW....", "...TTTTTT...|..tTT.TTT...|.WtT...TT...|.WW....WWW..", "..TTTTTT....|...TTTTt....|...TTttW....|...WWWWW...."]
leap = ".TTTT.TTTT..|TTTt...tTTW.|WTt.....WWW.|WW.........."
greys = dict(H=255, h=180, S=140, s=108, K=0, T=124, t=90, W=255, g=108)


def sprite(rows, inverted):
    out = ""
    for y, row in enumerate(rows.split("|")):
        for run in re.finditer(r"([^.])\1*", row):
            v = greys[run[1]]
            v = 255 - v if inverted else v
            out += f'<path fill="rgb({v},{v},{v})" d="M{run.start()} {y}h{len(run[0])}v1h-{len(run[0])}z"/>'
    return out


def runner(x, bottom, width, u, ink, inverted):
    """One loop is the bug crossing 150 pixels; the jump is timed to clear it"""
    W, period = width / u, 150 / 46
    hero = W * .56
    a, z = [(140 - (hero + 2 + d)) / 150 * 100 for d in (26, -26)]
    mid = (a + z) / 2
    step = 28 / 46
    legs = "".join(f'<g class="l" style="animation-delay:{-step + i*step/4:.3f}s{"" if i == 1 else ";opacity:0"}">{sprite(body + "|" + s, inverted)}</g>' for i, s in enumerate(strides))
    specks = "".join(f'<rect x="{i*23 % 150 + k*150}" y="{40 + i*7 % 3}" width="2" height="1"/>' for i in range(14) for k in (0, 1, 2))
    ground = "".join(f'<rect x="{i}" y="38" width="1" height="1"/>' for i in range(0, int(W) + 1, 2))
    return f'''<style>
@keyframes pass{{from{{transform:translateX(140px)}}to{{transform:translateX(-10px)}}}}
@keyframes drift{{to{{transform:translateX(-150px)}}}}
@keyframes leg{{0%,24.9%{{opacity:1}}25%,100%{{opacity:0}}}}
@keyframes hop{{0%,{a:.2f}%{{transform:none;animation-timing-function:cubic-bezier(.333,.667,.667,1)}}{mid:.2f}%{{transform:translateY(-15px);animation-timing-function:cubic-bezier(.333,0,.667,.333)}}{z:.2f}%,100%{{transform:none}}}}
@keyframes up{{0%,{a:.2f}%{{opacity:0}}{a+.01:.2f}%,{z:.2f}%{{opacity:1}}{z+.01:.2f}%,100%{{opacity:0}}}}
@keyframes down{{0%,{a:.2f}%{{opacity:1}}{a+.01:.2f}%,{z:.2f}%{{opacity:0}}{z+.01:.2f}%,100%{{opacity:1}}}}
.b{{transform:translateX({hero+32:.0f}px);animation:pass {period:.3f}s linear infinite}}.d{{animation:drift {period:.3f}s linear infinite}}
.l{{animation:leg {step:.3f}s step-end infinite}}.h{{animation:hop {period:.3f}s infinite}}.u{{opacity:0;animation:up {period:.3f}s step-end infinite}}.r{{animation:down {period:.3f}s step-end infinite}}
@media(prefers-reduced-motion:reduce){{.b,.d,.l,.h,.u,.r{{animation:none!important}}}}
</style><g transform="translate({x} {bottom - 44*u}) scale({u})" shape-rendering="crispEdges"><g fill="{ink}">{ground}<g class="d">{specks}</g></g>
<g class="b" fill="{RED}"><path d="M0 33h7v4H0zM1 32h5v1H1zM0 37h1v1H0zM3 37h1v1H3zM6 37h1v1H6z"/></g>
<g transform="translate({hero:.0f} 18)"><g class="h"><g class="r">{legs}</g><g class="u">{sprite(body + "|" + leap, inverted)}</g></g></g></g>'''


# ── Tiles ──
class Tile:
    """`n` tiles share a row, this is number `i`; the gaps are part of the picture"""
    def __init__(self, phone, height, n=1, i=0):
        page, gap = (336, 8) if phone else (840, 12)
        self.w, self.h = page / n, height
        self.cw = (page - gap * (n - 1)) / n
        self.x = i * (self.cw + gap) - i * self.w
        self.gap, self.r, self.out = gap, (22 if phone else 28), []

    def card(self, fill):
        self.out.append(f'<clipPath id="k"><rect x="{self.x:g}" width="{self.cw:g}" height="{self.h}" rx="{self.r}"/></clipPath><rect x="{self.x:g}" width="{self.cw:g}" height="{self.h}" rx="{self.r}" fill="{fill}"/>')

    def add(self, *parts): self.out += parts

    def save(self, name, title):
        w, h = f"{self.w:g}", self.h + self.gap
        (here / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{title}</title>{"".join(self.out)}</svg>\n')


intro = "I build AI agents and developer tools in TypeScript, from Chennai."
projects = [
    ("sidekick", "sidekick", "A terminal coding agent that asks before every edit and command. In progress", "https://github.com/parxtaa/sidekick"),
    ("streak", "Streak", "An Android habit tracker that keeps everything on the phone", "https://github.com/parxtaa/streak"),
    ("source", "Open source", "Added OpenRouter to Continue, an open-source AI coding assistant", "https://github.com/continuedev/continue/pull/8738"),
]
links = [
    ("portfolio", "Portfolio", SITE),
    ("resume", "Resume", SITE + "Parthasarathy_Venkidusamy.pdf"),
    ("linkedin", "LinkedIn", "https://www.linkedin.com/in/parthasarathyyy-m/"),
    ("email", "Email", "mailto:parthasarathyvenkidusamym@gmail.com"),
]

for theme, c in themes.items():
    for phone in (False, True):
        end = f"-{theme}{'-phone' if phone else ''}"
        pick = lambda big, small: small if phone else big

        size = pick(840, 336) / dots.width("Parthasarathy", 1) * .995
        text, lead = pick((23, 32), (16, 23))
        t = Tile(phone, 0)
        y = size * .78
        t.add(dots.draw("Parthasarathy", -size * .035, y, size, c["ink"]))
        y += size * .22 + pick(34, 24)
        lines = sans.wrap(intro, text, t.w)
        for line in lines: t.add(sans.draw(line, 0, y, text, c["ink"])); y += lead
        t.h = round(y - lead + pick(26, 18))
        t.save("name" + end, "Parthasarathy")

        pad, big, small = pick((26, 46, 18), (14, 27, 12.5))
        high = pick(196, 124)
        t = Tile(phone, high, 2, 0); t.card(c["play"])
        t.add('<g clip-path="url(#k)">', runner(t.x, high, t.cw, pick(2.75, 1.25), c["play_ink"], theme == "dark"), "</g>")
        t.add(dots.draw("Play", t.x + pad, pad + big * .72, big, c["play_ink"]), sans.draw("My portfolio as a game", t.x + pad, pad + big * .72 + small * 1.7, small, c["play_ink"]))
        t.save("play" + end, "Play my portfolio as a game")

        t = Tile(phone, high, 2, 1); t.card(c["card"])
        foot = high - pad
        t.add(sans.draw("Software Engineer", t.x + pad, pad + small * .75, small, c["dim"]),
              dots.draw("Syncfusion", t.x + pad, foot - small * 1.75, pick(46, 23), c["ink"]),
              sans.draw(pick("December 2024 to present", "Since December 2024"), t.x + pad, foot - small * .1, small, c["dim"]))
        t.save("job" + end, "Software Engineer at Syncfusion since December 2024")

        for name, title, about, _ in projects:
            disc, pad, big, small, lead = pick((72, 20, 32, 18, 25), (52, 14, 23, 13, 18))
            left = pad + disc + pick(22, 14)
            t = Tile(phone, 0)
            lines = sans.wrap(about, small, t.w - left - pad)
            block = big * .72 + pick(12, 9) + lead * len(lines) - (lead - small * .75)
            t.h = round(max(disc, block) + 2 * pad)
            t.card(c["card"])
            t.add(f'<circle cx="{pad + disc/2}" cy="{t.h/2}" r="{disc/2}" fill="{c["raised"]}"/>', icon(name, pad + disc / 2, t.h / 2, disc * .46, c["ink"]))
            y = (t.h - block) / 2 + big * .72
            t.add(dots.draw(title, left - big * .05, y, big, c["ink"]))
            y += pick(12, 9) + small * .75
            for line in lines: t.add(sans.draw(line, left, y, small, c["dim"])); y += lead
            t.save(name + end, title)

        for i, (name, title, _) in enumerate(links):
            t = Tile(phone, pick(124, 80), 4, i); t.card(c["card"])
            glyph, small = pick((36, 17), (25, 12))
            mid = t.x + t.cw / 2
            t.add(icon(name, mid, t.h * .4, glyph, c["ink"]), sans.draw(title, mid - sans.width(title, small) / 2, t.h * .82, small, c["ink"]))
            t.save(name + end, title)


def tile(name, alt, url, width="100%"):
    a = "(prefers-color-scheme: dark)"
    return (f'<a href="{url}"><picture>'
            f'<source media="{a} and (max-width: 600px)" srcset="tiles/{name}-dark-phone.svg"><source media="(max-width: 600px)" srcset="tiles/{name}-light-phone.svg">'
            f'<source media="{a}" srcset="tiles/{name}-dark.svg"><img src="tiles/{name}-light.svg" width="{width}" align="top" alt="{alt}"></picture></a>')


# No spaces between tiles, or the rows would wrap
(here.parent / "README.md").write_text("<p>" + "".join([
    tile("name", f"Parthasarathy. {intro}", SITE),
    tile("play", "Play my portfolio as a game", SITE + "game.html", "50%"),
    tile("job", "Software Engineer at Syncfusion since December 2024", SITE + "#experience", "50%"),
    *(tile(n, f"{t}: {about}", url) for n, t, about, url in projects),
    *(tile(n, t, url, "25%") for n, t, url in links),
]).replace("</a><a", "</a><!--\n--><a") + "</p>\n")
