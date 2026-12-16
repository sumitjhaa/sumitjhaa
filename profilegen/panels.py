"""Profile sections. Every panel implements render(t, x, w) -> (height, markup): it draws itself in the
content box from x to x + w, starting at y = 0. Layout panels (Row, Stack, Page) arrange other panels,
so any section can sit full width, in a column, or beside another one."""
import math
from datetime import date

from .config import PALETTES
from .svg import (DRAW, LABEL, animate, bar, document, fit, glyph, icon, icon_width, label, nudge, rect,
                  squiggle, text, width, wrap)

W, PAD, GAP = 1200, 28, 24  # image width, side inset of all content, vertical gap between sections
TOP = 48                    # baseline of each section's label


class Panel:
    def render(self, t, x, w):
        raise NotImplementedError


# ---------- layout ----------

class Row(Panel):
    """Children side by side; `weights` sets their widths (more weights than children leaves empty slots)."""

    def __init__(self, *children, weights=None, gutter=64):
        self.children, self.gutter = children, gutter
        self.weights = weights or [1] * len(children)

    def render(self, t, x, w):
        span = w - self.gutter * (len(self.weights) - 1)
        widths = [span * k / sum(self.weights) for k in self.weights]
        parts, h = [], 0
        for i, child in enumerate(self.children):
            ch, body = child.render(t, x + sum(widths[:i]) + i * self.gutter, widths[i])
            parts.append(body)
            h = max(h, ch)
        return h, "".join(parts)


class Stack(Panel):
    """Children one under another; divider=True draws a faint hand-drawn squiggle in each gap."""

    def __init__(self, *children, gap=GAP, divider=False):
        self.children, self.gap, self.divider = children, gap, divider

    def render(self, t, x, w):
        parts, y = [], 0
        for k, child in enumerate(self.children):
            h, body = child.render(t, x, w)
            parts.append(f'<g transform="translate(0 {y:g})">{body}</g>')
            if self.divider and k < len(self.children) - 1:
                parts.append(squiggle(x, y + h + self.gap / 2, w, t.muted, amp=1.6, period=16, stroke=1.2, opacity=0.4))
            y += h + self.gap
        return max(0, y - self.gap), "".join(parts)


class Page(Stack):
    """A full-width image of stacked panels, optionally over a backdrop(t, h) drawn behind the content and with
    a `corner` panel pinned to the bottom-right of the whole image, outside the flow (like position: absolute)."""

    def __init__(self, *children, backdrop=None, corner=None, gap=GAP, divider=False):
        super().__init__(*children, gap=gap, divider=divider)
        self.backdrop, self.corner = backdrop, corner

    def svg(self, t):
        h, body = self.render(t, PAD, W - 2 * PAD)
        if self.corner:
            cw = self.corner.width
            ch, mark = self.corner.render(t, W - PAD - cw, cw)
            h = max(h, ch)
            body += f'<g transform="translate(0 {h - ch:g})">{mark}</g>'
        return document(W, h, sketch_defs(t) + (self.backdrop(t, h) if self.backdrop else "") + body)


def black_hole(t, h):
    """Ink-brush black hole (lensed arc over a streaky disc, smaller arc beneath), halftone dots drifting
    through the ink, on a faint dot grid. Drawn at low strength so the name on top stays readable."""
    stroke, shine, alpha = t.hole
    cx, cy, R, r = W * 0.5, h * 0.48, 180, 124     # horizon line, upper arc outer/inner radius
    lo, R2, r2 = cy + 34, 150, 104                   # lower arc centre and radii
    arc_up = (f"M{cx - R:g},{cy:g} A{R},{R} 0 0 1 {cx + R:g},{cy:g} L{cx + r:g},{cy:g} "
              f"A{r},{r} 0 0 0 {cx - r:g},{cy:g} Z")
    # flares where the arc meets the disc: smooth humps from far out up onto the arc's outer edge
    skirts = "".join(f"M{cx + s * (R + 120):g},{cy:g} C{cx + s * (R + 40):g},{cy - 2:g} {cx + s * (R + 8):g},{cy - 18:g} "
                     f"{cx + s * (R - 6):g},{cy - 64:g} L{cx + s * (R - 30):g},{cy:g} Z " for s in (-1, 1))
    disc = (f"M{cx - 560:g},{cy:g} Q{cx:g},{cy - 16:g} {cx + 540:g},{cy - 2:g} Q{cx:g},{cy + 18:g} {cx - 560:g},{cy:g} Z "
            # loose streaks above and below the disc, like dry brush
            f"M{cx - 470:g},{cy - 14:g} Q{cx - 330:g},{cy - 20:g} {cx - 190:g},{cy - 13:g} Q{cx - 330:g},{cy - 10:g} {cx - 470:g},{cy - 14:g} Z "
            f"M{cx + 220:g},{cy - 12:g} Q{cx + 360:g},{cy - 18:g} {cx + 500:g},{cy - 10:g} Q{cx + 360:g},{cy - 8:g} {cx + 220:g},{cy - 12:g} Z "
            f"M{cx - 380:g},{cy + 13:g} Q{cx - 250:g},{cy + 18:g} {cx - 120:g},{cy + 12:g} Q{cx - 250:g},{cy + 9:g} {cx - 380:g},{cy + 13:g} Z")
    arc_lo = (f"M{cx - R2:g},{lo:g} A{R2},{R2} 0 0 0 {cx + R2:g},{lo:g} L{cx + r2:g},{lo:g} "
              f"A{r2},{r2} 0 0 1 {cx - r2:g},{lo:g} Z")
    parts = (arc_up, skirts, disc, arc_lo)  # separate paths: overlapping parts wind differently and would cut holes

    def arc(radius, a0, a1, y0, width):  # thin highlight arc between angles (degrees, 0 = east, clockwise)
        p0 = (cx + radius * math.cos(math.radians(a0)), y0 + radius * math.sin(math.radians(a0)))
        p1 = (cx + radius * math.cos(math.radians(a1)), y0 + radius * math.sin(math.radians(a1)))
        return (f'<path d="M{p0[0]:.1f},{p0[1]:.1f} A{radius},{radius} 0 0 {int(a1 > a0)} {p1[0]:.1f},{p1[1]:.1f}" '
                f'fill="none" stroke="{shine}" stroke-width="{width}" stroke-linecap="round"/>')

    shines = (arc((R + r) / 2 + 14, 205, 250, cy, 4) + arc((R + r) / 2 + 8, 290, 330, cy, 3)
              + arc((R2 + r2) / 2 + 10, 115, 150, lo, 3) + arc((R2 + r2) / 2 - 6, 40, 70, lo, 2.5))
    rings = (f'<path d="M{cx - r + 14:g},{cy:g} A{r - 14},{r - 14} 0 0 1 {cx + r - 14:g},{cy:g}" fill="none" '
             f'stroke="{stroke}" stroke-width="3"/>'
             f'<path d="M{cx - r2 + 16:g},{lo + 6:g} A{r2 - 16},{r2 - 16} 0 0 0 {cx + r2 - 16:g},{lo + 6:g}" fill="none" '
             f'stroke="{stroke}" stroke-width="2.5"/>')
    # dust specks orbiting the disc (negative begin spreads them around their orbits from the start)
    specks = "".join(
        f'<circle r="{sr}" fill="{shine}" opacity="0.85"><animateMotion dur="{dur}s" begin="-{dur * ph:g}s" '
        f'repeatCount="indefinite" path="M{cx - rx:g},{cy:g} a{rx},{ry} 0 1 0 {2 * rx},0 a{rx},{ry} 0 1 0 {-2 * rx},0"/></circle>'
        for sr, rx, ry, dur, ph in ((3, 240, 30, 18, 0.1), (2.2, 300, 42, 26, 0.55), (2.6, 370, 54, 34, 0.8)))
    return (f'<defs><filter id="brush" x="-5%" y="-10%" width="110%" height="120%">'
            f'<feTurbulence type="fractalNoise" baseFrequency="0.018 0.06" numOctaves="2" seed="3"/>'
            f'<feDisplacementMap in="SourceGraphic" scale="9"/></filter>'
            f'<pattern id="halftone" width="9" height="9" patternUnits="userSpaceOnUse">'
            f'<circle cx="2" cy="2" r="1.2" fill="{shine}"/>'
            f'<animateTransform attributeName="patternTransform" type="translate" from="0 0" to="9 9" dur="6s" repeatCount="indefinite"/></pattern>'
            f'<pattern id="grid" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="{t.muted}"/></pattern>'
            f'<radialGradient id="gridfade" cx="0.5" cy="0.5" r="0.5"><stop offset="0.5" stop-color="#fff"/>'
            f'<stop offset="1" stop-color="#000"/></radialGradient>'
            f'<mask id="gridmask"><rect width="{W}" height="{h}" fill="url(#gridfade)"/></mask></defs>'
            f'<rect width="{W}" height="{h}" fill="url(#grid)" opacity="0.35" mask="url(#gridmask)"/>'
            f'<g opacity="{alpha}"><g filter="url(#brush)">'
            + "".join(f'<path d="{d}" fill="{stroke}"/><path d="{d}" fill="url(#halftone)" opacity="0.55"/>' for d in parts)
            + f'{rings}</g>{shines}</g>' + specks)


# ---------- shared pieces ----------

def sketch_defs(t):
    """Defs for hand-drawn keys: a wobble filter for pen lines and a diagonal hatch for the shaded sides."""
    return (f'<defs><filter id="sketch" x="-5%" y="-20%" width="110%" height="140%">'
            f'<feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="7"/>'
            f'<feDisplacementMap in="SourceGraphic" scale="3.5"/></filter>'
            f'<pattern id="hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<rect width="2" height="5" fill="{t.ink}"/></pattern>'  # dense: the side in shadow
            f'<pattern id="hatch2" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">'
            f'<rect width="1.2" height="7" fill="{t.ink}"/></pattern>'  # light: the side facing the light
            f'<filter id="soft" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="5"/></filter></defs>')


def cube(x, y, w, h, t, depth=12):
    """Hand-drawn 3D key lit from the top left: sketchy outlined face extruded down-right, the right side
    densely hatched (shadow), the bottom lightly cross-hatched, and a soft shadow on the ground.
    Needs sketch_defs() in the same document and `depth` + 4 of room right of and below the face."""
    r, b, d = x + w, y + h, depth
    pen = f'stroke="{t.ink}" stroke-width="2" stroke-linejoin="round"'
    mask = f"under{x:.0f}_{y:.0f}"  # the shadow must not show through the transparent face
    return (f'<mask id="{mask}"><rect x="{x - 40:g}" y="{y - 40:g}" width="{w + 80:g}" height="{h + 80:g}" fill="#fff"/>'
            f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="#000"/></mask>'
            f'<rect x="{x + d * 0.8:g}" y="{y + d * 1.2:g}" width="{w:g}" height="{h:g}" fill="{t.ink}" '
            f'opacity="{0.35 if t.dark else 0.18}" filter="url(#soft)" mask="url(#{mask})"/>'
            f'<g filter="url(#sketch)">'
            f'<polygon points="{r:g},{y:g} {r + d:g},{y + d:g} {r + d:g},{b + d:g} {r:g},{b:g}" fill="url(#hatch)" {pen}/>'
            f'<polygon points="{x:g},{b:g} {r:g},{b:g} {r + d:g},{b + d:g} {x + d:g},{b + d:g}" fill="url(#hatch2)" {pen}/>'
            # edge where the two sides meet
            f'<line x1="{r:g}" y1="{b:g}" x2="{r + d:g}" y2="{b + d:g}" {pen}/>'
            f'<rect x="{x + 1.5:g}" y="{y + 1.5:g}" width="{w - 3:g}" height="{h - 3:g}" fill="none" '
            f'stroke="{t.ink}" stroke-width="3" stroke-linejoin="round"/>'
            # second, slightly offset pass: pens rarely retrace a line exactly
            f'<rect x="{x + 2.5:g}" y="{y + 0.8:g}" width="{w - 4:g}" height="{h - 2.2:g}" fill="none" '
            f'stroke="{t.ink}" stroke-width="1" stroke-opacity="0.6"/></g>')


def slot(i, n, gap):
    """Linked images sit n to a row at 1/n of the width each, with no space between them. Lay out n boxes
    over the whole row (inset PAD, `gap` apart) and return box i's (x, width) inside its own cell."""
    cell = W / n
    bw = (W - 2 * PAD - (n - 1) * gap) / n
    bx = PAD + i * (bw + gap) - i * cell
    assert 0 <= bx and bx + bw <= cell, "gap too small for PAD: a box would cross into the next cell"
    return bx, bw


def headline(x, y, word, size, caption, t):
    """Big word with a muted caption under it."""
    return text(x, y, word, size, t.ink, 800, track=-0.04) + text(x, y + 34, caption, 20, t.muted)


def doodle(cx, cy, rx, ry, color, tilt=-5):
    """Hand-drawn ring around something (needs sketch_defs in the document)."""
    return (f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{color}" '
            f'stroke-width="2.2" filter="url(#sketch)" transform="rotate({tilt} {cx:.1f} {cy:.1f})" pathLength="1" '
            f'stroke-dasharray="1">{DRAW.format(dur=5, begin=1)}</ellipse>')


def level(n, peak):
    """0 for nothing, else 1-4 on a log scale so one huge month doesn't flatten the rest."""
    return 0 if not n else max(1, min(4, math.ceil(4 * math.log1p(n) / math.log1p(peak))))


# ---------- sections ----------

class Hero(Panel):
    def __init__(self, name, roles, user):
        self.name, self.roles, self.user = name, roles, user

    def render(self, t, x, w):
        r, big = x + w, 160
        last = self.name[-1]
        b = [label(x, 64, "Profile", t), label(r, 64, f"GitHub / {self.user}", t, "end"),
             text(x - 6, 220, self.name[0], big, t.ink, 800, track=-0.045),
             text(x - 6, 360, last, big, t.ink, 800, track=-0.045),
             self._dot(x + width(last, big, 800) - 0.045 * big * len(last), 330, t)]
        for i, role in enumerate(self.roles):  # right-aligned; the last baseline is level with the name's
            last_role = i == len(self.roles) - 1
            b.append(text(r - 20 if last_role else r, 360 - (len(self.roles) - 1 - i) * 56, role, 30,
                          t.accent if last_role else t.ink, anchor="end"))
        b.append(f'<rect x="{r - 12:g}" y="335" width="12" height="30" fill="{t.red}">'
                 f'<animate attributeName="opacity" values="1;0" dur="1.1s" calcMode="discrete" repeatCount="indefinite"/></rect>')
        return 410, "".join(b)


    @staticmethod
    def _dot(sx, sy, t):
        """The full stop after the name: an accent square that tips over every few seconds."""
        c = f"{sx + 15:g} {sy + 15:g}"
        return (f'<g>{rect(sx, sy, 30, 30, t.red)}<animateTransform attributeName="transform" type="rotate" '
                f'values="0 {c};0 {c};90 {c};90 {c}" keyTimes="0;0.75;0.9;1" dur="4s" repeatCount="indefinite"/></g>')


class Card(Panel):
    """A project: name, description, tech icons, last update."""

    H, INSET, DEPTH = 284, 24, 7  # image height; content inset inside the key; key depth

    def __init__(self, name, description, icons, updated, url, sticker=None):
        self.name, self.description, self.icons, self.updated, self.url = name, description, icons, updated, url
        self.sticker = sticker  # short word on a tilted tag, e.g. "NEW"

    def render(self, t, x, w):
        r, by = x + w, 222
        b = [label(x, TOP, "Project", t), nudge(glyph("arrow", r - 24, TOP - 20, 24, t.accent)),
             text(x, 98, fit(self.name, 34, w - 40, 800), 34, t.ink, 800, track=-0.02)]
        b += [text(x, 138 + k * 28, line, 20, t.muted)
              for k, line in enumerate(wrap(self.description or "No description yet.", 20, w))]
        stamp = f"UPDATED {self.updated:%b %Y}".upper()
        date_w = width(stamp, LABEL) + 40
        cx = x
        for name in self.icons:
            if cx + icon_width(name, 28) > r - date_w:
                break
            b.append(icon(name, cx, by - 24, 28, t))
            cx += icon_width(name, 28) + 12
        b.append(text(r, by, stamp, LABEL, t.muted, anchor="end", track=0.1))
        if self.sticker:
            sw, sx = width(self.sticker, 14, 800) + 20, x + 110
            b.append(f'<g transform="rotate(-6 {sx:g} {TOP - 6})">{rect(sx, TOP - 20, sw, 26, t.red)}'
                     f'{text(sx + sw / 2, TOP - 2, self.sticker, 14, "#FFFFFF", 800, "middle", track=0.08)}</g>')
        return self.H, "".join(b)

    def image(self, t, i, per_row=2):
        """Card i of a row, as its own image so the README can link it to the repo: content inside a 3D key."""
        x, w = slot(i % per_row, per_row, GAP)
        key = cube(x, 4, w - self.DEPTH - 4, self.H - 12 - self.DEPTH, t, self.DEPTH)
        content = self.render(t, x + self.INSET, w - self.DEPTH - 4 - 2 * self.INSET)[1]
        return document(W / per_row, self.H, sketch_defs(t) + key + content)


# Items in a key-value row: icons (strings), or these.
class Swatch:
    """A colour theme drawn as four stripes of its palette."""

    def __init__(self, palette):
        self.palette = palette

    def width(self):
        return 28

    def draw(self, x, y, t):
        return "".join(rect(x + k * 7, y - 21, 7, 28, c) for k, c in enumerate(PALETTES[self.palette]))


class Badge:
    """Small icon followed by bold text."""

    def __init__(self, icon_name, value):
        self.icon, self.value = icon_name, value

    def width(self):
        return 26 + width(self.value, 18, 800)

    def draw(self, x, y, t):
        return glyph(self.icon, x, y - 17, 20, t.brand(self.icon)) + text(x + 26, y, self.value, 18, t.ink, 800)


class Logo:
    def __init__(self, name):
        self.name = name

    def width(self):
        return icon_width(self.name, 28)

    def draw(self, x, y, t):
        return icon(self.name, x, y - 21, 28, t)


# Blocks stacked inside a details column: draw(t, x, w, y) -> (markup, next y)
class Heading:
    def __init__(self, title):
        self.title = title

    def draw(self, t, x, w, y):
        return label(x, y + 18, self.title, t), y + 58


class KeyValues:
    """Muted label on the left, items pushed right, hairline under each row."""

    def __init__(self, rows, ring_first=False):
        self.rows = [(k, [Logo(i) if isinstance(i, str) else i for i in items]) for k, items in rows]
        self.ring_first = ring_first  # hand-drawn ring around the very first item (the main one)

    def draw(self, t, x, w, y):
        b = []
        for r, (key, items) in enumerate(self.rows):
            cx = x + w - sum(i.width() for i in items) - 10 * (len(items) - 1)
            b.append(text(x, y, key, 17, t.muted))
            if self.ring_first and r == 0 and items:
                b.append(doodle(cx + items[0].width() / 2, y - 7, items[0].width() / 2 + 9, 21, t.red))
            for it in items:
                b.append(it.draw(cx, y, t))
                cx += it.width() + 10
            b.append(rect(x, y + 14, w, 1, t.track))
            y += 42
        return "".join(b), y + 6


class NumberedList:
    def __init__(self, items):
        self.items = items

    def draw(self, t, x, w, y):
        b = []
        y += 10
        for i, s in enumerate(self.items, 1):
            b += [text(x, y, f"{i:02d}", 17, t.accent, 800), text(x + 40, y, s, 21, t.ink)]
            y += 37
        return "".join(b), y + 6


class Stats:
    """(icon, label, value) rows, value right-aligned; looser than key-value rows to balance column heights."""

    def __init__(self, rows):
        self.rows = rows

    def draw(self, t, x, w, y):
        b = []
        for name, key, value in self.rows:
            mark = glyph(name, x, y - 17, 20, t.brand(name))
            if name == "fire":
                mark = (f'<g>{mark}<animate attributeName="opacity" values="1;.55;.9;.65;1" dur="1.3s" '
                        f'repeatCount="indefinite"/></g>')
            b += [mark, text(x + 30, y, key, 19, t.ink),
                  text(x + w, y, value, 19, t.ink, 800, "end"), rect(x, y + 16, w, 1, t.track)]
            y += 52
        return "".join(b), y + 6


class Column(Panel):
    def __init__(self, title, *blocks):
        self.title, self.blocks = title, blocks

    def render(self, t, x, w):
        b, y = [label(x, TOP, self.title, t)], TOP + 46
        for block in self.blocks:
            markup, y = block.draw(t, x, w, y)
            b.append(markup)
        return y + 24, "".join(b)


class Figures(Panel):
    """Big numbers in equal columns: [(value, caption)] or [(value, caption, trend)], the first in accent.
    Numbers rise in once on load; a trend like "+1,653 vs 2025" sits under its caption, up in accent."""

    def __init__(self, title, items):
        self.title, self.items = title, items

    def render(self, t, x, w):
        cw = w / len(self.items)
        b = [label(x, TOP, self.title, t)]
        for k, (v, cap, *trend) in enumerate(self.items):
            fx = x + k * cw
            # no hidden base state: a viewer that skips animation still shows the number
            d = round(k * 0.12 / (0.6 + k * 0.12), 3)
            b += [f'<g>{text(fx, 140, v, 72, t.accent if k == 0 else t.ink, 800, track=-0.04)}'
                  f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;{d:g};1" dur="{0.6 + k * 0.12:g}s"/>'
                  f'<animateTransform attributeName="transform" type="translate" values="0 18;0 18;0 0" '
                  f'keyTimes="0;{d:g};1" dur="{0.6 + k * 0.12:g}s"/></g>',
                  text(fx, 176, cap, 18, t.muted)]
            if trend and trend[0]:
                up = not trend[0].startswith("-")
                tx, ty = fx, 192
                tri = (f"{tx},{ty + 10} {tx + 6},{ty} {tx + 12},{ty + 10}" if up else
                       f"{tx},{ty} {tx + 6},{ty + 10} {tx + 12},{ty}")
                b += [f'<polygon points="{tri}" fill="{t.accent if up else t.muted}"/>',
                      text(tx + 18, ty + 10, trend[0], 15, t.accent if up else t.muted, 800)]
        return 226, "".join(b)


class MonthGrid(Panel):
    """Contributions per month, one row per year since `created`, with year totals and a legend."""
    ALPHA = [0, 0.32, 0.52, 0.76, 1]

    def __init__(self, counts, created, today):
        self.counts, self.created, self.today = counts, created, today

    @staticmethod
    def _empty(x, y, w, h, t):
        """A month with no contributions: pencil-hatched cell with a thin outline (style of the 3D keys)."""
        return (rect(x, y, w, h, "url(#nilhatch)") +
                rect(x + 0.75, y + 0.75, w - 1.5, h - 1.5, "none", f' stroke="{t.muted}" stroke-opacity="0.45" stroke-width="1.5"'))

    @staticmethod
    def _outside(x, y, w, h, t):
        """A month outside the account's life (before it existed or still ahead): dashed outline only."""
        return rect(x + 0.75, y + 0.75, w - 1.5, h - 1.5, "none",
                    f' stroke="{t.muted}" stroke-opacity="0.3" stroke-width="1.5" stroke-dasharray="4 4"')

    def render(self, t, x, w):
        years = range(self.created.year, self.today.year + 1)
        label_w, total_w, gap, ch = 84, 104, 8, 62
        cw = (w - label_w - total_w - 12 * gap) / 12
        top, r = TOP + 62, x + w
        peak = max(self.counts.values(), default=0) or 1
        best = max(self.counts, key=self.counts.get) if any(self.counts.values()) else None
        b = [f'<defs><pattern id="nilhatch" width="7" height="7" patternUnits="userSpaceOnUse" '
             f'patternTransform="rotate(45)"><rect width="1.4" height="7" fill="{t.muted}" fill-opacity="0.35"/></pattern></defs>',
             label(x, TOP, "Contributions by month", t),
             label(r, TOP, f"{sum(self.counts.values()):,} since {self.created.year}", t, "end"),
             text(r, top - 18, "TOTAL", LABEL, t.muted, anchor="end", track=0.1)]
        col = lambda m: x + label_w + (m - 1) * (cw + gap)
        b += [text(col(m) + cw / 2, top - 18, date(2024, m, 1).strftime("%b").upper(), LABEL, t.muted,
                   anchor="middle", track=0.1) for m in range(1, 13)]
        for row, year in enumerate(years):
            yy = top + row * (ch + gap)
            b += [text(x, yy + ch / 2 + 8, str(year), 22, t.ink, 800),
                  text(r, yy + ch / 2 + 8, f"{sum(self.counts.get((year, m), 0) for m in range(1, 13)):,}", 22, t.ink,
                       800, "end")]
            for m in range(1, 13):
                if not (self.created.year, self.created.month) <= (year, m) <= (self.today.year, self.today.month):
                    b.append(self._outside(col(m), yy, cw, ch, t))
                    continue
                n = self.counts.get((year, m), 0)
                lv = level(n, peak)
                if lv:
                    b += [rect(col(m), yy, cw, ch, t.accent, f' fill-opacity="{self.ALPHA[lv]}"'),
                          text(col(m) + cw / 2, yy + ch / 2 + 8, f"{n:,}", 22 if n < 1000 else 19,
                               t.on_accent if lv >= 3 else t.ink, 800, "middle")]
                else:
                    b.append(self._empty(col(m), yy, cw, ch, t))
                if (year, m) == (self.today.year, self.today.month):
                    b.append(f'<g>{rect(col(m), yy + ch + 2, cw, 4, t.red)}<animate attributeName="opacity" '
                             f'values="1;0.25;1" dur="1.6s" repeatCount="indefinite"/></g>')
                if (year, m) == best:
                    b.append(doodle(col(m) + cw / 2, yy + ch / 2, cw / 2 + 9, ch / 2 + 9, t.red, tilt=-6))
        h = top + len(years) * (ch + gap) + 64
        ly, lx = h - 54, r - 5 * 22 - 52
        b.append(text(lx - 10, ly + 14, "LESS", 15, t.muted, anchor="end", track=0.1))
        b += [rect(lx + i * 22, ly, 16, 16, t.accent, f' fill-opacity="{self.ALPHA[i]}"') if i else
              self._empty(lx, ly, 16, 16, t) for i in range(5)]
        b.append(text(lx + 5 * 22 + 4, ly + 14, "MORE", 15, t.muted, track=0.1))
        if best:
            b += [doodle(x + 12, ly + 8, 11, 8, t.red),
                  text(x + 32, ly + 14, f"PEAK  {date(*best, 1):%b %Y}  {self.counts[best]:,}".upper(), 15, t.muted,
                       track=0.1)]
        return h, "".join(b)


class Languages(Panel):
    """Top languages by bytes, as animated bars."""

    def __init__(self, langs, limit=6):
        self.langs, self.limit = langs, limit

    def render(self, t, x, w):
        total = sum(self.langs.values()) or 1
        top = sorted(self.langs.items(), key=lambda kv: -kv[1])[:self.limit]
        b = [label(x, TOP, "Languages", t)]
        for i, (name, n) in enumerate(top):
            y = 128 + i * 60
            b += [text(x, y, name, 26, t.ink), text(x + w, y, f"{n / total:.0%}", 26, t.ink, 800, "end"),
                  bar(x, y + 12, w, n / top[0][1], t.accent if i == 0 else t.ink, t, i * 0.1)]
        return 128 + len(top) * 60, "".join(b)


class Weekdays(Panel):
    """Contributions per weekday over the last year, busiest named in large type."""

    def __init__(self, days):
        self.days = days

    def render(self, t, x, w):
        counts = [c for _, c in self.days]
        peak = max(counts) or 1
        base, max_h, gap = 432, 170, 12
        bw = (w - gap * 6) / 7
        b = [label(x, TOP, "By weekday · last year", t),
             headline(x, 172, self.days[counts.index(peak)][0], 104, "busiest day of the week", t)]
        for i, (day, c) in enumerate(self.days):
            bx, h = x + i * (bw + gap), max(3, round(max_h * c / peak))
            quiet = c < peak / 2  # quiet days drawn as hatched outlines, busy ones in solid ink
            fill = ("url(#hatch2)" if quiet else t.accent if c == peak and c else t.ink)
            stroke = f' stroke="{t.ink}" stroke-width="1.5"' if quiet else ""
            b += [f'<rect x="{bx:.1f}" y="{base - h}" width="{bw:.1f}" height="{h}" fill="{fill}"{stroke}>'
                  + animate("height", 0, h, i * 0.08) + animate("y", base, base - h, i * 0.08) + "</rect>",
                  f'<g>{text(bx + bw / 2, base - h - 10, str(c), 16, t.ink, 800, "middle")}'
                  + animate("opacity", 0, 1, i * 0.08) + "</g>",
                  text(bx + bw / 2, base + 30, day[:3].upper(), LABEL, t.muted, anchor="middle", track=0.1)]
        if peak and counts.count(peak) == 1:
            i = counts.index(peak)
            s = -1 if i >= 2 else 1  # note in the empty space left of the bar (right of it for Mon/Tue)
            edge, top = x + i * (bw + gap) + (0 if s < 0 else bw), base - max_h
            sx, sy, ex, ey = edge + s * 58, top + 26, edge + s * 6, top + 2
            c1, c2 = (sx - s * 2, top - 16), (ex + s * 30, top - 22)
            dx, dy = ex - c2[0], ey - c2[1]
            ang = math.atan2(dy, dx)
            head = " ".join(f"M{ex:.1f},{ey:.1f} l{-11 * math.cos(ang + k):.1f},{-11 * math.sin(ang + k):.1f}"
                            for k in (0.45, -0.45))
            pen = f'fill="none" stroke="{t.accent}" stroke-width="2.4" stroke-linecap="round"'
            b += [text(sx, sy + 24, "best day!", 17, t.accent, 800, "middle"),
                  f'<path d="M{sx:.1f},{sy:.1f} C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {ex:.1f},{ey:.1f}" {pen}/>',
                  f'<path d="{head}" {pen}/>']
        return base + 40, "".join(b)


class Activity(Panel):
    """Latest public actions: [(date, line)], each with a small icon picked from the line's verb."""
    ICONS = [("Pushed", "commit"), ("Created", "repo"), ("Starred", "star"), ("Forked", "fork"),
             ("Opened issue", "issue"), ("Released", "tag"), ("Open-sourced", "globe"), ("", "pr")]

    def __init__(self, events, limit=6):
        self.events = events[:limit]

    def render(self, t, x, w):
        b = [label(x, TOP, "Recent activity", t)]
        for k, (d, line) in enumerate(self.events):
            y = 112 + k * 58
            ic = next(name for verb, name in self.ICONS if line.startswith(verb))
            b += [text(x, y, f"{d:%d %b}".upper(), LABEL, t.muted, track=0.1),
                  glyph(ic, x + 88, y - 17, 20, t.accent),
                  text(x + 120, y, fit(line, 21, w - 120), 21, t.ink), rect(x, y + 20, w, 1.5, t.track)]
        return 112 + len(self.events) * 58, "".join(b)


class DayParts(Panel):
    """Commits by local time of day: [(part, range, count)]."""

    def __init__(self, parts):
        self.parts = parts

    def render(self, t, x, w):
        total = sum(c for *_, c in self.parts) or 1
        best = max(self.parts, key=lambda p: p[2])
        b = [label(x, TOP, "When I code", t),
             headline(x, 142, best[0], 80, f"most commits · {best[2] * 100 // total}% of the last {total}", t)]
        sky = {"Night": "moon", "Evening": "sunset"}.get(best[0], "sun")
        ix = x + width(best[0], 80, 800) - 0.04 * 80 * len(best[0]) + 20
        b.append(f'<g>{glyph(sky, ix, 84, 52, t.red)}<animateTransform attributeName="transform" type="rotate" '
                 f'values="-8 {ix + 26:g} 136;8 {ix + 26:g} 136;-8 {ix + 26:g} 136" dur="4s" repeatCount="indefinite"/></g>')
        for k, (name, rng, c) in enumerate(self.parts):
            y = 242 + k * 56
            b += [text(x, y, name, 22, t.ink), text(x + 150, y, rng, 18, t.muted),
                  text(x + w, y, f"{c * 100 // total}%", 22, t.ink, 800, "end"),
                  bar(x, y + 12, w, c / total, t.accent if name == best[0] else t.ink, t, k * 0.1)]
        return 242 + len(self.parts) * 56, "".join(b)


class Strip(Panel):
    """A label and one line of (icon or None, text) items, left-aligned and `gap` apart."""

    def __init__(self, title, items, size=21, gap=44):  # body size of the other sections (research list, rows)
        self.title, self.items, self.size, self.gap = title, items, size, gap

    def render(self, t, x, w):
        size, isz, ipad = self.size, 23, 32
        while True:  # shrink until the items fit with at least 40 between them
            ws = [(ipad if ic else 0) + width(s, size) for ic, s in self.items]
            if sum(ws) + self.gap * (len(ws) - 1) <= w or size <= 16:
                break
            size -= 1
        gap = self.gap
        b, cx = [label(x, TOP, self.title, t)], x
        for (ic, s), iw in zip(self.items, ws):
            if ic:
                b.append(icon(ic, cx, 100 - 19, isz, t))
            b.append(text(cx + (ipad if ic else 0), 100, s, size, t.ink))
            cx += iw + gap
        return 150, "".join(b)


class Mascot(Panel):
    """One animated drawing (200 x 180 box) at x, mirrored to face right, no label."""

    def __init__(self, draw, scale=1.0):
        self.draw, self.scale = draw, scale
        self.width = 200 * scale

    def render(self, t, x, w):
        s = self.scale
        return 180 * s, (f'<g transform="translate({x + 200 * s:g} 0) scale({-s:g} {s:g})">'
                         f'{self.draw(t.red, t.paper)}</g>')


def button(label_text, icon_name, t, i, n=5):
    """CTA button i of a row of n linked images: a 3D key with brand icon, label and arrow."""
    bx, bw = slot(i, n, GAP)
    h, depth = 64, 6
    body = (cube(bx, 2, bw - depth - 4, h, t, depth) + icon(icon_name, bx + 16, 18, 32, t)
            + text(bx + 58, 43, label_text, 21, t.ink) + nudge(glyph("arrow", bx + bw - depth - 36, 25, 18, t.accent), 2, -2)
            + (squiggle(bx + 58, 52, width(label_text, 21), t.red, amp=1.8, period=10) if i == 0 else ""))
    return document(W / n, h + depth + 10, sketch_defs(t) + body, bold=False)
