"""Draws the README figures. Text becomes outlines, so it looks the same everywhere.

    npm i @fontsource/instrument-serif @fontsource/instrument-sans
    pip install fonttools brotli
    python assets/build.py path/to/node_modules/@fontsource
"""
import sys
from pathlib import Path
from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

SRC, OUT = Path(sys.argv[1]), Path(__file__).parent
load = lambda f: TTFont(SRC / f)
FONTS = {
    "serif": load("instrument-serif/files/instrument-serif-latin-400-normal.woff2"),
    "sans": load("instrument-sans/files/instrument-sans-latin-400-normal.woff2"),
    "bold": load("instrument-sans/files/instrument-sans-latin-600-normal.woff2"),
}
# Same colours as the portfolio
THEMES = {
    "light": dict(paper="#f7f4ee", sheet="#fdfbf7", ink="#1f1b16", soft="#5e554a", pen="#c2410c", onpen="#fdfbf7", dot="#d9d3c8", edge="#e0dace"),
    "dark": dict(paper="#161513", sheet="#1f1d1a", ink="#efe9de", soft="#aaa398", pen="#ee6b2f", onpen="#161513", dot="#34312d", edge="#34312d"),
}


def text(s, x, y, size, fill, font="sans", anchor="start"):
    f = FONTS[font]
    glyphs, cmap, k = f.getGlyphSet(), f.getBestCmap(), size / f["head"].unitsPerEm
    names = [cmap[ord(c)] for c in s]
    width = sum(glyphs[n].width for n in names) * k
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in names:
        glyphs[n].draw(TransformPen(pen, Transform(k, 0, 0, -k, x, y)))
        x += glyphs[n].width * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def svg(w, h, c, body, css=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs><pattern id="g" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="8" cy="8" r="1" fill="{c["dot"]}"/></pattern>
<marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0 1L9 5L0 9" fill="none" stroke="{c["ink"]}" stroke-width="1.5"/></marker></defs>
<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.slip{{opacity:0}}}}</style>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="14" fill="{c["paper"]}" stroke="{c["edge"]}"/>
{body}
</svg>'''


def box(x, y, w, h, c, hot=False):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{c["pen" if hot else "sheet"]}" stroke="{c["pen" if hot else "ink"]}" stroke-width="1.5"/>'


def arrow(d, c):
    return f'<path d="{d}" fill="none" stroke="{c["ink"]}" stroke-width="1.5" marker-end="url(#a)"/>'


STEPS = [("QA ticket", "sent by webhook"), ("Agent", "reads the issue"), ("Fix", "changes the code"), ("Tests", "check the fix"), ("Pull request", "ready to review")]


def slip(c, move):
    """The ticket: slides behind the boxes, so it shows only on the arrows."""
    css = f".slip{{animation:go 9s linear infinite}}@keyframes go{{to{{transform:{move}}}}}"
    return css, lambda x, y: f'<rect class="slip" x="{x-6}" y="{y-6}" width="12" height="12" rx="2" fill="{c["pen"]}"/>'


def hero_wide(c):
    b = [text("Parthasarathy Venkidusamy M", 34, 88, 64, c["ink"], "serif"),
         text("Software engineer in Chennai. I build AI agents and the tools around them.", 36, 126, 19, c["soft"]),
         f'<rect x="1" y="164" width="838" height="1" fill="{c["edge"]}"/><rect x="1" y="165" width="838" height="168" fill="url(#g)"/>']
    w, gap, y = 134, 26, 226
    xs = [33 + i * (w + gap) for i in range(5)]
    css, ticket = slip(c, "translateX(640px)")
    b += [arrow(f"M{x+w} {y+32}H{x+w+gap-2}", c) for x in xs[:-1]] + [ticket(xs[0] + 67, y + 32)]
    for i, (x, (t, s)) in enumerate(zip(xs, STEPS)):
        hot = i == 4
        b += [box(x, y, w, 64, c, hot), text(t, x + 13, y + 28, 17, c["onpen" if hot else "ink"], "bold"), text(s, x + 13, y + 48, 13, c["onpen" if hot else "soft"])]
    b += [text("30–40 a day", xs[0], y - 16, 24, c["pen"], "serif"), text("about 80% merged the same day", xs[4] + w, y - 16, 24, c["pen"], "serif", "end")]
    b += [f'<rect x="1" y="333" width="838" height="1" fill="{c["edge"]}"/>',
          text("Fig. 1. The bug-fix pipeline I built for Boldcreate at Syncfusion", 34, 361, 14, c["soft"])]
    return svg(840, 384, c, "\n".join(b), css)


def hero_narrow(c):
    b = [text("Parthasarathy", 24, 68, 56, c["ink"], "serif"), text("Venkidusamy M", 24, 122, 56, c["ink"], "serif"),
         text("Software engineer in Chennai.", 25, 160, 19, c["soft"]), text("I build AI agents and the tools around them.", 25, 186, 17.5, c["soft"]),
         f'<rect x="1" y="214" width="398" height="1" fill="{c["edge"]}"/><rect x="1" y="215" width="398" height="482" fill="url(#g)"/>',
         text("30–40 a day", 24, 252, 28, c["pen"], "serif")]
    ys = [268 + i * 78 for i in range(5)]
    css, ticket = slip(c, "translateY(312px)")
    b += [arrow(f"M200 {y+54}V{y+76}", c) for y in ys[:-1]] + [ticket(200, ys[0] + 27)]
    for i, (y, (t, s)) in enumerate(zip(ys, STEPS)):
        hot = i == 4
        b += [box(24, y, 352, 54, c, hot), text(t, 40, y + 34, 20, c["onpen" if hot else "ink"], "bold"), text(s, 360, y + 33, 17, c["onpen" if hot else "soft"], anchor="end")]
    b += [text("about 80% merged the same day", 376, 670, 28, c["pen"], "serif", "end"), f'<rect x="1" y="697" width="398" height="1" fill="{c["edge"]}"/>',
          text("Fig. 1. The bug-fix pipeline I built for", 24, 726, 16.5, c["soft"]), text("Boldcreate at Syncfusion", 24, 748, 16.5, c["soft"])]
    return svg(400, 770, c, "\n".join(b), css)


def sidekick(c):
    b = ['<rect x="1" y="1" width="398" height="218" rx="13" fill="url(#g)"/>',
         arrow("M130 66H156", c), arrow("M244 66H270", c), arrow("M321 92V150H81V96", c)]
    for x, w, t, hot in [(30, 100, "Model", 0), (158, 86, "Ask me", 1), (272, 98, "Run tool", 0)]:
        b += [box(x, 40, w, 52, c, hot), text(t, x + w / 2, 72, 19, c["onpen" if hot else "ink"], "bold", "middle")]
    b += [f'<rect x="130" y="138" width="142" height="24" fill="{c["paper"]}"/>', text("until it’s done", 201, 157, 23, c["soft"], "serif", "middle"),
          text("Fig. 2. The agent loop", 24, 200, 16, c["soft"])]
    return svg(400, 220, c, "\n".join(b))


def streak(c):
    """Two weeks of days: one miss, then a run that reaches today."""
    pts = [(50 + col * 50, 54 + row * 62) for row in range(2) for col in range(7)]
    b = ['<rect x="1" y="1" width="398" height="218" rx="13" fill="url(#g)"/>']
    for a, z in [(0, 3), (5, 6), (7, 12)]:
        b.append(f'<path d="M{pts[a][0]} {pts[a][1]}H{pts[z][0]}" stroke="{c["pen"]}" stroke-width="6"/>')
    for i, (x, y) in enumerate(pts):
        done = i not in (4, 13)
        b.append(f'<circle cx="{x}" cy="{y}" r="15" fill="{c["pen" if done else "sheet"]}" stroke="{c["pen" if i != 4 else "soft"]}" stroke-width="1.5"{"" if done or i == 13 else " stroke-dasharray=\'3 3\'"}/>')
    b += [text("today", 350, 157, 23, c["pen"], "serif", "middle"), text("Fig. 3. Don’t break the chain", 24, 200, 16, c["soft"])]
    return svg(400, 220, c, "\n".join(b))


for theme, c in THEMES.items():
    for draw in (hero_wide, hero_narrow, sidekick, streak):
        (OUT / f"{draw.__name__.replace('_', '-')}-{theme}.svg").write_text(draw(c))
