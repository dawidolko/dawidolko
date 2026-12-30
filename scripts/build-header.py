"""
Draws the header of the profile README, img/readme/header-light.svg and header-dark.svg: my name, and the DO mark joined
to six cards. The lines and their cards turn slowly round the mark, one round in the time in which all the projects of
data/projects.json that anyone can open pass; a card stays upright, and the app inside changes every five seconds, one
card after another. Before every second change a pulse runs from the mark to the card. Then it begins again.

Only CSS inside the SVG moves the picture, because GitHub shows it as an image: no scripts, no second request. A viewer
without animation, or one who asks for less motion, gets the first frame, which is complete. A phone gets its own
arrangement with three large cards from the same file.

Runs in .github/workflows/projects.yml after each change of the project list. By hand:
  pip install fonttools==4.60.1 brotli==1.1.0 pillow==12.0.0
  python scripts/build-header.py
"""
import base64
import io
import json
import math
from itertools import zip_longest

from PIL import Image

from artkit import OUT, OWN_DARK, OWN_LIGHT, ROOT, frame, layers, logo, number, rings, text, width

FIRST = ["cvforge", "reelcut", "slowlight", "fivefold", "neobank", "voltfare", "obwodnik", "grocerylens", "bitrecruit", "zbudujkompa",
         "frontend-skills", "ezscout", "recruitscout", "skribly-agent", "skyboard", "kamionka"]
CARD, HIGH, ICON = 184, 44, 28
TEXT_FROM, ROOM = 47, 127
STAY, PULSE_EVERY, PULSE_TIME = 5, 2, 1.5
WIDE = dict(name="wide", mark=(880, 215, 132), scale=1.0, spoke=1.6, pulse=3, ring=(211, 163),
            places=[210, 270, 330, 30, 90, 150], turns=[0, 3, 1, 4, 2, 5])
PHONE = dict(name="phone", mark=(668, 215, 150), scale=2.12, spoke=3, pulse=7,
             places=[(985, 78), (985, 215), (985, 352)], turns=[0, 1, 2])


def eligible():
    """Projects anyone can open, the best known first, then one from each category in turn."""
    groups = [[p for p in g["projects"] if p.get("live") or p.get("repo")] for g in json.loads((ROOT / "data" / "projects.json").read_text())]
    known = {p["slug"]: p for group in groups for p in group}
    order = [slug for slug in FIRST if slug in known]
    rest = [[p["slug"] for p in group if p["slug"] not in order] for group in groups]
    order += [slug for row in zip_longest(*rest) for slug in row if slug]
    return [known[slug] for slug in order]


def lines(title):
    """The writing of a name that fits its card: one line, two lines, or a smaller size."""
    one = width(title, 1, "i", 600)
    best = [(min(17, ROOM / one), [title])]
    words = title.split()
    for i in range(1, len(words)):
        parts = [" ".join(words[:i]), " ".join(words[i:])]
        best.append((min(14.6, ROOM / max(width(part, 1, "i", 600) for part in parts)), parts))
    return best[0] if best[0][0] >= 15.5 else max(best, key=lambda way: way[0])


def icon(slug):
    folder = ROOT / "img" / "project-logos"
    drawn = folder / f"{slug}.svg"
    if drawn.exists():
        return "image/svg+xml", drawn.read_bytes()
    picture = Image.open(folder / f"{slug}.png").convert("RGBA")
    picture.thumbnail((72, 72), Image.LANCZOS)
    small = io.BytesIO()
    picture.quantize(128, Image.Quantize.FASTOCTREE).save(small, "PNG", optimize=True)
    return "image/png", small.getvalue()


def content(project, theme):
    """What stands in a card: the logo and the name, drawn round the middle of the card."""
    size, names = lines(project["title"])
    kind, data = icon(project["slug"])
    left, first = -CARD / 2, size * 0.36 if len(names) == 1 else -size * 0.2
    words = "".join(text(left + TEXT_FROM, first + i * size * 1.16, name, size, theme["ink"], "i", 600) for i, name in enumerate(names))
    return (f'<g id="{project["slug"]}"><image href="data:{kind};base64,{base64.b64encode(data).decode()}" x="{number(left + 10)}" y="{-ICON / 2:g}" '
            f'width="{ICON}" height="{ICON}" clip-path="url(#i)"/>{words}</g>')


def share_out(projects, places):
    """The apps of each place, turn by turn. Empty chairs of the last turn go to apps from the middle of the cycle, and
    the number of turns is even, because a pulse runs before every second change."""
    turns = math.ceil(len(projects) / places / PULSE_EVERY) * PULSE_EVERY
    filled = (projects + projects[places * (turns // 3):] + projects)[:turns * places]
    return [filled[i::places] for i in range(places)], turns


def board(plan, projects, theme):
    """The mark, the lines and the cards. The end of a line lies under its card, so a moving card stays joined. A plan with
    a ring turns: the circle is flattened into an ellipse, and every card is turned back and stretched back by as much."""
    cx, cy, side = plan["mark"]
    places = plan["places"]
    rows, turns = share_out(projects, len(places))
    total = turns * STAY
    ropes, cards = [], []
    for i, place in enumerate(places):
        if plan.get("ring"):
            path = f"M0 0Q{plan['ring'][0] / 2:g} 34 {plan['ring'][0]} 0"
        else:
            x, y = place
            bend = 26 if i % 2 else -26
            path = f"M{cx} {cy}Q{(cx + x) / 2 + bend:g} {(cy + y) / 2 + bend:g} {x} {y}"
        change = 0.05 + plan["turns"][i] * STAY / len(places)
        rope = (f'<path d="{path}" stroke="{theme["line"]}" stroke-width="{plan["spoke"]}"/>'
                f'<path class="pulse" d="{path}" pathLength="100" stroke="{theme["run"]}" stroke-width="{plan["pulse"]}" stroke-linecap="round" stroke-dasharray="6 200" stroke-dashoffset="7" '
                f'style="animation-delay:{number(change - PULSE_TIME - STAY * PULSE_EVERY + (i % 2) * STAY)}s"/>')
        uses = "".join(f'<use class="{plan["name"]}-app" href="#{project["slug"]}"{"" if turn == 0 else " opacity=" + chr(34) + "0" + chr(34)} '
                       f'style="animation-delay:{number(((turn - 1) * STAY + change) % total - total)}s"/>' for turn, project in enumerate(rows[i]))
        face = f'<rect x="{-CARD / 2:g}" y="{-HIGH / 2:g}" width="{CARD}" height="{HIGH}" rx="10" fill="{theme["card"]}" stroke="{theme["line"]}" stroke-width="1.4"/>{uses}'
        if plan.get("ring"):
            wide, high = plan["ring"]
            ropes.append(f'<g transform="rotate({place})">{rope}</g>')
            cards.append(f'<g transform="rotate({place}) translate({wide} 0) rotate({-place})"><g class="back"><g transform="scale(1 {number(wide / high, 5)})">{face}</g></g></g>')
        else:
            ropes.append(rope)
            cards.append(f'<g transform="translate({x} {y}) scale({plan["scale"]:g})"><g class="float" style="animation-duration:{3.2 + i * 0.22:.2f}s;animation-delay:-{i * 1.37 % 6:.2f}s">{face}</g></g>')
    at = lambda seconds: number(seconds / total * 100, 4)
    style = (f'.{plan["name"]}-app{{animation:{plan["name"]}-app {total}s linear infinite}}@keyframes {plan["name"]}-app{{0%,{at(.17)}%{{opacity:0;transform:translateY(5px);visibility:visible}}'
             f'{at(.48)}%,{at(STAY)}%{{opacity:1;transform:none}}{at(STAY + .22)}%{{opacity:0;transform:translateY(-5px);visibility:visible}}{at(STAY + .24)}%,to{{opacity:0;transform:translateY(-5px);visibility:hidden}}}}')
    tile = (f'<rect x="{cx - side / 2:g}" y="{cy - side / 2:g}" width="{side}" height="{side}" rx="{side * .2:g}" fill="{theme["card"]}" stroke="{theme["line"]}" stroke-width="1.6"/>'
            + logo(theme, cx - side * .376, cy - side * .22, side * .44))
    print(f"{plan['name']}: {len(projects)} apps, {len(places)} places, {turns} turns, {total} s")
    ropes, cards = f'<g fill="none">{"".join(ropes)}</g>', "".join(cards)
    if plan.get("ring"):
        wide, high = plan["ring"]
        turn = lambda inside: f'<g transform="translate({cx} {cy}) scale(1 {number(high / wide, 5)})"><g class="turn">{inside}</g></g>'
        ropes, cards = turn(ropes), turn(cards)
        style += (f".turn{{animation:turn {total}s linear infinite}}.back{{animation:turn {total}s linear infinite reverse}}"
                  f"@keyframes turn{{to{{transform:rotate(360deg)}}}}")
    return f"{ropes}{tile}{cards}", style


def header(theme, projects):
    wide, wide_style = board(WIDE, projects, theme)
    phone, phone_style = board(PHONE, projects, theme)
    wide += (text(56, 186, "Dawid Olko", 92, theme["ink"], "b", 800, track=-0.022) + text(60, 240, "Fullstack / AI Developer", 34, theme["accent"], "b", 700)
             + text(60, 288, "I build web applications end to end,", 21, theme["soft"], "i", 450) + text(60, 318, "and tools for working with AI coding agents.", 21, theme["soft"], "i", 450))
    phone += (text(44, 156, "Dawid Olko", 98, theme["ink"], "b", 800, track=-0.022) + text(48, 216, "Fullstack / AI Developer", 42, theme["accent"], "b", 700)
              + "".join(text(48, 276 + i * 40, line, 30, theme["soft"], "i", 500) for i, line in enumerate(["I build web applications end", "to end, and tools for working", "with AI coding agents."])))
    ring = '<clipPath id="i" clipPathUnits="objectBoundingBox"><rect width="1" height="1" rx=".2"/></clipPath>'
    style = (f'{wide_style}{phone_style}.float{{animation:float 4s cubic-bezier(.37,0,.63,1) infinite alternate}}.pulse{{animation:pulse {STAY * PULSE_EVERY}s linear infinite}}'
             f'@keyframes float{{from{{transform:translate(-1px,-3px)}}to{{transform:translate(1px,3px)}}}}'
             f'@keyframes pulse{{0%{{stroke-dashoffset:7}}{PULSE_TIME / STAY / PULSE_EVERY * 100:g}%,to{{stroke-dashoffset:-100}}}}')
    names = ", ".join(project["title"] for project in projects[:10])
    frame("header", theme, 1200, 430, f"Dawid Olko, Fullstack / AI Developer. The DO mark of dawidolko.pl among my {len(projects)} apps and projects, which take turns in six cards: {names} and others.",
          rings(theme, [(1130, 30, 150), (560, 430, 120), (40, 400, 90)]) + layers(wide, phone), ring + "".join(content(project, theme) for project in projects), style)


PROJECTS = eligible()
for colours in (OWN_LIGHT, OWN_DARK):
    header(colours, PROJECTS)
    path = OUT / f"header-{colours['name']}.svg"
    print(f"{path.name} {path.stat().st_size // 1024} KB")
