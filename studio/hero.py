"""The contribution graph stands up, then its blocks rebuild themselves as name, loop, memory and proof."""
import math
import random

from voxel import Scene, depth, text, visible

LETTERS = {
    "R": ["#######..", "########.", "###..####", "###...###", "###..####", "########.",
          "#######..", "###.###..", "###..###.", "###..####", "###...###", "###...###"],
    "O": ["..######..", ".########.", "####..####"] + ["###....###"] * 6 + ["####..####", ".########.", "..######.."],
    "M": ["###.......###", "####.....####", "#####...#####", "######.######", "#############", "###.#####.###",
          "###..###..###", "###...#...###"] + ["###.......###"] * 4,
    "I": ["###"] * 12,
    "L": ["###....."] * 9 + ["########"] * 3,
    "U": ["###....###"] * 9 + ["####..####", ".########.", "..######.."],
    "Z": ["##########"] * 3 + [".....####.", "....####..", "...####...", "..####....", ".####.....", "####......"]
         + ["##########"] * 3,
}
PITCH = 1.6
WIDTH = 53 * PITCH
SECONDS = 34
CENTER = 54


def skyline(days):
    cells = []
    for i, count in enumerate(days):
        x, z = (i // 7) * PITCH, (i % 7) * PITCH
        color = "blue" if count < 4 else "mint" if count < 13 else "gold" if count < 40 else "red"
        cells += [((x, y, z), color) for y in range(round(math.sqrt(count)))]
    return cells


def name_wall():
    cells, x = [], 0
    for char in "ROM ILUZ":
        if char == " ":
            x += 5
            continue
        rows = LETTERS[char]
        cells += [(x + c, 11 - r, z) for r, row in enumerate(rows) for c, on in enumerate(row) if on == "#" for z in (0, 1)]
        x += len(rows[0]) + 2
    shift = (WIDTH - x + 2) / 2
    return [((c[0] + shift, c[1] + 1, c[2] + 5), "gold") for c in visible(cells)]


def loop(turn):
    cells = []
    for gx in range(-14, 15):
        for gy in range(-14, 15):
            radius, angle = math.hypot(gx, gy), math.degrees(math.atan2(gy, gx)) % 360
            band = 7.2 <= radius <= 10.8 and 50 <= angle <= 335
            head = 0 <= angle - 5 <= 45 and abs(radius - 9) <= (angle - 2) / 48 * 5.2
            if band or head:
                cells += [((gx, gy, z), "red" if head else "blue") for z in (0, 1, 2)]
    shown = set(visible([c for c, _ in cells]))
    a = math.radians(turn)
    return [((CENTER + x * math.cos(a) - y * math.sin(a), 13 + x * math.sin(a) + y * math.cos(a), z + 4), color)
            for (x, y, z), color in cells if (x, y, z) in shown]


def database(gap):
    cells = []
    for level in range(3):
        for gx in range(-8, 9):
            for gz in range(-8, 9):
                if math.hypot(gx, gz) <= 8.3:
                    cells += [(gx, level * 6 + y, gz) for y in range(4)]
    leaf = [(gx, gy, 12) for gy in range(-3, 14) for gx in range(-4, 5)
            if abs(gx) <= (0.4 if gy < 0 else 4.4 * math.sin(math.pi * ((gy + 0.6) / 14) ** 0.62))]
    return ([((CENTER + x, y + 1 + (y // 6) * gap, z + 4), "bone") for x, y, z in visible(cells)]
            + [((CENTER + x + 6, y + 4 + gap, z + 4), "mint") for x, y, z in leaf])


def check():
    def near(px, py, ax, ay, bx, by):
        t = max(0, min(1, ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
        return math.hypot(px - ax - t * (bx - ax), py - ay - t * (by - ay)) <= 2.7
    cells = [(x, y, z) for x in range(-5, 30) for y in range(-5, 25) for z in range(4)
             if near(x, y, 0, 9, 7, 2) or near(x, y, 7, 2, 21, 18)]
    return [((CENTER - 11 + x, y + 2, z + 3), "mint") for x, y, z in visible(cells)]


CAPTIONS = [
    ("{total} contributions in a year", "The same graph you know from this page, standing up."),
    ("Coding agents say they’re done", "I build open-source tools that make them prove it."),
    ("Loops", "cc10x sends work back until the evidence holds up."),
    ("Memory", "Memongo and jevmory carry it into the next session."),
    ("Proof", "mifal refuses a record without its evidence."),
]
GLIDE, OUT, IN = "cubic-bezier(.6,0,.2,1)", "cubic-bezier(.6,0,.85,.6)", "cubic-bezier(.12,.5,.25,1)"


def hero(data, theme):
    scene = Scene(1520, 800, (22, 705), 17, theme, "Rom Iluz, built from a year of GitHub contributions")
    days = data["days"][-371:]
    for i, count in enumerate(days):
        color = "floor" if not count else "blue" if count < 4 else "mint" if count < 13 else "gold" if count < 40 else "red"
        fade = "" if not count else ' opacity=".38"'
        scene.body.append(scene.tile((i // 7) * PITCH, (i % 7) * PITCH, 1.3, 1.3, color).replace("/>", fade + "/>"))

    shapes = {"s": skyline(days), "n": name_wall(), "l": loop(0), "d": database(0), "k": check()}
    total = max(len(cells) for cells in shapes.values())
    order = {key: sorted(cells, key=lambda cell: depth(cell[0])) for key, cells in shapes.items()}
    pick = lambda cells: [cells[i * len(cells) // total] for i in range(total)]
    base = shapes["l"]
    rank = sorted(range(len(base)), key=lambda i: depth(base[i][0]))
    for key, turn in (("m", -35), ("o", -70)):
        turned = loop(turn)
        order[key] = [turned[i] for i in rank]
    flat = shapes["d"]
    rank = sorted(range(len(flat)), key=lambda i: depth(flat[i][0]))
    spread = database(2)
    order["e"] = [spread[i] for i in rank]
    placed = {key: pick(cells) for key, cells in order.items()}

    timeline = [(0, "s", GLIDE), (6, "s", GLIDE), (13, "n", "linear"), (18, "n", OUT), (19, "p", IN), (20.5, "n", "linear"),
                (29, "n", OUT), (32.5, "r", IN), (38, "l", "linear"), (43, "m", "linear"), (48, "o", OUT),
                (51.5, "r", IN), (57, "d", GLIDE), (61, "e", GLIDE), (66, "d", OUT),
                (69.5, "r", IN), (75, "k", "linear"), (89, "k", GLIDE), (97, "s", "linear"), (100, "s", "linear")]
    pop = scene.delta((-0.6, 0.6, 2.2))
    frames = "".join(
        f"{t:g}%{{transform:translate(var(--{'n' if key == 'p' else key}))"
        f"{f' translate({pop})' if key == 'p' else ''};animation-timing-function:{ease}}}" for t, key, ease in timeline)
    scene.css.append(f"@keyframes go{{{frames}}}use{{transform:translate(var(--n));color:{scene.colors['gold']};"
                     f"animation:go {SECONDS}s infinite backwards}}")

    rng, palettes, blocks = random.Random(13), {}, []
    for i in range(total):
        x = placed["n"][i][0][0]
        drift = rng.random() * WIDTH
        placed_r = (drift, 15 + 6 * math.sin(drift / 9) + rng.gauss(0, 2.6), 5 + rng.gauss(0, 3))
        points = {key: cells[i][0] for key, cells in placed.items()} | {"r": placed_r}
        look = tuple(placed[key][i][1] for key in "snldk")
        palette = palettes.setdefault(look, f"c{len(palettes)}")
        variables = ";".join("--{}:{:.0f}px,{:.0f}px".format(key, *(10 * v for v in scene.at(p))) for key, p in points.items())
        blocks.append(f'<use href="#b" class="{palette}" style="{variables};animation-delay:{1.3 * x / WIDTH:.2f}s"/>')
    for (s, n, l, d, k), palette in palettes.items():
        c = scene.colors
        steps = [(0, s), (7, s), (12, n), (18, n), (19, "red"), (20.5, n), (30, n), (35, l), (49, l), (54, d), (67, d),
                 (72, k), (90, k), (96, s), (100, s)]
        scene.css.append(f"@keyframes {palette}{{{''.join(f'{t:g}%{{color:{c[v]}}}' for t, v in steps)}}}"
                         f".{palette}{{animation-name:go,{palette};animation-duration:{SECONDS}s}}")

    windows = [(-4, 7), (11, 30), (36, 50), (55, 68), (73, 90)]
    for i, ((big, small), (start, end)) in enumerate(zip(CAPTIONS, windows)):
        stops = [(0, 1), (end - 2, 1), (end, 0), (97, 0), (100, 1)] if i == 0 else \
            [(0, 0), (start, 0), (start + 3, 1), (end - 2, 1), (end, 0), (100, 0)]
        scene.css.append(f"@keyframes t{i}{{{''.join(f'{t}%{{opacity:{o}}}' for t, o in stops)}}}"
                         f".t{i}{{opacity:{int(i == 1)};animation:t{i} {SECONDS}s .6s infinite backwards}}")
        scene.body.append(f'<g class="t{i}">'
                          + text(big.format(total=f"{data['total']:,}"), 24, 76, 66, "bold", scene.colors["ink"])
                          + text(small, 26, 126, 35, "regular", scene.colors["soft"]) + "</g>")
    # Positions are stored as tenths so whole numbers keep sub-pixel accuracy.
    scene.css = [css.replace(f"translate({pop})", "translate({})".format(tenfold(pop))) for css in scene.css]
    svg = scene.render()
    return svg.replace("</svg>", f'<g transform="scale(.1)">{"".join(blocks)}</g></svg>').replace(
        '<g id="b">', '<g id="b" transform="scale(10)">')


def tenfold(pair):
    return ",".join(f"{float(v[:-2]) * 10:.0f}px" for v in pair.split(","))
