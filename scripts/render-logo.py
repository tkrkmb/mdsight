#!/usr/bin/env python3
"""Write the README logo (docs/logo-light.svg, docs/logo-dark.svg) from the app icon.

usage: python3 scripts/render-logo.py <NotoSans[wght].ttf>

Needs fontTools 4.55.3 (pip install fonttools==4.55.3). The text is outlined so
the logo looks the same wherever it is shown.
"""
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "src-tauri" / "icons"
DOCS = ROOT / "docs"

THEMES = {
    "light": dict(icon="icon-linux.svg", ink="#1f2328", b1="#6cb4ff", b2="#0a6cff"),
    "dark": dict(icon="icon-linux-dark.svg", ink="#e6edf3", b1="#7db8ff", b2="#3d7fe0"),
}


def text_path(font, s, x, y, size, tracking):
    """Outline s with its baseline at (x, y); return the path and its width."""
    glyphs, cmap, hmtx = font.getGlyphSet(), font.getBestCmap(), font["hmtx"]
    scale = size / font["head"].unitsPerEm
    pen = SVGPathPen(glyphs)
    cx = 0.0
    for ch in s:
        name = cmap[ord(ch)]
        glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x + cx, y)))
        cx += hmtx[name][0] * scale + tracking * size
    return pen.getCommands(), cx - tracking * size


def icon(file, x, y, size):
    """Embed the icon without its margin."""
    src = (ICONS / file).read_text()
    body = src[src.index(">") + 1 : src.rindex("</svg>")]
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="32 32 448 448">{body}</svg>'


def main():
    font = instantiateVariableFont(TTFont(sys.argv[1]), {"wght": 700})
    md, w1 = text_path(font, "Md", 150, 100, 84, -0.01)
    sight, w2 = text_path(font, "Sight", 150 + w1, 100, 84, -0.01)
    width, height = round(150 + w1 + w2 + 12), 140
    for name, t in THEMES.items():
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
            f'<defs><linearGradient id="word" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{t["b1"]}"/><stop offset="1" stop-color="{t["b2"]}"/></linearGradient></defs>'
            f'{icon(t["icon"], 10, 10, 120)}'
            f'<path d="{md}" fill="{t["ink"]}"/><path d="{sight}" fill="url(#word)"/></svg>\n'
        )
        (DOCS / f"logo-{name}.svg").write_text(svg)


if __name__ == "__main__":
    main()
