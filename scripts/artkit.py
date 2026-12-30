"""
What the pictures of the profile README share: the two palettes, words turned into outlines, the marks, the ground they
are drawn on and the name of the file. Used by build-art.py and build-orbit.py.

GitHub serves the pictures without web fonts, so every word becomes a path. The fonts lie in scripts/fonts/ (SIL Open
Font License), and the scripts need fonttools and brotli to read them.
"""
import re
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path(__file__).resolve().parent / "fonts"
OUT = ROOT / "img" / "readme"
FILES = {"b": "bricolage-grotesque", "i": "inter"}
CACHE = {}

LIGHT = dict(name="light", g1="#FDEBCB", g2="#F8D9A8", g3="#F3C67F", card="#FFF8EA", line="#DDB577", ink="#2A1602",
             soft="#5B3A17", accent="#8A4300", fill="#7A3E00", on="#FFF8EA", tile="#C77F1F", run="#B45309", chip="#FCE3B5")
DARK = dict(name="dark", g1="#241302", g2="#3A2005", g3="#5E3405", card="#2F1A04", line="#7A4E16", ink="#FFF4DC",
            soft="#E9CB9B", accent="#FFC766", fill="#FFC766", on="#2A1602", tile="#F5B653", run="#FFC766", chip="#4A2A07")

OWN_LIGHT = dict(name="light", g1="#FBF7FE", g2="#F3E8FA", g3="#E4CDF3", card="#FFFFFF", line="#D2B4E4", ink="#17131C",
                 soft="#4D4456", accent="#8F00B3", fill="#A800D1", on="#FFFFFF", tile="#A800D1", run="#A800D1", chip="#F1E0FA")
OWN_DARK = dict(name="dark", g1="#0E0D10", g2="#1B1122", g3="#3A1148", card="#17131C", line="#54346A", ink="#F4F1F7",
                soft="#C0B9C9", accent="#D97BF7", fill="#D97BF7", on="#17131C", tile="#D97BF7", run="#D97BF7", chip="#33203F")


def font(face, weight, char):
    """The instance that holds the character: the Latin file first, then the extended one."""
    for part in ("latin", "latin-ext"):
        key = (face, weight, part)
        if key not in CACHE:
            loaded = TTFont(FONTS / f"{FILES[face]}-{part}-wght-normal.woff2")
            fixed = instantiateVariableFont(loaded, {"wght": weight})
            CACHE[key] = (fixed, fixed.getGlyphSet(), fixed.getBestCmap())
        if ord(char) in CACHE[key][2]:
            return CACHE[key]
    raise SystemExit(f"no glyph for {char!r}")


def width(text, size, face="i", weight=500, track=0.0):
    total = 0
    for char in text:
        f, _, cmap = font(face, weight, char)
        total += f["hmtx"][cmap[ord(char)]][0] * size / f["head"].unitsPerEm + track * size
    return total


def text(x, y, words, size, fill, face="i", weight=500, anchor="start", track=0.0):
    x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * width(words, size, face, weight, track)
    done = []
    for char in words:
        f, glyphs, cmap = font(face, weight, char)
        scale = size / f["head"].unitsPerEm
        glyph = cmap[ord(char)]
        pen = SVGPathPen(glyphs, ntos=lambda n: f"{n:.1f}".rstrip("0").rstrip("."))
        glyphs[glyph].draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        done.append(pen.getCommands())
        x += f["hmtx"][glyph][0] * scale + track * size
    return f'<path fill="{fill}" d="{"".join(done)}"/>'


SEEN = [0]


def mark(product, theme, x, y, size):
    """A product mark placed in the picture; the ids of its cut-outs stay unique."""
    source = (ROOT / "img" / "skribly" / f"{product}-mark-{theme['name']}.svg").read_text()
    inner = re.sub(r"^<svg[^>]*>|</svg>\s*$", "", source.strip())
    SEEN[0] += 1
    inner = re.sub(r"sk-cut-[\w-]+", lambda m: f"{m[0]}-{SEEN[0]}", inner)
    return f'<svg x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size * 61.5 / 58:.1f}" viewBox="3 3 58 61.5">{inner}</svg>'


def logo(theme, x, y, height):
    """The DO mark of dawidolko.pl."""
    source = (ROOT / "standard" / "logo" / f"mark-{theme['name']}.svg").read_text()
    inner = re.sub(r"^<svg[^>]*>|</svg>\s*$", "", source.strip())
    return f'<svg x="{x:.1f}" y="{y:.1f}" width="{height * 106 / 62:.1f}" height="{height}" viewBox="5 19 106 62">{inner}</svg>'


def frame(name, theme, w, h, label, body, extra=""):
    """The shared ground: light from one corner, a quiet pattern, and the picture on top."""
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{theme['g1']}"/><stop offset=".55" stop-color="{theme['g2']}"/><stop offset="1" stop-color="{theme['g3']}"/></linearGradient><clipPath id="r"><rect width="{w}" height="{h}" rx="20"/></clipPath>{extra}</defs>
<style>.run{{stroke-dasharray:14 186;animation:run 5s linear infinite}}.step{{stroke-dasharray:3 9;animation:step 1.4s linear infinite}}@keyframes run{{from{{stroke-dashoffset:200}}to{{stroke-dashoffset:0}}}}@keyframes step{{from{{stroke-dashoffset:12}}to{{stroke-dashoffset:0}}}}@media (prefers-reduced-motion:reduce){{.run,.step{{animation:none}}}}</style>
<g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="url(#g)"/>{body}</g>
</svg>
'''
    OUT.mkdir(exist_ok=True)
    (OUT / f"{name}-{theme['name']}.svg").write_text(svg)


def pattern(theme, pieces, strength=0.13):
    """Blocks of the mark, large and quiet, on its own grid."""
    cells = "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/>' for x, y, w, h, r in pieces)
    return f'<g fill="{theme["tile"]}" opacity="{strength}">{cells}</g>'


def rings(theme, places):
    """Large quiet rings with a dot, the O of the mark."""
    drawn = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{theme["tile"]}" stroke-width="{r * 0.36:.0f}"/>' for x, y, r in places)
    return f'<g opacity=".08">{drawn}</g>'
