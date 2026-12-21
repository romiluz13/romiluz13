"""Animated 3D blocks as plain SVG: a fixed orthographic camera, so moving a block is only a translate."""
import json
import math
from pathlib import Path

YAW, PITCH = math.radians(21), math.radians(29)
CY, SY, CP, SP = math.cos(YAW), math.sin(YAW), math.cos(PITCH), math.sin(PITCH)
BLOCK = 0.95
GLYPHS = json.loads((Path(__file__).parent / "glyphs.json").read_text())

THEMES = {
    "dark": {"ink": "#f0f3f6", "soft": "#9ba7b4", "slate": "#465062", "bone": "#c9c8dc", "floor": "#1d2430", "track": "#2b3444",
             "blue": "#4a6bff", "mint": "#2fce9f", "gold": "#ffb52e", "red": "#ff5c40", "pink": "#ff8cc6"},
    "light": {"ink": "#1f2328", "soft": "#59636e", "slate": "#a9b2c1", "bone": "#c3c1d8", "floor": "#e9ecf1", "track": "#dde2ea",
              "blue": "#3f5ff5", "mint": "#1fbd8f", "gold": "#ffb01f", "red": "#fb5236", "pink": "#fb7dbb"},
}


def project(p):
    x, y, z = p
    return x * CY + z * SY, (z * CY - x * SY) * SP - y * CP


def depth(p):
    x, y, z = p
    return (z * CY - x * SY) * CP + y * SP


def visible(cells):
    """Drop blocks fully hidden behind neighbours above, in front and to the left."""
    cells = set(cells)
    return [c for c in cells
            if not {(c[0], c[1] + 1, c[2]), (c[0], c[1], c[2] + 1), (c[0] - 1, c[1], c[2])} <= cells]


def polygon(points):
    return "M" + "L".join(f"{round(x, 1):g} {round(y, 1):g}" for x, y in points) + "z"


def text_width(text, size, weight):
    return sum(GLYPHS[weight][c][0] for c in text) * size / 1000


def text(string, x, y, size, weight, fill):
    pen, parts = 0, []
    for char in string:
        advance, path = GLYPHS[weight][char]
        if path:
            parts.append(f'<path transform="translate({pen})" d="{path}"/>')
        pen += advance
    return f'<g fill="{fill}" transform="translate({x} {y}) scale({size / 1000:g})">{"".join(parts)}</g>'


class Scene:
    def __init__(self, width, height, origin, unit, theme, title):
        self.width, self.height, self.origin, self.unit = width, height, origin, unit
        self.colors, self.title = THEMES[theme], title
        self.css, self.body, self.items, self.count = [], [], [], 0

    def at(self, p):
        x, y = project(p)
        return self.origin[0] + x * self.unit, self.origin[1] + y * self.unit

    def delta(self, p):
        x, y = project(p)
        return f"{x * self.unit:.1f}px,{y * self.unit:.1f}px"

    def name(self, prefix):
        self.count += 1
        return f"{prefix}{self.count}"

    def tile(self, x, z, w, d, color, y=0):
        corners = [(x, y, z), (x + w, y, z), (x + w, y, z + d), (x, y, z + d)]
        return f'<path fill="{self.colors.get(color, color)}" d="{polygon(self.at(c) for c in corners)}"/>'

    def block(self, p, color=None, extra=""):
        x, y = self.at(p)
        fill = f' color="{self.colors[color]}"' if color else ""
        return f'<use href="#b" x="{x:.1f}" y="{y:.1f}"{fill}{extra}/>'

    def add(self, cells, color, key=None, motion=None):
        """Static blocks sort by depth one by one; a moving group is drawn as a unit at depth `key`."""
        if motion is None:
            self.items += [(depth(c) if key is None else key, self.block(c, color)) for c in cells]
            return
        inner = "".join(self.block(c) for c in sorted(cells, key=depth))
        self.items.append((key, f'<g class="{motion}" color="{self.colors[color]}">{inner}</g>'))

    def motion(self, seconds, stops, delay=0, still=None):
        """stops: (percent, (dx, dy, dz), color or None, opacity, easing). Returns a class name."""
        name = self.name("m")
        frames = []
        for percent, move, color, opacity, ease in stops:
            tint = f"color:{self.colors[color]};" if color else ""
            frames.append(f"{percent:g}%{{transform:translate({self.delta(move)});{tint}opacity:{opacity};"
                          f"animation-timing-function:{ease}}}")
        rest = f"transform:translate({self.delta(still)});" if still else ""
        self.css.append(f"@keyframes {name}{{{''.join(frames)}}}"
                        f".{name}{{{rest}animation:{name} {seconds}s {delay:g}s infinite backwards}}")
        return name

    def render(self):
        e = BLOCK
        unit = lambda *points: polygon((project(p)[0] * self.unit, project(p)[1] * self.unit) for p in points)
        top = unit((0, e, 0), (e, e, 0), (e, e, e), (0, e, e))
        left = unit((0, 0, 0), (0, e, 0), (0, e, e), (0, 0, e))
        whole = unit((0, 0, 0), (0, e, 0), (e, e, 0), (e, e, e), (e, 0, e), (0, 0, e))
        cells = "".join(svg for _, svg in sorted(self.items, key=lambda item: item[0]))
        still = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" role="img">'
                f"<title>{self.title}</title><style>{''.join(self.css)}{still}</style>"
                f'<defs><g id="b"><path fill="currentColor" d="{whole}"/><path fill="#fff" fill-opacity=".4" d="{top}"/>'
                f'<path fill="#0a1033" fill-opacity=".34" d="{left}"/></g></defs>'
                f"{''.join(self.body)}{cells}</svg>\n")
