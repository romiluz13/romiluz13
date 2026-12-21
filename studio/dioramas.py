"""Six small machines, each acting out what its project does."""
import math
import random

from voxel import Scene, depth, visible

LINE, SOFT = "linear", "cubic-bezier(.6,0,.2,1)"
BACK, FRONT = -1000, 1000


def box(x, y, z, w, h, d):
    return [(x + i, y + j, z + k) for i in range(w) for j in range(h) for k in range(d)]


def cc10x(theme):
    """Work laps the track, and the gate only lifts once it arrives mint."""
    s = Scene(760, 420, (122, 262), 25, theme, "Blocks lap a track until a gate lets them through")
    for x, z, w, d in ((-4, 8, 24, 2), (0, 0, 14, 2), (0, 2, 2, 6), (12, 2, 2, 6)):
        s.body.append(s.tile(x, z, w, d, "track"))
    s.add(box(14, 0, 7, 1, 5, 1), "slate")
    s.add(box(14, 0, 10, 1, 5, 1), "slate", key=FRONT)
    lift = [(0, (0, 0, 0), None, 1, SOFT), (6, (0, 3.4, 0), None, 1, LINE), (22, (0, 3.4, 0), None, 1, SOFT),
            (29, (0, 0, 0), None, 1, LINE), (100, (0, 0, 0), None, 1, LINE)]
    s.add(box(14, 0, 8, 1, 2, 2), "blue", key=BACK + 1, motion=s.motion(6, lift, delay=-1.9))
    # A lap takes 4 s and blocks enter every 6 s, so two on the track are always half a lap apart.
    lap = 100 * 4 / 18
    stops = [(0, (-6, 0, 8), "red", 0, LINE), (3, (-4, 0, 8), "red", 1, LINE)]
    route = [((12, 0, 8), 0), ((12, 0, 0), 0.2), ((0, 0, 0), 0.5), ((0, 0, 8), 0.7)]
    colors = [["red", "red", "red", "red"], ["gold", "gold", "mint", "mint"]]
    for turn in range(2):
        for (spot, part), color in zip(route, colors[turn]):
            before = stops[-1][2]
            t = 14 + lap * (turn + part)
            stops.append((round(t, 2), spot, before, 1, LINE))
            if color != before:
                near = {(12, 0, 8): (12, 0, 7), (0, 0, 0): (0, 0, 1)}[spot]
                stops.append((round(t + lap / 40, 2), near, color, 1, LINE))
    t = 14 + lap * 2
    stops += [(round(t, 2), (12, 0, 8), "mint", 1, LINE), (round(t + 8, 2), (20, 0, 8), "mint", 1, LINE),
              (round(t + 9.5, 2), (21.5, 0, 8), "mint", 0, LINE), (100, (21.5, 0, 8), "mint", 0, LINE)]
    for i in range(3):
        s.add(box(0, 0, 0, 2, 2, 2), "mint", key=BACK + 2 + i, motion=s.motion(18, stops, delay=-6 * i, still=(5 * i, 0, 8)))
    return s.render()


def mifal(theme):
    """Five agents feed one gate; the record without evidence is thrown out."""
    s = Scene(760, 420, (52, 245), 20, theme, "Five streams of blocks meet one gate, and one block is refused")
    agents = ["blue", "gold", "pink", "bone", "slate"]
    s.body.append(s.tile(12, 6, 18, 2, "track"))
    s.body.append(s.tile(10, 0, 2, 14, "track"))
    for i, color in enumerate(agents):
        s.body.append(s.tile(0, i * 3, 10, 2, "track"))
        s.add(box(-1, 0, i * 3, 2, 3 + (i * 2) % 3, 2), color)
    s.add(box(17, 0, 4, 1, 6, 1), "blue")
    s.add(box(17, 0, 9, 1, 6, 1) + box(17, 5, 5, 1, 1, 4), "blue", key=FRONT)
    for i, color in enumerate(agents):
        z = i * 3
        stops = [(0, (0, 0, z), color, 0, LINE), (4, (1, 0, z), color, 1, LINE), (22, (10, 0, z), color, 1, LINE),
                 (32, (10, 0, 6), color, 1, LINE), (43, (15, 0, 6), color, 1, LINE)]
        if color == "pink":
            stops += [(47, (15, 0, 6), "red", 1, "ease-out"), (55, (14, 7, 13), "red", 1, "ease-in"),
                      (63, (13, -2, 20), "red", 0, LINE), (100, (13, -2, 20), "red", 0, LINE)]
        else:
            stops += [(47, (17, 0, 6), "mint", 1, LINE), (72, (28, 0, 6), "mint", 1, LINE),
                      (76, (29.5, 0, 6), "mint", 0, LINE), (100, (29.5, 0, 6), "mint", 0, LINE)]
        s.add(box(0, 0, 0, 2, 2, 2), color, key=FRONT - 1,
              motion=s.motion(10, stops, delay=-2 * i, still=(3 + i, 0, z)))
    return s.render()


def hybrid(theme):
    """A loose vector cloud and a tidy keyword grid merge into one ranking."""
    s = Scene(760, 420, (100, 330), 23, theme, "A scattered cloud and an ordered grid merge into one ranked chart")
    rng = random.Random(4)
    cloud = []
    while len(cloud) < 40:
        p = tuple(rng.gauss(m, d) for m, d in ((4, 2.4), (6, 2.4), (3, 2)))
        if all(math.dist(p, q) > 1.25 for q in cloud) and p[1] > 1 and p[0] > -1:
            cloud.append(p)
    grid = [(14 + 1.5 * c, 1 + 1.6 * r, 2) for r in range(5) for c in range(8)]
    bars = [(b * 2.5 + 1, y, 3) for b, h in enumerate((14, 13, 11, 10, 9, 8, 6, 5, 4)) for y in range(h)]
    before = [(p, "blue") for p in cloud] + [(p, "gold") for p in grid]
    rng.shuffle(before)
    s.body.append(s.tile(0, 2.4, 25, 2.2, "track"))
    for i, ((p, color), q) in enumerate(zip(before, sorted(bars, key=depth))):
        lift = (p[0] / 2 + q[0] / 2, 9 + rng.random() * 3, 3)
        stops = [(0, p, None, 1, SOFT), (22, p, None, 1, "ease-in"), (31, lift, None, 1, "ease-out"), (42, q, None, 1, LINE),
                 (82, q, None, 1, SOFT), (97, p, None, 1, LINE), (100, p, None, 1, LINE)]
        s.add([(0, 0, 0)], color, key=i, motion=s.motion(11, stops, delay=round(q[0] / 40, 2), still=q))
    return s.render()


def memongo(theme):
    """Conversations rain into the store, and one recalled memory comes back out."""
    s = Scene(760, 420, (235, 268), 17.5, theme, "Blocks fall into a database and one comes back out")
    cells = [(x + 7, y + level * 4, z + 7) for level in range(3) for y in range(3) for x in range(-7, 8) for z in range(-7, 8)
             if math.hypot(x, z) <= 7.3]
    s.add(visible(cells), "bone")
    rng = random.Random(2)
    for i in range(12):
        a, r = rng.random() * math.tau, 4.6 * math.sqrt(rng.random())
        x, z = 7 + r * math.cos(a), 7 + r * math.sin(a)
        stops = [(0, (x, 18, z), None, 0, "ease-in"), (12, (x, 17, z), None, 1, "ease-in"), (50, (x, 11, z), None, 1, "ease-out"),
                 (60, (x, 10.2, z), None, 0, LINE), (100, (x, 10.2, z), None, 0, LINE)]
        s.add([(0, 0, 0)], ("blue", "gold", "pink")[i % 3], key=500 + z,
              motion=s.motion(4.8, stops, delay=round(-0.4 * i, 2), still=(x, 12 + i % 4, z)))
    out = [(0, (6, 4, 13), None, 0, LINE), (6, (6, 4, 14), None, 1, SOFT), (40, (15, 4, 20), None, 1, SOFT),
           (62, (15, 4, 20), None, 1, "ease-in"), (74, (24, 4, 20), None, 0, LINE), (100, (24, 4, 20), None, 0, LINE)]
    s.add(box(0, 0, 0, 2, 2, 2), "mint", key=FRONT, motion=s.motion(4.8, out, still=(15, 4, 20)))
    return s.render()


def jevmory(theme):
    """A memory file is read line by line: quoted facts stay, stale and wrong ones are pulled."""
    s = Scene(760, 420, (70, 345), 25, theme, "Lines of blocks are checked one by one, and three are pulled out")
    lines = [([4, 6, 3, 5], True), ([7, 3, 6], False), ([3, 8, 4], False), ([5, 5, 5, 3], True), ([6, 4, 7], False)]
    for row, (words, keep) in enumerate(lines):
        cells, x, y = [], 0, (4 - row) * 2.6
        for word in words:
            cells += [(x + i, y, 3) for i in range(word)]
            x += word + 1
        t = 6 + row * 11
        verdict = "mint" if keep else "red"
        stops = [(0, (0, 0, 0), "slate", 1, LINE), (t, (0, 0, 0), "slate", 1, SOFT), (t + 3, (0, 0, 1.5), verdict, 1, SOFT),
                 (t + 6, (0, 0, 0), verdict, 1, LINE)]
        if keep:
            stops += [(92, (0, 0, 0), verdict, 1, LINE), (97, (0, 0, 0), "slate", 1, LINE)]
        else:
            stops += [(t + 9, (0, 0, 0), verdict, 1, "ease-in"), (t + 17, (9, 0, 0), verdict, 0, LINE),
                      (91, (-5, 0, 0), "slate", 0, "ease-out"), (97, (0, 0, 0), "slate", 1, LINE)]
        stops.append((100, (0, 0, 0), "slate", 1, LINE))
        s.add(cells, verdict, key=-row, motion=s.motion(12, stops))
    return s.render()


def hyperadar(theme):
    """A pulse sweeps a noisy field, and only the real signals stay lit."""
    s = Scene(760, 420, (45, 275), 25, theme, "A pulse crosses a field of blocks and lights the real signals")
    peaks = {(5, 9): 4, (9, 3): 6, (14, 7): 5, (18, 2): 3, (20, 9): 6}
    c = s.colors
    s.css.append(f"@keyframes w{{0%,16%,100%{{transform:translate(0,0);color:{c['slate']}}}"
                 f"7%{{transform:translate({s.delta((0, 1.5, 0))});color:{c['blue']}}}}}"
                 f"@keyframes q{{0%,60%,100%{{color:{c['gold']}}}7%{{color:{c['red']}}}}}"
                 ".w{animation:w 5s infinite}.q{animation:q 5s infinite}")
    for x in range(24):
        for z in range(12):
            delay = f' style="animation-delay:{math.hypot(x - 12, z - 6) * 0.17:.2f}s"'
            if (x, z) in peaks:
                for y in range(peaks[x, z]):
                    s.items.append((depth((x, y, z)), s.block((x, y, z), "gold", ' class="q"' + delay)))
            else:
                s.items.append((depth((x, 0, z)), s.block((x, 0, z), "slate", ' class="w"' + delay)))
    return s.render()


DIORAMAS = {"cc10x": cc10x, "mifal": mifal, "Memongo": memongo, "jevmory": jevmory, "Hybrid-Search-RAG": hybrid, "hyperadar": hyperadar}
