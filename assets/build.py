"""Draws the README figures as kolams: one unbroken line looping around dots that mean something.

    npm i @fontsource/anek-latin
    pip install fonttools brotli
    python assets/build.py path/to/node_modules/@fontsource/anek-latin/files
"""
import math
import random
import sys
from pathlib import Path

from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FLOOR, RICE, SOFT, TURMERIC = "#0d4a40", "#f4f7f2", "#b5cdc4", "#f5bd3d"
FONTS = {w: TTFont(Path(sys.argv[1]) / f"anek-latin-latin-{w}-normal.woff2") for w in (400, 600)}
SIDES = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
BACK = {"N": "S", "S": "N", "E": "W", "W": "E"}

# A typical day: 30-40 tickets, about 80% merged the same day. So 35 dots, 28 of them merged.
DAY = {(x, y) for y, reach in {0: 5, 1: 3, -1: 3, 2: 2, -2: 2}.items() for x in range(-reach, reach + 1)}
LATER = {(0, 0), (-5, 0), (5, 0), (-2, -2), (2, -2), (-2, 2), (2, 2)}
assert (len(DAY), len(LATER)) == (35, 7)


def side(cell, s):
    """A shared name for the border between two neighbouring dots."""
    return (2 * cell[0] + SIDES[s][0], 2 * cell[1] + SIDES[s][1])


def borders(cells):
    every = {side(c, s) for c in cells for s in SIDES}
    inner = {side(c, s) for c in cells for s in SIDES if (c[0] + SIDES[s][0], c[1] + SIDES[s][1]) in cells}
    return every - inner, inner


def trace(cells, closed):
    """Follow the line from one dot. Returns the (dot, from side, to side) arcs it draws."""
    cell, a, b = start = (min(cells), "N", "E")
    arcs = []
    while True:
        arcs.append((cell, a, b))
        if side(cell, b) in closed:      # turn back around the same dot
            a, b = b, BACK[a]
        else:                            # cross over to the next dot
            dx, dy = SIDES[b]
            cell, a, b = (cell[0] + dx, cell[1] + dy), BACK[b], BACK[a]
        if (cell, a, b) == start:
            return arcs


def weave(cells, seed):
    """Try symmetric patterns until a single line covers every dot."""
    rng = random.Random(seed)
    outer, inner = borders(cells)
    groups = sorted({tuple(sorted({(x, y), (-x, y), (x, -y), (-x, -y)})) for x, y in inner})
    for _ in range(100000):
        density = rng.uniform(0.2, 0.5)
        closed = outer | {e for g in groups if rng.random() < density for e in g}
        if len(trace(cells, closed)) == 4 * len(cells):  # four arcs around each dot: nothing missed
            return closed
    raise SystemExit("no single-line kolam found")


def line(cells, closed, cx, cy, px, py, width=3.4, css=""):
    def end(cell, s, other):
        """Where an arc meets a side, and which way the line heads towards the other side."""
        (dx, dy), (ox, oy) = SIDES[s], SIDES[other]
        shut = side(cell, s) in closed
        r = 0.4 if shut else 0.5
        tx, ty = (ox, oy) if shut else ((ox - dx) / math.sqrt(2), (oy - dy) / math.sqrt(2))
        return cell[0] + dx * r, cell[1] + dy * r, tx, ty

    at = lambda x, y: f"{cx + x*px:.1f} {cy + y*py:.1f}"
    d = ""
    for cell, a, b in trace(cells, closed):
        x0, y0, ux, uy = end(cell, a, b)
        x1, y1, vx, vy = end(cell, b, a)
        k = 0.39 * math.dist((x0, y0), (x1, y1))
        d += "" if d else f"M{at(x0, y0)}"
        d += f"C{at(x0+ux*k, y0+uy*k)} {at(x1+vx*k, y1+vy*k)} {at(x1, y1)}"
    return f'<path class="{css}" pathLength="1" d="{d}Z" fill="none" stroke="{RICE}" stroke-width="{width}" stroke-linejoin="round"/>'


def dot(x, y, full, r=7):
    paint = f'fill="{TURMERIC}"' if full else f'fill="none" stroke="{SOFT}" stroke-width="2"'
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r if full else r - 1:g}" {paint}/>'


def text(s, x, y, size, fill=RICE, weight=400, anchor="start"):
    f = FONTS[weight]
    glyphs, cmap, k = f.getGlyphSet(), f.getBestCmap(), size / f["head"].unitsPerEm
    names = [cmap[ord(c)] for c in s]
    width = sum(glyphs[n].width for n in names) * k
    x -= {"start": 0, "middle": width / 2}[anchor]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in names:
        glyphs[n].draw(TransformPen(pen, Transform(k, 0, 0, -k, x, y)))
        x += glyphs[n].width * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def save(name, w, h, parts):
    style = ("<style>.draw{stroke-dasharray:1;animation:d 6s cubic-bezier(.4,0,.3,1)}@keyframes d{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}"
             "@media (prefers-reduced-motion:reduce){.draw{animation:none}}</style>")
    body = "\n".join([style, f'<rect width="{w}" height="{h}" fill="{FLOOR}"/>', *parts])
    (Path(__file__).parent / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n{body}\n</svg>\n')


def day(cx, cy, pitch):
    dots = [dot(cx + x * pitch, cy + y * pitch, (x, y) not in LATER, pitch * 0.18) for x, y in sorted(DAY)]
    return [*dots, line(DAY, weave(DAY, "Parthasarathy Venkidusamy M"), cx, cy, pitch, pitch, pitch * 0.08, "draw")]


def chain(n, cx, cy, px, py):
    cells = {(x, 0) for x in range(n)}
    return line(cells, borders(cells)[0], cx, cy, px, py)


save("day-wide", 840, 300, [
    text("My agent’s day", 40, 82, 40, weight=600), text("fixing bugs", 40, 122, 40, weight=600),
    text("35 QA tickets come in", 40, 172, 20),
    dot(48, 201, True), text("28 fixes merged the same day", 66, 208, 20),
    dot(48, 235, False), text("7 take longer", 66, 242, 20),
    *day(586, 150, 42)])
save("day-narrow", 400, 430, [
    text("My agent’s day fixing bugs", 24, 54, 31, weight=600),
    *day(200, 178, 33),
    text("35 QA tickets come in", 24, 322, 21),
    dot(32, 351, True), text("28 fixes merged the same day", 50, 358, 21),
    dot(32, 387, False), text("7 take longer", 50, 394, 21)])

steps = ["reads", "asks you", "edits", "asks you", "runs tests"]
save("sidekick", 440, 130, [
    *[dot(60 + i * 80, 52, s == "asks you", 8) for i, s in enumerate(steps)], chain(5, 60, 52, 80, 56),
    *[text(s, 60 + i * 80, 108, 17, TURMERIC if s == "asks you" else RICE, 600 if s == "asks you" else 400, "middle") for i, s in enumerate(steps)]])
days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "today"]
save("streak", 440, 130, [
    *[dot(46 + i * 58, 52, i < 6, 8) for i in range(7)], chain(6, 46, 52, 58, 56),
    *[text(s, 46 + i * 58, 108, 17, RICE, 600 if s == "today" else 400, "middle") for i, s in enumerate(days)]])
