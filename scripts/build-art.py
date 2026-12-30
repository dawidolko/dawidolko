"""
Draws the pictures of the profile README, each in a light and a dark version, into img/readme/: the header and the
footer in the violet, white and black of dawidolko.pl, the way of a task and the map of the ecosystem in the amber of
Skribly.

Words are turned into outlines, because GitHub serves the pictures without web fonts. The marks come from img/skribly/
and the portraits from img/skribly/ecosystem.svg, so a picture never needs a second request.

Needs fonttools and brotli, and the font folder of the Skribly UI kit:
  python scripts/build-art.py ../../skribly/skriblyUI/fonts
"""
import base64
import re
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path(sys.argv[1])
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


def app(slug, x, y, size):
    """The drawn logo of a project, embedded so the picture needs no second request."""
    data = base64.b64encode((ROOT / "img" / "project-logos" / f"{slug}.svg").read_bytes()).decode()
    return f'<image href="data:image/svg+xml;base64,{data}" x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}"/>'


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


def header(theme):
    w, h = 1200, 430
    cx, cy = 868, 215
    nodes = [("cvforge", "CVForge", 690, 84), ("reelcut", "ReelCut", 1010, 66), ("neobank", "NeoBank", 1080, 172),
             ("voltfare", "Voltfare", 1062, 286), ("obwodnik", "Obwodnik", 890, 372), ("grocerylens", "GroceryLens", 700, 348), ("bitrecruit", "BitRecruit", 652, 216)]
    out = [rings(theme, [(1130, 30, 150), (560, 430, 120), (40, 400, 90)])]
    for i, (_, _, x, y) in enumerate(nodes):
        bend = 26 if i % 2 else -26
        path = f"M{cx} {cy}Q{(cx + x) / 2 + bend:.0f} {(cy + y) / 2 + bend:.0f} {x} {y}"
        out.append(f'<path d="{path}" fill="none" stroke="{theme["line"]}" stroke-width="1.6"/>')
        out.append(f'<path class="run" d="{path}" pathLength="100" style="animation-delay:-{i * 0.7:.1f}s" fill="none" stroke="{theme["run"]}" stroke-width="3.2" stroke-linecap="round"/>')
    out.append(f'<rect x="{cx - 66}" y="{cy - 66}" width="132" height="132" rx="26" fill="{theme["card"]}" stroke="{theme["line"]}" stroke-width="1.6"/>')
    out.append(logo(theme, cx - 49, cy - 29, 58))
    for product, words, x, y in nodes:
        wide = width(words, 17, "i", 600) + 62
        out.append(f'<rect x="{x - wide / 2:.1f}" y="{y - 22}" width="{wide:.1f}" height="44" rx="10" fill="{theme["card"]}" stroke="{theme["line"]}" stroke-width="1.4"/>')
        out.append(app(product, x - wide / 2 + 11, y - 14, 28))
        out.append(text(x - wide / 2 + 46, y + 6, words, 17, theme["ink"], "i", 600))
    out.append(text(56, 186, "Dawid Olko", 92, theme["ink"], "b", 800, track=-0.022))
    out.append(text(60, 240, "Fullstack / AI Developer", 34, theme["accent"], "b", 700))
    out.append(text(60, 288, "I build web applications end to end,", 21, theme["soft"], "i", 450))
    out.append(text(60, 318, "and tools for working with AI coding agents.", 21, theme["soft"], "i", 450))
    frame("header", theme, w, h, "Dawid Olko, Fullstack / AI Developer. The DO mark of dawidolko.pl among the apps CVForge, ReelCut, NeoBank, Voltfare, Obwodnik, GroceryLens and BitRecruit.", "".join(out))


def flow(theme):
    w, h = 1200, 320
    steps = [("tracker", "A task", "with its description", "and acceptance criteria"), ("agent", "An agent session", "on its own branch", "and worktree"),
             ("skills", "Work with skills", "tests, review", "and checks on the way"), ("skribly", "A reviewed commit", "nothing leaves", "without your yes")]
    out = [pattern(theme, [(-30, -40, 150, 150, 20), (1090, 210, 160, 160, 20), (980, -30, 90, 70, 12), (300, 280, 260, 60, 12)]),
           text(48, 62, "From a task to an approved commit", 32, theme["ink"], "b", 800, track=-0.012)]
    for i, (product, title, one, two) in enumerate(steps):
        x = 48 + i * 282
        out.append(f'<rect x="{x}" y="98" width="258" height="176" rx="14" fill="{theme["card"]}" stroke="{theme["line"]}" stroke-width="1.5"/>')
        out.append(mark(product, theme, x + 18, 116, 42))
        out.append(text(x + 238, 146, str(i + 1), 30, theme["line"], "b", 800, "end"))
        out.append(text(x + 20, 196, title, 22, theme["ink"], "b", 700))
        out.append(text(x + 20, 224, one, 17, theme["soft"], "i", 450) + text(x + 20, 248, two, 17, theme["soft"], "i", 450))
        if i < 3:
            out.append(f'<path class="step" d="M{x + 259} 186H{x + 281}" stroke="{theme["run"]}" stroke-width="4" stroke-linecap="round" fill="none"/>')
    frame("flow", theme, w, h, "How work goes in Skribly: a task from the Tracker, an agent session on its own branch, work with skills, and a reviewed commit approved by a person.", "".join(out))


def portraits():
    source = (ROOT / "img" / "skribly" / "ecosystem.svg").read_text()
    return re.findall(r'href="(data:image/(?:jpeg|webp|png);base64,[^"]+)"', source)


def ecosystem(theme):
    w, h = 1200, 1010
    apps = [("tracker", "Skribly Tracker", "live since December 2026", ["Projects, issues, Kanban boards", "Roadmap, Gantt chart, calendar", "REST API with 80 operations"]),
            ("agent", "Skribly Agent", "version 1.2.0, open source", ["Coding agents side by side", "A worktree for every session", "No account, no telemetry"]),
            ("skills", "agent-skills", "version 0.5.0, open source", ["60 skills for 15 coding agents", "One installer for all of them", "Risky steps wait for your yes"])]
    platform = [("id", "Skribly ID", "one sign-in for the apps"), ("hub", "Skribly Hub", "every app in one console"), ("api", "Skribly API", "one address for the APIs"), ("feedback", "Skribly Feedback", "ideas and a public plan")]
    base = [("core", "Skribly Core", "contracts and the server kit"), ("ui", "Skribly UI", "275 accessible components"), ("docs", "Skribly Docs", "guides in two languages"), ("newsletter", "Newsletter", "AI news for developers")]
    people = ["Dawid Olko", "Piotr Smoła", "Michał Pilecki", "Konrad Pluta", "Mateusz Olko"]
    out = [pattern(theme, [(-50, 60, 180, 180, 22), (1080, -60, 200, 200, 24), (1050, 640, 240, 60, 14), (-60, 700, 170, 130, 18), (1090, 860, 160, 190, 20)])]
    out.append(text(48, 70, "The Skribly ecosystem", 38, theme["ink"], "b", 800, track=-0.015))
    out.append(text(48, 102, "A private, non-commercial project of five developers", 19, theme["soft"], "i", 450))
    ends = [48 + 129 + i * 282 for i in range(4)]
    for i in range(3):
        a = 48 + 177 + i * 376
        for j, b in enumerate(ends):
            path = f"M{a} 374C{a} 420 {b} 410 {b} 452"
            out.append(f'<path d="{path}" fill="none" stroke="{theme["line"]}" stroke-width="1.4" opacity=".75"/>')
            if (i + j) % 3 == 0:
                out.append(f'<path class="run" d="{path}" pathLength="100" style="animation-delay:-{(i * 4 + j) * 0.45:.2f}s" fill="none" stroke="{theme["run"]}" stroke-width="3" stroke-linecap="round"/>')
    for b in ends:
        out.append(f'<path class="step" d="M{b} 562V628" stroke="{theme["run"]}" stroke-width="3" stroke-linecap="round" fill="none"/>')
    for i, (product, title, state, facts) in enumerate(apps):
        x = 48 + i * 376
        out.append(f'<rect x="{x}" y="134" width="352" height="240" rx="16" fill="{theme["card"]}" stroke="{theme["line"]}" stroke-width="1.5"/>')
        out.append(mark(product, theme, x + 20, 154, 54))
        out.append(text(x + 90, 182, title, 26, theme["ink"], "b", 800) + text(x + 90, 206, state, 16, theme["accent"], "i", 600))
        for n, fact in enumerate(facts):
            y = 258 + n * 38
            out.append(f'<rect x="{x + 24}" y="{y - 11}" width="10" height="10" rx="2.5" fill="{theme["run"]}"/>' + text(x + 46, y, fact, 18, theme["soft"], "i", 500))
    for row, items in ((452, platform), (628, base)):
        for i, (product, title, line) in enumerate(items):
            x = 48 + i * 282
            out.append(f'<rect x="{x}" y="{row}" width="258" height="110" rx="14" fill="{theme["card"]}" stroke="{theme["line"]}" stroke-width="1.5"/>')
            out.append(mark(product, theme, x + 16, row + 16, 38))
            out.append(text(x + 64, row + 43, title, 20, theme["ink"], "b", 700) + text(x + 18, row + 86, line, 16.5, theme["soft"], "i", 500))
    clips = ""
    for i, (person, face) in enumerate(zip(people, portraits())):
        x = 48 + 110 + i * 221
        clips += f'<clipPath id="p{i}"><circle cx="{x}" cy="850" r="52"/></clipPath>'
        out.append(f'<image href="{face}" x="{x - 52}" y="798" width="104" height="104" clip-path="url(#p{i})" preserveAspectRatio="xMidYMid slice"/><circle cx="{x}" cy="850" r="53" fill="none" stroke="{theme["fill"]}" stroke-width="4"/>')
        out.append(text(x, 942, person, 20, theme["ink"], "b", 700, "middle"))
    frame("ecosystem", theme, w, h, "The Skribly ecosystem: three apps, Skribly Tracker, Skribly Agent 1.2.0 and agent-skills 0.5.0; the platform with Skribly ID, Hub, API and Feedback; the base with Core, UI, Docs and the Newsletter; and the five people who build it: Dawid Olko, Piotr Smoła, Michał Pilecki, Konrad Pluta and Mateusz Olko.", "".join(out), clips)


def footer(theme):
    out = [rings(theme, [(1120, 60, 110), (820, 130, 60)]), logo(theme, 48, 39, 42),
           text(140, 58, "From the first commit to production", 26, theme["ink"], "b", 800), text(140, 86, "dawidolko.pl", 18, theme["accent"], "i", 600)]
    frame("footer", theme, 1200, 120, "From the first commit to production, dawidolko.pl", "".join(out))


for colours in (OWN_LIGHT, OWN_DARK):
    header(colours)
    footer(colours)
for colours in (LIGHT, DARK):
    flow(colours)
    ecosystem(colours)
print("\n".join(f"{p.name} {p.stat().st_size // 1024} KB" for p in sorted(OUT.glob("*.svg"))))
