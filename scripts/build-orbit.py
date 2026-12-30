"""
Draws the header of the profile README, img/readme/header-light.svg and header-dark.svg: my apps travel round the DO
mark, and each time a place passes the top of the orbit its app gives way to the next one, until every app of
data/projects.json that can be opened (a public address or public code) has been shown. Then it begins again.

Only CSS inside the SVG moves the picture, because GitHub shows it as an image: no scripts, no second request. The
elements stand where the first frame has them, so a viewer without animation, or one who asks for less motion, gets a
complete still picture. The file holds two arrangements of the same apps, and the width of the image picks one: twelve
places on a wide page, six larger ones on a phone. The script measures every name on its whole way round, moves the
ones that would touch to another turn, and takes a place away when that is not enough.

Runs in .github/workflows/projects.yml after each change of the project list. By hand:
  pip install fonttools==4.60.1 brotli==1.1.0 pillow==12.0.0
  python scripts/build-orbit.py
"""
import base64
import io
import json
import math
import re
from itertools import zip_longest

from PIL import Image

from artkit import OUT, OWN_DARK, OWN_LIGHT, ROOT, logo, rings, text, width

W, H = 1200, 680
CX, CY = W / 2, H / 2
FIRST = ["cvforge", "neobank", "reelcut", "obwodnik", "voltfare", "zbudujkompa", "bitrecruit", "frontend-skills",
         "grocerylens", "ezscout"]
SIZE, LEADING, ICON, WRAP, LONGEST, GAP = 20, 23, 30, 165, 172, 8
OUT_TIME, WAIT, IN_TIME = 0.5, 0.35, 1.2
WIDE = dict(name="wide", places=12, turn=36, scale=1.0, rx=488, ry=290, card=(330, 212), spoke=1.6, pulse=3.2)
PHONE = dict(name="phone", places=6, turn=24, scale=1.65, rx=430, ry=290, card=(248, 180), spoke=2.6, pulse=6)


def number(value, digits=2):
    """The shortest writing of a number."""
    short = f"{value:.{digits}f}".rstrip("0").rstrip(".") if digits else f"{value:.0f}"
    return "0" if short in ("-0", "") else short


def eligible():
    """Projects anyone can open, the best known first, then one from each category in turn."""
    groups = [[p for p in g["projects"] if p.get("live") or p.get("repo")] for g in json.loads((ROOT / "data" / "projects.json").read_text())]
    known = {p["slug"]: p for group in groups for p in group}
    order = [slug for slug in FIRST if slug in known]
    rest = [[p["slug"] for p in group if p["slug"] not in order] for group in groups]
    order += [slug for row in zip_longest(*rest) for slug in row if slug]
    return [known[slug] for slug in order]


def lines(title):
    """A long name takes two lines, cut where they are most even."""
    words = title.split()
    if len(words) == 1 or width(title, SIZE, "i", 600) <= WRAP:
        return [title]
    cuts = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
    return list(min(cuts, key=lambda cut: max(width(part, SIZE, "i", 600) for part in cut)))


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


def measure(project):
    names = lines(project["title"])
    longest = max(width(name, SIZE, "i", 600) for name in names)
    size = SIZE * min(1, LONGEST / longest)
    return dict(slug=project["slug"], names=names, size=size, w=12 + ICON + 10 + min(longest, LONGEST) + 16, h=48 if len(names) == 1 else 62)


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


def pill(app, theme):
    """One app, drawn round its own middle, so it can be placed and scaled anywhere."""
    left, kind_data = -app["w"] / 2, icon(app["slug"])
    first = 7 if len(app["names"]) == 1 else 7 - LEADING / 2
    names = "".join(text(left + 12 + ICON + 10, first + i * LEADING, name, app["size"], theme["ink"], "i", 600) for i, name in enumerate(app["names"]))
    return (f'<g id="{app["slug"]}"><rect x="{number(left)}" y="{-app["h"] / 2:g}" width="{number(app["w"])}" height="{app["h"]}" rx="12" '
            f'fill="{theme["card"]}" stroke="{theme["line"]}" stroke-width="1.4"/>'
            f'<image href="data:{kind_data[0]};base64,{base64.b64encode(kind_data[1]).decode()}" x="{number(left + 12)}" y="{-ICON / 2:g}" width="{ICON}" height="{ICON}" clip-path="url(#i)"/>{tight(names)}</g>')


def share_out(apps, places):
    """The apps of each place, turn by turn. Empty chairs of the last turn go to apps from the middle of the cycle."""
    turns = math.ceil(len(apps) / places)
    filled = apps + apps[places * (turns // 2):][:turns * places - len(apps)]
    return [filled[i::places] for i in range(places)], turns


def angle(place, places):
    """Where a place stands in the first frame, in degrees clockwise from the top."""
    return (place + 0.5) * 360 / places


def shown(rows, turns, places, turn, place, moment):
    """The app of a place at a moment: it changes each time the place reaches the top."""
    return rows[place][math.floor(moment / turn + angle(place, places) / 360) % turns]


def collision(plan, rows, turns, places):
    """The first pair of names, or a name and the middle card, that would touch on the way; the edges count too."""
    turn, scale = plan["turn"], plan["scale"]
    for step in range(int(turns * turn / 0.2)):
        moment = step * 0.2
        boxes = [("the middle", CX, CY, plan["card"][0] / 2, plan["card"][1] / 2)]
        for place in range(places):
            app = shown(rows, turns, places, turn, place, moment)
            way = math.radians(angle(place, places) + 360 * moment / turn)
            boxes.append((app["slug"], CX + plan["rx"] * math.sin(way), CY - plan["ry"] * math.cos(way), app["w"] * scale / 2, app["h"] * scale / 2))
        for i, (name, x, y, w, h) in enumerate(boxes):
            if x - w < 6 or x + w > W - 6 or y - h < 6 or y + h > H - 6:
                return name, "the edge", round(moment, 1)
            for other, x2, y2, w2, h2 in boxes[:i]:
                if abs(x - x2) < w + w2 + GAP and abs(y - y2) < h + h2 + GAP:
                    return name, other, round(moment, 1)
    return None


def arrange(plan, apps):
    """Fits the orbit inside the picture. Two names that touch are parted by moving one of them to another turn; when no
    move helps, the orbit loses a place."""
    widest, highest = max(app["w"] for app in apps), max(app["h"] for app in apps)
    plan = {**plan, "rx": min(plan["rx"], W / 2 - widest * plan["scale"] / 2 - 8), "ry": min(plan["ry"], H / 2 - highest * plan["scale"] / 2 - 8)}
    for places in range(plan["places"], 3, -1):
        order = list(apps)
        for attempt in range(1, 400):
            rows, turns = share_out(order, places)
            touch = collision(plan, rows, turns, places)
            if not touch:
                return plan, rows, turns, places
            slugs = [app["slug"] for app in order]
            seats = sorted(slugs.index(name) for name in touch[:2] if name in slugs)
            if len(seats) < 2 or seats[1] < places:
                break
            other = places + (seats[1] + attempt * 7) % (len(order) - places)
            order[seats[1]], order[other] = order[other], order[seats[1]]
        print(f"{plan['name']}: {places} places do not fit, {touch[0]} meets {touch[1]} at {touch[2]} s")
    raise SystemExit(f"{plan['name']}: no arrangement fits")


def spoke_width(way, stretch):
    """The orbit is a circle stretched sideways, which would thicken the upright lines; this takes the stretch back."""
    return math.hypot(stretch * math.sin(way), math.cos(way)) / stretch


def style(plan, turns, stretch):
    name, turn = plan["name"], plan["turn"]
    share = 100 / turns
    at = lambda seconds: number(seconds / (turn * turns) * 100, 4)
    hidden, there = "opacity:0;transform:scale(.88)", "opacity:1;transform:none"
    widths = {kind: "".join(f"{number(i / 24 * 100, 3)}%{{stroke-width:{number(plan[kind] * spoke_width(math.tau * i / 24, stretch), 3)}px}}" for i in range(25)) for kind in ("spoke", "pulse")}
    return (f".{name} .orbit{{animation:turn {turn}s linear infinite}}.{name} .level{{animation:turn {turn}s linear infinite reverse}}"
            f".{name} .app{{animation:{name}-app {turn * turns}s ease-in-out infinite}}"
            f".{name} .spoke{{animation:{name}-spoke {turn}s linear infinite}}"
            f".{name} .pulse{{animation:{name}-pulse {turn}s linear infinite,run 6s linear infinite}}"
            f"@keyframes {name}-app{{0%,{at(WAIT)}%{{{hidden};visibility:visible}}{at(IN_TIME)}%{{{there}}}{number(share, 4)}%{{{there}}}"
            f"{number(share + float(at(OUT_TIME)), 4)}%{{{hidden};visibility:visible}}{number(share + float(at(OUT_TIME)) + .001, 4)}%,to{{{hidden};visibility:hidden}}}}"
            f"@keyframes {name}-spoke{{{widths['spoke']}}}@keyframes {name}-pulse{{{widths['pulse']}}}")


def orbit(plan, rows, turns, places, theme):
    rx, ry, turn = plan["rx"], plan["ry"], plan["turn"]
    stretch = rx / ry
    spokes, nodes = [], []
    for place, apps in enumerate(rows):
        degrees = angle(place, places)
        way = math.radians(degrees)
        line = f"M0 0Q{number(ry * 0.13)} {number(-ry * 0.55)} 0 {number(-ry)}"
        phase = degrees / 360 * turn
        thin = spoke_width(way, stretch)
        spokes.append(f'<g transform="rotate({number(degrees)})"><path class="spoke" d="{line}" stroke="{theme["line"]}" stroke-width="{number(plan["spoke"] * thin, 3)}" style="animation-delay:-{number(phase)}s"/>'
                      f'<path class="pulse" d="{line}" pathLength="100" stroke="{theme["run"]}" stroke-width="{number(plan["pulse"] * thin, 3)}" stroke-dasharray="9 191" stroke-dashoffset="-60" stroke-linecap="round" style="animation-delay:-{number(phase)}s,-{number(place * 0.382 % 1 * 6)}s"/></g>')
        cards = []
        for number_of_turn, app in enumerate(apps):
            began = (number_of_turn * turn - phase - turns * turn) % (turns * turn) - turns * turn
            still = "" if number_of_turn == 0 else ' opacity="0"'
            cards.append(f'<use class="app" href="#{app["slug"]}"{still} style="animation-delay:{number(began)}s"/>')
        nodes.append(f'<g transform="rotate({number(degrees)}) translate(0 {number(-ry)}) rotate({number(-degrees)})"><g class="level"><g transform="scale({number(plan["scale"] / stretch, 5)} {plan["scale"]:g})">'
                     f'<circle r="4.5" fill="{theme["fill"]}"/>{"".join(cards)}</g></g></g>')
    return (f'<g transform="translate({CX:g} {CY:g}) scale({number(stretch, 5)} 1)"><g class="orbit"><circle r="{number(ry)}" fill="none" stroke="{theme["line"]}" stroke-opacity=".45"/>'
            f'<g fill="none">{"".join(spokes)}</g>{"".join(nodes)}</g></g>')


def middle(plan, theme):
    w, h = plan["card"]
    left, top = CX - w / 2, CY - h / 2
    out = [f'<rect x="{left:g}" y="{top:g}" width="{w}" height="{h}" rx="30" fill="{theme["card"]}" stroke="{theme["line"]}" stroke-width="1.6"/>']
    if plan["name"] == "wide":
        out += [logo(theme, CX - 58 * 106 / 124, top + 26, 58), text(CX, top + 137, "Dawid Olko", 50, theme["ink"], "b", 800, "middle", -0.02),
                text(CX, top + 176, "Fullstack / AI Developer", 24, theme["accent"], "b", 700, "middle")]
    else:
        out += [logo(theme, CX - 72 * 106 / 124, top + 28, 72), text(CX, top + 148, "Dawid Olko", 40, theme["ink"], "b", 800, "middle", -0.02)]
    return "".join(out)


def header(theme, apps, plans):
    first = ", ".join(" ".join(app["names"]) for app in apps[:10])
    label = f"Dawid Olko, Fullstack / AI Developer. {len(apps)} of my apps and projects travel round the DO mark of dawidolko.pl and change with every turn, among them {first}."
    rules = "".join(style(plan, turns, plan["rx"] / plan["ry"]) for plan, _, turns, _ in plans)
    layers = "".join(f'<g class="{plan["name"]}"{"" if plan["name"] == "wide" else " display=" + chr(34) + "none" + chr(34)}>{orbit(plan, rows, turns, places, theme)}{middle(plan, theme)}</g>'
                     for plan, rows, turns, places in plans)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label.replace("&", "&amp;")}">
<style>{rules}@keyframes turn{{to{{transform:rotate(360deg)}}}}@keyframes run{{from{{stroke-dashoffset:9}}to{{stroke-dashoffset:-191}}}}
@media (max-width:600px){{.wide{{display:none}}.phone{{display:inline}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{theme['g1']}"/><stop offset=".55" stop-color="{theme['g2']}"/><stop offset="1" stop-color="{theme['g3']}"/></linearGradient><clipPath id="r"><rect width="{W}" height="{H}" rx="20"/></clipPath><clipPath id="i" clipPathUnits="objectBoundingBox"><rect width="1" height="1" rx=".2"/></clipPath>
{"".join(pill(app, theme) for app in apps)}</defs>
<g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="url(#g)"/>{rings(theme, [(1130, 40, 170), (60, 600, 130)])}{layers}</g>
</svg>
'''
    path = OUT / f"header-{theme['name']}.svg"
    path.write_text(svg)
    print(f"{path.name} {path.stat().st_size // 1024} KB")


APPS = [measure(project) for project in eligible()]
PLANS = [arrange(plan, APPS) for plan in (WIDE, PHONE)]
for plan, _, turns, places in PLANS:
    print(f"{plan['name']}: {len(APPS)} apps, {places} places, {turns} turns, {turns * plan['turn']} s")
for colours in (OWN_LIGHT, OWN_DARK):
    header(colours, APPS, PLANS)
