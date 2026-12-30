"""
What the pictures of the profile README share: the palettes, words turned into outlines, the marks, the ground they are
drawn on and the name of the file. Used by build-art.py and build-header.py.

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

LIGHT = dict(name="light", g1="#FFFDF8", g2="#FFF3DA", g3="#FBD99B", card="#FFFFFF", line="#EBCF9A", ink="#14171D",
             soft="#4A4F5B", accent="#92400E", fill="#D97706", on="#FFFFFF", tile="#F5B653", run="#E08A12", chip="#FFF0D0",
             wait="#2563EB", done="#15803D")
DARK = dict(name="dark", g1="#14171D", g2="#1B1D22", g3="#46320F", card="#1D2027", line="#4A4334", ink="#F6F3EC",
            soft="#BFC2CB", accent="#F9C46B", fill="#F5B653", on="#14171D", tile="#F5B653", run="#F5B653", chip="#33291A",
            wait="#6EA8FE", done="#4ADE80")

OWN_LIGHT = dict(name="light", g1="#FBF7FE", g2="#F3E8FA", g3="#E4CDF3", card="#FFFFFF", line="#D2B4E4", ink="#17131C",
                 soft="#4D4456", accent="#8F00B3", fill="#A800D1", on="#FFFFFF", tile="#A800D1", run="#A800D1", chip="#F1E0FA")
OWN_DARK = dict(name="dark", g1="#0E0D10", g2="#1B1122", g3="#3A1148", card="#17131C", line="#54346A", ink="#F4F1F7",
                soft="#C0B9C9", accent="#D97BF7", fill="#D97BF7", on="#17131C", tile="#D97BF7", run="#D97BF7", chip="#33203F")


def number(value, digits=2):
    """The shortest writing of a number."""
    short = f"{value:.{digits}f}".rstrip("0").rstrip(".") if digits else f"{value:.0f}"
    return "0" if short in ("-0", "") else short


def tight(shape):
    """Rewrites the outlines with relative steps, which halves them. Rounding follows the written point, so it cannot add up."""
    def short(value):
        return number(value, 1).replace("0.", ".", 1) if abs(value) < 1 else number(value, 1)

    def rewrite(match):
        done, x, y, start = [], 0, 0, (0, 0)
        for letter, values in re.findall(r"([MLHVQCZ])([^A-Z]*)", match[1]):
            values = [round(float(value), 1) for value in re.findall(r"-?[\d.]+", values)]
            if letter == "Z":
                done.append("z")
                x, y = start
                continue
            if letter == "M":
                start = (values[0], values[1])
            steps, size = [], {"H": 1, "V": 1, "Q": 4, "C": 6}.get(letter, 2)
            for i in range(0, len(values), size):
                part = values[i:i + size]
                if size == 1:
                    steps.append(part[0] - (x if letter == "H" else y))
                    x, y = (part[0], y) if letter == "H" else (x, part[0])
                else:
                    steps += [value - (y if j % 2 else x) for j, value in enumerate(part)]
                    x, y = part[-2:]
            done.append(letter.lower() + "".join(("" if i == 0 or step.startswith("-") else " ") + step for i, step in enumerate(map(short, steps))))
        return f'd="M0 0{re.sub(r"(?<=[.][0-9]) (?=[.])", "", "".join(done))}"'

    return re.sub(r'(?<= )d="([^"]+)"', rewrite, shape)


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
    return tight(f'<path fill="{fill}" d="{"".join(done)}"/>')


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


def layers(wide, phone):
    """Two arrangements of one picture; the width at which the image is shown picks one."""
    return f'<g class="wide">{wide}</g><g class="phone" display="none">{phone}</g>'


def frame(name, theme, w, h, label, body, extra="", style=""):
    """The shared ground: light from one corner, a quiet pattern, and the picture on top. Without animation, or for a
    reader who asks for less motion, everything stands where the first frame has it."""
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{label.replace("&", "&amp;")}">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{theme['g1']}"/><stop offset=".55" stop-color="{theme['g2']}"/><stop offset="1" stop-color="{theme['g3']}"/></linearGradient><clipPath id="r"><rect width="{w}" height="{h}" rx="20"/></clipPath>{extra}</defs>
<style>{style}@media (max-width:600px){{.wide{{display:none}}.phone{{display:inline}}}}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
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
