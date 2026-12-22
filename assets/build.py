"""Draws the kolams in the README: one unbroken line around every dot.

The name seeds the pattern, so the same name always gives the same kolam.
Run with: python assets/build.py
"""
import math
import random
from pathlib import Path

FLOOR, RICE = "#0d4a40", "#f4f7f2"
SIDES = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
BACK = {"N": "S", "S": "N", "E": "W", "W": "E"}


def side(cell, s):
    """A shared name for the border between two neighbouring dots."""
    dx, dy = SIDES[s]
    return (2 * cell[0] + dx, 2 * cell[1] + dy)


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


def kolam(name, cells):
    """Try symmetric patterns seeded by the name until a single line covers every dot."""
    rng = random.Random(name)
    sides = {side(c, s) for c in cells for s in SIDES}
    inner = {side(c, s) for c in cells for s in SIDES if (c[0] + SIDES[s][0], c[1] + SIDES[s][1]) in cells}
    groups = sorted({tuple(sorted({(x, y), (-x, y), (x, -y), (-x, -y)})) for x, y in inner})
    for _ in range(200000):
        density = rng.uniform(0.35, 0.55)
        closed = sides - inner | {e for g in groups if rng.random() < density for e in g}
        arcs = trace(cells, closed)
        if len(arcs) == 4 * len(cells):  # four arcs around each dot means nothing was missed
            return arcs, closed
    raise SystemExit(f"no single-line kolam found for {name}")


def draw(name, cells, w, h, pitch, seconds=0, gutter=0):
    arcs, closed = kolam(name, cells)

    def end(cell, s, other):
        """Where an arc meets a side, and which way the line is heading towards the other side."""
        (dx, dy), (ox, oy) = SIDES[s], SIDES[other]
        shut = side(cell, s) in closed
        r = 0.4 if shut else 0.5
        tx, ty = (ox, oy) if shut else ((ox - dx) / math.sqrt(2), (oy - dy) / math.sqrt(2))
        return cell[0] + dx * r, cell[1] + dy * r, tx, ty

    at = lambda x, y: f"{w/2 + x*pitch:.1f} {h/2 + y*pitch:.1f}"
    d = ""
    for cell, a, b in arcs:
        x0, y0, ux, uy = end(cell, a, b)
        x1, y1, vx, vy = end(cell, b, a)
        k = 0.39 * math.dist((x0, y0), (x1, y1))
        d += "" if d else f"M{at(x0, y0)}"
        d += f"C{at(x0+ux*k, y0+uy*k)} {at(x1+vx*k, y1+vy*k)} {at(x1, y1)}"
    dots = "".join(f'<circle cx="{w/2+x*pitch:g}" cy="{h/2+y*pitch:g}" r="{pitch*.075:g}"/>' for x, y in sorted(cells))
    out = Path(__file__).parent / f"kolam-{name.split()[0].lower()}.svg"
    style = "" if not seconds else f"""<style>.line{{stroke-dasharray:1;animation:draw {seconds}s cubic-bezier(.4,0,.3,1)}}@keyframes draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}@media (prefers-reduced-motion:reduce){{.line{{animation:none}}}}</style>
"""
    out.write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w+gutter}" height="{h+gutter}" viewBox="0 0 {w+gutter} {h+gutter}">
{style}<rect width="{w}" height="{h}" fill="{FLOOR}"/>
<g fill="{RICE}">{dots}</g>
<path class="line" pathLength="1" d="{d}Z" fill="none" stroke="{RICE}" stroke-width="{pitch*.085:g}" stroke-linejoin="round"/>
</svg>
''')
    print(out.name, len(cells), "dots")


def diamond(reach, rows):
    return {(x, y) for y in range(-rows, rows + 1) for x in range(-reach, reach + 1) if abs(x) + abs(y) <= reach}


draw("Parthasarathy Venkidusamy M", diamond(9, 3), 840, 330, 40, seconds=9)
draw("sidekick", diamond(3, 3), 240, 240, 31, gutter=30)
draw("streak", diamond(3, 3), 240, 240, 31, gutter=30)
