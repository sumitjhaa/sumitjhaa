"""SVG primitives shared by every panel: document wrapper, text, measurement, icons, bars.
Fonts are embedded (GitHub serves README images without outside fonts); the woff2 files hold ASCII
plus a few punctuation marks, so re-subset them before using other characters. Icons are SVG paths in
assets/icons.json (built by tools/make_icons.py); multi-colour logos are whole SVG files in assets/."""
import base64
import json
import re
from functools import cache
from pathlib import Path
from xml.sax.saxutils import escape

ASSETS = Path(__file__).resolve().parent.parent / "assets"
ICONS = json.loads((ASSETS / "icons.json").read_text())
METRICS = json.loads((ASSETS / "metrics.json").read_text())  # glyph advances in em, per weight ("m", "b")
LOGOS = {"python-icon": (128, 128), "transformers-icon": (66, 59)}  # assets/<name>.svg: (viewBox width, height)
LOOP = 'dur="7s" repeatCount="indefinite" keyTimes="0;0.12;0.88;1"'
LABEL = 16  # size of the small upper-case section labels


@cache
def _font_face(file, weight):
    data = base64.b64encode((ASSETS / f"{file}.woff2").read_bytes()).decode()
    return f"@font-face{{font-family:G;font-weight:{weight};src:url(data:font/woff2;base64,{data}) format('woff2')}}"


def document(w, h, body, bold=True):
    """Standalone SVG with the embedded fonts; transparent so it sits on GitHub's own background."""
    css = _font_face("InterTight-Medium", 500) + (_font_face("InterTight-ExtraBold", 800) if bold else "")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" width="{w:g}" height="{h:g}">'
            f"<style>{css}text{{font-family:G,Helvetica,Arial,sans-serif}}</style>{body}</svg>")


def width(s, size, weight=500):
    em = METRICS["b" if weight >= 700 else "m"]
    return sum(em.get(ch, 0.6) for ch in s) * size


def text(x, y, s, size, fill, weight=500, anchor="start", track=0):
    return (f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" letter-spacing="{track}em">{escape(s)}</text>')


DRAW = ('<animate attributeName="stroke-dashoffset" values="1;0;0" keyTimes="0;0.2;1" dur="{dur}s" '
        'begin="{begin}s" repeatCount="indefinite"/>')  # pen redraws the stroke; static viewers see it whole


def squiggle(x, y, w, color, amp=2.5, period=12, stroke=2, opacity=1, draw=False):
    """Hand-drawn wavy line from x to x + w; draw=True has a pen redraw it every few seconds."""
    n = max(1, round(w / period))
    step = w / n
    d = f"M{x:.1f},{y:.1f} " + " ".join(f"q{step / 4:.1f},{-amp if k % 2 else amp} {step / 2:.1f},0 "
                                       f"t{step / 2:.1f},0" for k in range(n))
    if draw:
        return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{stroke}" stroke-linecap="round" '
                f'opacity="{opacity}" pathLength="1" stroke-dasharray="1">{DRAW.format(dur=6, begin=0)}</path>')
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{stroke}" stroke-linecap="round" '
            f'opacity="{opacity}"/>')


def nudge(markup, dx=3, dy=-3, dur=1.6):
    """Loop a small shove back and forth, e.g. an arrow pointing the way."""
    return (f'<g>{markup}<animateTransform attributeName="transform" type="translate" '
            f'values="0 0;{dx} {dy};0 0" dur="{dur}s" repeatCount="indefinite"/></g>')


def label(x, y, s, t, anchor="start"):
    """Small upper-case section label; left-aligned ones (headings) get a short accent squiggle under them."""
    mark = squiggle(x, y + 9, 34, t.accent, amp=2, period=11, stroke=2, draw=True) if anchor == "start" else ""
    return text(x, y, s.upper(), LABEL, t.muted, anchor=anchor, track=0.14) + mark


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"{extra}/>'


def animate(attr, a, b, delay):
    """Loop attr a -> b -> b -> a, shared timing for every animated mark."""
    return f'<animate attributeName="{attr}" values="{a};{b};{b};{a}" begin="{delay:g}s" {LOOP}/>'


def bar(x, y, w, share, fill, t, delay):
    """Thin track with an animated rounded fill covering `share` (0..1) of it; any non-zero share stays visible."""
    fw = round(w * max(share, 0.015), 1) if share > 0 else 0
    return rect(x, y, w, 6, t.track) + f'<rect x="{x:g}" y="{y - 1:g}" width="{fw}" height="8" rx="4" fill="{fill}">' + animate("width", 0, fw, delay) + "</rect>"


def fit(s, size, maxw, weight=500):
    """Truncate s with '...' to fit maxw (the font subset has no ellipsis glyph)."""
    if width(s, size, weight) <= maxw:
        return s
    while s and width(s + "...", size, weight) > maxw:
        s = s[:-1]
    return s.rstrip() + "..."


def wrap(s, size, maxw, lines=2):
    """Greedy word wrap to at most `lines` lines, the last one truncated."""
    out, cur = [], ""
    for word in s.split():
        if not cur or width(f"{cur} {word}", size) <= maxw:
            cur = f"{cur} {word}".strip()
        else:
            out.append(cur)
            cur = word
    out += [cur] if cur else []
    if len(out) > lines:
        out = out[:lines - 1] + [fit(" ".join(out[lines - 1:]), size, maxw)]
    return out


def glyph(name, x, y, size, fill):
    """Single-path icon fitted and centred in the size x size square at (x, y)."""
    x0, y0, x1, y1 = ICONS[name]["box"]
    s = size / max(x1 - x0, y1 - y0)
    dx = x + (size - (x1 - x0) * s) / 2 - x0 * s
    if ICONS[name].get("ydown"):
        dy, sy = y + (size - (y1 - y0) * s) / 2 - y0 * s, s
    else:  # font glyphs: y points up
        dy, sy = y + (size - (y1 - y0) * s) / 2 + y1 * s, -s
    return f'<path d="{ICONS[name]["d"]}" fill="{fill}" transform="translate({dx:.2f} {dy:.2f}) scale({s:.5f} {sy:.5f})"/>'


@cache
def _logo_body(name):
    return re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", (ASSETS / f"{name}.svg").read_text(), flags=re.S)


def icon_width(name, size):
    w0, h0 = LOGOS.get(name, (1, 1))
    return w0 * size / h0


def icon(name, x, y, size, t):
    """Any named icon at height `size`: a multi-colour logo file, or a glyph in its brand colour."""
    if name in LOGOS:
        w0, h0 = LOGOS[name]
        return (f'<svg x="{x:.1f}" y="{y:.1f}" width="{icon_width(name, size):.1f}" height="{size}" '
                f'viewBox="0 0 {w0} {h0}">{_logo_body(name)}</svg>')
    return glyph(name, x, y, size, t.brand(name))


def known_icon(name):
    return name in LOGOS or name in ICONS
