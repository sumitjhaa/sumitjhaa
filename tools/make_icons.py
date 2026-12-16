"""
One-off: build assets/icons.json (SVG paths), so images need no icon font.
- Brand logos: Simple Icons (CC0, simpleicons.org), 24x24 y-down SVGs.
- Generic UI symbols: Nerd Font glyphs.
- Omarchy logo: glyph U+E900 of Omarchy's own icon font (github.com/basecamp/omarchy,
  default/fonts/omarchy/omarchy.ttf).
- LoRA: no logo exists; drawn here as the paper's diagram (weight matrix W beside thin B and A).
Run when adding an icon:
  pip install fonttools
  python tools/make_icons.py SymbolsNerdFont-Regular.ttf DIR_WITH_SIMPLE_ICONS_SVGS omarchy.ttf
(Nerd Font: NerdFontsSymbolsOnly.zip from github.com/ryanoasis/nerd-fonts releases;
 Simple Icons: https://cdn.jsdelivr.net/npm/simple-icons@latest/icons/<slug>.svg)
"""
import json
import re
import sys
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

GLYPHS = {  # generic symbols from the Nerd Font
    "globe": 0xF059F, "arrow": 0xF005C, "clock": 0xF0150, "repo": 0xF401, "commit": 0xF417, "fire": 0xF0238,
    "trophy": 0xF0538, "docker": 0xE7B0, "star": 0xF04CE, "people": 0xF0849, 
    "issue": 0xF41B, "tux": 0xF31A, "flask": 0xF0093, "moon": 0xF0594, "sun": 0xF0599, "sunset": 0xF059A,
    "fork": 0xF04C1, "tag": 0xF04F9, "hiking": 0xF0D7F, "airplane": 0xF001D,
    "sprout": 0xF0E66, "mysql": 0xE704, "kaggle": 0xE813, "sklearn": 0xE89B, "sql": 0xF01BC, "chart": 0xF012A, "pr": 0xF407,
}
BRANDS = {  # our name -> Simple Icons slug
    "python": "python", "cpp": "cplusplus", "typescript": "typescript", "react": "react", "nextjs": "nextdotjs",
    "django": "django", "fastapi": "fastapi", "pytorch": "pytorch", "tensorflow": "tensorflow",
    "pandas": "pandas", "javascript": "javascript", "html": "html5", "css": "css", "astro": "astro", "bash": "gnubash", "jupyter": "jupyter", "colab": "googlecolab", "huggingface": "huggingface", "postgres": "postgresql", "mongodb": "mongodb",
    "kubernetes": "kubernetes", "ghactions": "githubactions",
    "apple": "apple", "fedora": "fedora", "arch": "archlinux", "zed": "zedindustries", "vscode": "visualstudiocode", "neovim": "neovim",
    "mail": "gmail", "linkedin": "linkedin", "x": "x", "leetcode": "leetcode",
}

font = TTFont(sys.argv[1])
cmap, glyphs = font.getBestCmap(), font.getGlyphSet()
out = {}
for name, cp in GLYPHS.items():
    g = glyphs[cmap[cp]]
    pen, bounds = SVGPathPen(glyphs), BoundsPen(glyphs)
    g.draw(pen)
    g.draw(bounds)
    out[name] = {"d": pen.getCommands(), "box": bounds.bounds}
for name, slug in BRANDS.items():
    src = (Path(sys.argv[2]) / f"{slug}.svg").read_text()
    out[name] = {"d": re.search(r'<path d="([^"]+)"', src)[1], "box": [0, 0, 24, 24], "ydown": True}
om = TTFont(sys.argv[3])
g = om.getGlyphSet()[om.getBestCmap()[0xE900]]
pen, bounds = SVGPathPen(om.getGlyphSet()), BoundsPen(om.getGlyphSet())
g.draw(pen)
g.draw(bounds)
out["omarchy"] = {"d": pen.getCommands(), "box": bounds.bounds}
out["lora"] = {"d": "M1 5h13v14H1zM3 7v10h9V7zM16 5h3v14h-3zM20.5 5H24v3h-3.5z", "box": [1, 5, 24, 19], "ydown": True}
path = Path(__file__).resolve().parent.parent / "assets" / "icons.json"
path.write_text(json.dumps(out, separators=(",", ":")))
print(f"{len(out)} icons -> {path} ({path.stat().st_size} bytes)")
