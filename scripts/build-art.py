"""
Draws the pictures of the profile README, each in a light and a dark version, into img/readme/: the footer in the violet,
white and black of dawidolko.pl, and in the light orange of Skribly the way of a task and the map of the ecosystem. The
header comes from build-header.py.

In the two Skribly pictures the products light up one after another as a pulse from the middle reaches them, and small
signs show what each one does. Only CSS inside the SVG moves them; the first frame is a complete still picture, and a
phone gets its own arrangement with larger words from the same file.

The marks come from img/skribly/ and the portraits from img/skribly/ecosystem.svg, so a picture never needs a second
request. Needs fonttools and brotli:
  python scripts/build-art.py
"""
import re

from artkit import DARK, LIGHT, OUT, OWN_DARK, OWN_LIGHT, ROOT, frame, layers, logo, mark, pattern, rings, text, width


TURN, STEP = 22, 2


def lamp(shape, order, name="lamp"):
    """Something that lights up when the turn of its card comes; the still picture leaves it dark."""
    return f'<g class="{name}" opacity="0" style="animation-delay:{(order * STEP - TURN) % TURN - TURN}s">{shape}</g>'


def card(theme, x, y, w, h, order, radius=16):
    """A card, and the brighter edge and ground it gets on its turn."""
    box = f'x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{radius}"'
    return (f'<rect {box} fill="{theme["card"]}" stroke="{theme["line"]}" stroke-width="1.5"/>'
            + lamp(f'<rect {box} fill="{theme["chip"]}" fill-opacity=".55" stroke="{theme["run"]}" stroke-width="3"/>', order))


def rope(theme, path, order, size=1.0):
    """A line from the middle to a product, and the pulse that arrives as the card lights up."""
    return (f'<path d="{path}" fill="none" stroke="{theme["line"]}" stroke-width="{1.8 * size:g}"/>',
            f'<path class="beat" d="{path}" pathLength="100" fill="none" stroke="{theme["run"]}" stroke-width="{3.6 * size:g}" stroke-linecap="round" stroke-dasharray="9 200" stroke-dashoffset="10" '
            f'style="animation-delay:{(order * STEP - 1.2) % TURN - TURN:g}s"/>')


def drawn(ropes):
    """All lines first, then the pulses, so that no line covers a pulse."""
    return "".join(line for line, _ in ropes) + "".join(pulse for _, pulse in ropes)


def swap(items, period, ahead=0.0):
    """Several drawings that share one place and take turns, `ahead` seconds into the cycle; the first frame shows the first."""
    stay, start = period / len(items), -ahead - period * 0.08
    return "".join(f'<g class="swap{len(items)}"{"" if i == 0 else " opacity=" + chr(34) + "0" + chr(34)} style="animation-duration:{period:g}s;animation-delay:{(start + i * stay) % period - period:g}s">{item}</g>' for i, item in enumerate(items))


def tick(x, y, size, colour, width=2.4):
    return f'<path d="M{x - size / 2:g} {y:g}l{size * .36:g} {size * .36:g} {size * .64:g} {-size * .72:g}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'


def chip(theme, x, y, w, h, fill, radius=6):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{radius}" fill="{fill}"/>'


COLUMN = 100


def kanban(theme, x, y, w):
    """Tracker: one issue goes from To do to Done."""
    column = COLUMN
    out = []
    for i, name in enumerate(("To do", "Doing", "Done")):
        left = x + i * (column + 8)
        out.append(chip(theme, left, y, column, 116, theme["chip"], 9) + text(left + 10, y + 21, name, 13.5, theme["soft"], "i", 600))
    note = lambda left, top, mark: (f'<rect x="{left:g}" y="{top:g}" width="{column - 16:g}" height="34" rx="6" fill="{theme["card"]}" stroke="{theme["line"]}"/>'
                                    + chip(theme, left + 9, top + 9, column - 50, 5, theme["soft"], 2.5) + chip(theme, left + 9, top + 20, column - 62, 5, theme["line"], 2.5) + mark)
    second, third = x + column + 16, x + 2 * column + 24
    out.append(note(x + 8, y + 72, "") + note(second, y + 72, "") + note(third, y + 72, tick(third + column - 28, y + 89, 11, theme["done"])))
    moving = note(x + 8, y + 32, f'<circle cx="{x + column - 20:g}" cy="{y + 49}" r="5" fill="{theme["run"]}"/>')
    out.append(f'<g class="issue">{moving}</g>')
    return "".join(out)


def sessions(theme, x, y, w):
    """Agent: three sessions side by side, each with its own branch and state."""
    states = [("works", theme["run"]), ("waits for you", theme["wait"]), ("finished", theme["done"])]
    out = []
    for i, branch in enumerate(("feature/search", "fix/sign-in", "docs/setup")):
        top = y + i * 40
        faces = [f'<circle cx="{x + 18:g}" cy="{top + 18}" r="5.5" fill="{colour}"/>' + text(x + w - 14, top + 23, word, 14, colour if theme["name"] == "dark" or word != "works" else theme["accent"], "i", 600, "end")
                 for word, colour in states[i:] + states[:i]]
        out.append(chip(theme, x, top, w, 36, theme["chip"], 9) + text(x + 34, top + 23, branch, 15, theme["ink"], "i", 550) + swap(faces, 12, i * 1.2))
    return "".join(out)


def commands(theme, x, y, w):
    """agent-skills: real skills of the catalogue, one after another at work."""
    rows = [("/plan", "/spec", "/review"), ("/debug", "/refactor", "/verify"), ("/e2e-tests", "/wcag-audit")]
    order, out = [0, 4, 2, 6, 1, 5, 3, 7], []
    seen = 0
    for i, row in enumerate(rows):
        wide, left = (w - 8 * (len(row) - 1)) / len(row), x
        for name in row:
            box = f'x="{left:g}" y="{y + i * 40:g}" width="{wide:g}" height="36" rx="9"'
            word = lambda colour: text(left + wide / 2, y + i * 40 + 23, name, 15, colour, "i", 600, "middle")
            out.append(f'<rect {box} fill="{theme["chip"]}"/>' + word(theme["ink"])
                       + f'<g class="skill" opacity="0" style="animation-delay:{order[seen] * 1.5 - 12:g}s"><rect {box} fill="{theme["fill"] if theme["name"] == "dark" else theme["accent"]}"/>{word(theme["on"])}</g>')
            left += wide + 8
            seen += 1
    return "".join(out)


def motif(product, theme, x, y):
    """A small moving sign of what a product does, 74 by 40, its right upper corner at x, y."""
    left, run, soft, line, ground = x - 74, theme["run"], theme["soft"], theme["line"], theme["chip"]
    base = chip(theme, left, y, 74, 40, ground, 9)
    if product == "id":
        dots = "".join(f'<circle cx="{left + 17 + i * 13:g}" cy="{y + 20}" r="4" fill="{soft}"/>' for i in range(4))
        return base + swap([dots, f'<circle cx="{left + 37:g}" cy="{y + 20}" r="12" fill="{theme["done"]}"/>' + tick(left + 37, y + 20.5, 12, theme["card"])], 8)
    if product == "hub":
        cells = [(left + 12 + i % 3 * 18, y + 7 + i // 3 * 14) for i in range(6)]
        return base + "".join(chip(theme, a, b, 14, 11, line, 3) + f'<g class="cell" opacity="{1 if i == 0 else 0}" style="animation-delay:{i - 6}s">{chip(theme, a, b, 14, 11, run, 3)}</g>' for i, (a, b) in enumerate(cells))
    if product == "api":
        return base + swap([text(left + 37, y + 25, "GET", 14.5, theme["accent"], "i", 700, "middle"), text(left + 37, y + 25, "200 OK", 14.5, theme["done"], "i", 700, "middle")], 5)
    if product == "feedback":
        arrow = f'<path d="M{left + 14:g} {y + 24}l7 -8 7 8" fill="none" stroke="{run}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
        return base + arrow + swap([text(left + 49, y + 26, count, 17, theme["ink"], "i", 700, "middle") for count in ("24", "25", "26")], 9)
    if product == "core":
        wire = f'<path d="M{left + 14:g} {y + 20}H{left + 60:g}" stroke="{line}" stroke-width="3"/>'
        ends = "".join(f'<circle cx="{left + a:g}" cy="{y + 20}" r="6" fill="{soft}"/>' for a in (14, 60))
        return base + wire + f'<circle class="event" cx="{left + 14:g}" cy="{y + 20}" r="4.5" fill="{run}"/>' + ends
    if product == "ui":
        return base + (f'<rect x="{left + 16:g}" y="{y + 9}" width="42" height="22" rx="11" fill="{line}"/><rect class="on" opacity="0" x="{left + 16:g}" y="{y + 9}" width="42" height="22" rx="11" fill="{run}"/>'
                       f'<circle class="knob" cx="{left + 27:g}" cy="{y + 20}" r="8" fill="{theme["card"]}" stroke="{soft}" stroke-width="1"/>')
    if product == "docs":
        return base + swap([text(left + 37, y + 26, word, 17, theme["ink"], "i", 700, "middle") for word in ("EN", "PL")], 6)
    letter = (f'<g class="mail"><rect x="{left + 22:g}" y="{y + 10}" width="30" height="21" rx="3.5" fill="{theme["card"]}" stroke="{run}" stroke-width="2.4"/>'
              f'<path d="M{left + 24:g} {y + 13}l13 9 13-9" fill="none" stroke="{run}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></g>')
    return f'<clipPath id="m"><rect x="{left:g}" y="{y:g}" width="74" height="40" rx="9"/></clipPath>' + base + f'<g clip-path="url(#m)">{letter}</g>'


MOTION = (
    f".lamp{{animation:lamp {TURN}s ease-in-out infinite}}@keyframes lamp{{0%{{opacity:0}}2%,8%{{opacity:1}}12%,to{{opacity:0}}}}"
    f".beat{{animation:beat {TURN}s linear infinite}}@keyframes beat{{0%{{stroke-dashoffset:10}}{1.4 / TURN * 100:.3f}%,to{{stroke-dashoffset:-101}}}}"
    ".swap2{animation:swap2 ease-in-out infinite}.swap3{animation:swap3 ease-in-out infinite}"
    "@keyframes swap2{0%,3%{opacity:0}6%,50%{opacity:1}53%,to{opacity:0}}@keyframes swap3{0%,2.5%{opacity:0}5%,33.33%{opacity:1}35.8%,to{opacity:0}}"
    ".skill{animation:skill 12s ease-in-out infinite}@keyframes skill{0%{opacity:0}4%,12%{opacity:1}17%,to{opacity:0}}"
    ".cell{animation:cell 6s ease-in-out infinite}@keyframes cell{0%{opacity:0}5%,17%{opacity:1}24%,to{opacity:0}}"
    ".event{animation:event 3.6s cubic-bezier(.45,0,.55,1) infinite}@keyframes event{0%,15%{transform:none}70%,to{transform:translateX(46px)}}"
    ".knob{animation:knob 7s cubic-bezier(.45,0,.55,1) infinite}@keyframes knob{0%,45%{transform:none}50%,95%{transform:translateX(20px)}to{transform:none}}"
    ".on{animation:on 7s linear infinite}@keyframes on{0%,45%{opacity:0}50%,95%{opacity:1}to{opacity:0}}"
    ".mail{animation:mail 7s cubic-bezier(.45,0,.55,1) infinite}@keyframes mail{0%,60%{transform:none}70%{transform:translateX(66px)}70.01%{transform:translateX(-66px)}85%,to{transform:none}}"
)


def flow(theme):
    w, h, turn = 1200, 320, 12
    steps = [("tracker", "A task", "with its description", "and acceptance criteria", ["A task"]), ("agent", "An agent session", "on its own branch", "and worktree", ["An agent", "session"]),
             ("skills", "Work with skills", "tests, review", "and checks on the way", ["Work with", "skills"]), ("skribly", "A reviewed commit", "nothing leaves", "without your yes", ["A reviewed", "commit"])]
    wide = [text(48, 62, "From a task to an approved commit", 32, theme["ink"], "b", 800, track=-0.012)]
    phone = [text(40, 62, "From a task to an approved commit", 46, theme["ink"], "b", 800, track=-0.012)]
    for i, (product, title, one, two, short) in enumerate(steps):
        delay = f'style="animation-delay:{i * 2.5 - turn:g}s"'
        for out, x, y, wide_card, high, gap in ((wide, 48 + i * 282, 98, 258, 176, 24), (phone, 30 + i * 288, 94, 276, 200, 12)):
            box = f'x="{x}" y="{y}" width="{wide_card}" height="{high}" rx="14"'
            out.append(f'<rect {box} fill="{theme["card"]}" stroke="{theme["line"]}" stroke-width="1.5"/><rect class="now" opacity="0" {delay} {box} fill="{theme["chip"]}" fill-opacity=".55" stroke="{theme["run"]}" stroke-width="3"/>')
            if i < 3:
                out.append(f'<path d="M{x + wide_card} {y + 88}h{gap}" stroke="{theme["line"]}" stroke-width="3"/><path class="hop" opacity="0" {delay} d="M{x + wide_card + 3} {y + 88}h{gap - 6}" stroke="{theme["run"]}" stroke-width="5" stroke-linecap="round"/>')
            big = out is phone
            out.append(mark(product, theme, x + 18, y + 18, 54 if big else 42))
            cx, cy, r = (x + wide_card - 38, y + 46, 19) if big else (x + 224, y + 38, 14)
            out.append(f'<g class="count" {delay}>' + text(cx, cy + r * .72, str(i + 1), r * 2.1, theme["run"] if theme["name"] == "light" else theme["soft"], "b", 800, "middle") + "</g>"
                       + f'<g class="ready" opacity="0" {delay}><circle cx="{cx}" cy="{cy}" r="{r}" fill="{theme["done"]}"/>{tick(cx, cy + 1, r, theme["card"], r * .2)}</g>')
        x, px = 48 + i * 282, 30 + i * 288
        wide.append(text(x + 20, 196, title, 22, theme["ink"], "b", 700) + text(x + 20, 224, one, 17, theme["soft"], "i", 450) + text(x + 20, 248, two, 17, theme["soft"], "i", 450))
        phone += [text(px + 20, 220 + n * 42, line, 38, theme["ink"], "b", 700) for n, line in enumerate(short)]
    share = lambda seconds: f"{seconds / turn * 100:.3g}%"
    style = (f".now{{animation:now {turn}s ease-in-out infinite}}@keyframes now{{0%{{opacity:0}}{share(.4)},{share(2.3)}{{opacity:1}}{share(2.9)},to{{opacity:0}}}}"
             f".hop{{animation:hop {turn}s ease-in-out infinite}}@keyframes hop{{0%,{share(1.9)}{{opacity:0}}{share(2.3)}{{opacity:1}}{share(3)},to{{opacity:0}}}}"
             f".ready{{animation:ready {turn}s ease-in-out infinite}}@keyframes ready{{0%,{share(1.7)}{{opacity:0;}}{share(2.1)},{share(4.1)}{{opacity:1}}{share(4.6)},to{{opacity:0}}}}"
             f".count{{animation:count {turn}s ease-in-out infinite}}@keyframes count{{0%,{share(1.5)}{{opacity:1}}{share(1.8)},{share(4.4)}{{opacity:0}}{share(4.8)},to{{opacity:1}}}}")
    ground = pattern(theme, [(-30, -40, 150, 150, 20), (1090, 210, 160, 160, 20), (980, -30, 90, 70, 12), (300, 280, 260, 60, 12)], 0.1)
    frame("flow", theme, w, h, "How work goes in Skribly: a task from the Tracker, an agent session on its own branch, work with skills, and a reviewed commit approved by a person.",
          ground + layers("".join(wide), "".join(phone)), style=style)


def portraits():
    source = (ROOT / "img" / "skribly" / "ecosystem.svg").read_text()
    return re.findall(r'href="(data:image/(?:jpeg|webp|png);base64,[^"]+)"', source)


APPS = [("tracker", "Skribly Tracker", "live since December 2026", ["Projects, issues, Kanban boards", "Roadmap, Gantt chart, calendar", "REST API with 80 operations"], "issues, boards and a roadmap"),
        ("agent", "Skribly Agent", "version 1.3.0, open source", ["Coding agents side by side", "A worktree for every session", "No account, no telemetry"], "coding agents side by side"),
        ("skills", "agent-skills", "version 0.7.0, open source", ["65 skills for 15 coding agents", "One installer for all of them", "Risky steps wait for your yes"], "60 skills for 15 agents")]
PLATFORM = [("id", "Skribly ID", "one sign-in for the apps"), ("hub", "Skribly Hub", "every app in one console"), ("api", "Skribly API", "one address for the APIs"), ("feedback", "Skribly Feedback", "ideas and a public plan")]
BASE = [("core", "Skribly Core", "contracts and the server kit"), ("ui", "Skribly UI", "275 accessible components"), ("docs", "Skribly Docs", "guides in two languages"), ("newsletter", "Newsletter", "AI news for developers")]
PEOPLE = ["Dawid Olko", "Piotr Smoła", "Michał Pilecki", "Konrad Pluta", "Mateusz Olko"]


def ecosystem_wide(theme):
    """The apps with what they do, the Skribly mark in the middle, the platform and the base below, and the people."""
    cx, cy = 600, 440
    ropes, cards = [], []
    motifs = (kanban, sessions, commands)
    for i, (product, title, state, facts, _) in enumerate(APPS):
        x, middle = 48 + i * 376, 48 + 176 + i * 376
        ropes.append(rope(theme, f"M{cx} {cy}C{cx} 388 {middle} 438 {middle} 368", i))
        cards.append(card(theme, x, 114, 352, 262, i) + mark(product, theme, x + 18, 130, 52)
                     + text(x + 84, 156, title, 25, theme["ink"], "b", 800) + text(x + 84, 180, state, 16, theme["accent"], "i", 600)
                     + motifs[i](theme, x + 18, 202, 316)
                     + swap([text(x + 20, 354, fact, 17.5, theme["soft"], "i", 500) for fact in facts], 15, i * 1.3))
    for row, items, first in ((508, PLATFORM, 3), (676, BASE, 7)):
        for i, (product, title, line) in enumerate(items):
            x, middle = 48 + i * 282, 48 + 129 + i * 282
            if first == 3:
                ropes.append(rope(theme, f"M{cx} {cy}C{cx} 492 {middle} 438 {middle} 514", first + i))
            else:
                ropes.append(rope(theme, f"M{middle} 640V684", first + i))
            cards.append(card(theme, x, row, 258, 140, first + i, 14) + mark(product, theme, x + 14, row + 14, 42) + motif(product, theme, x + 242, row + 16)
                         + text(x + 18, row + 88, title, 21, theme["ink"], "b", 700) + text(x + 18, row + 116, line, 16.5, theme["soft"], "i", 500))
    hub = f'<rect x="{cx - 38}" y="{cy - 38}" width="76" height="76" rx="18" fill="{theme["card"]}" stroke="{theme["run"]}" stroke-width="2"/>' + mark("skribly", theme, cx - 27, cy - 28.5, 54)
    clips, people = "", []
    for i, (person, face) in enumerate(zip(PEOPLE, portraits())):
        x = 48 + 110 + i * 221
        clips += f'<clipPath id="p{i}"><circle cx="{x}" cy="892" r="46"/></clipPath>'
        people.append(f'<image href="{face}" x="{x - 46}" y="846" width="92" height="92" clip-path="url(#p{i})" preserveAspectRatio="xMidYMid slice"/><circle cx="{x}" cy="892" r="47" fill="none" stroke="{theme["fill"]}" stroke-width="3.5"/>'
                      + text(x, 968, person, 19, theme["ink"], "b", 700, "middle"))
    heading = text(48, 60, "The Skribly ecosystem", 38, theme["ink"], "b", 800, track=-0.015) + text(48, 91, "A private, non-commercial project of five developers", 19, theme["soft"], "i", 450)
    return heading + drawn(ropes) + hub + "".join(cards) + "".join(people), clips


def ecosystem_phone(theme):
    """The same eleven products in two columns of large cards, joined by a spine that starts at the Skribly mark."""
    products = [(product, title, line) for product, title, _, _, line in APPS] + PLATFORM + BASE
    ropes, cards = [], []
    for i, (product, title, line) in enumerate(products):
        place = i + 1
        x, y = 28 + place % 2 * 584, 24 + place // 2 * 163
        middle = y + 73
        ropes.append(rope(theme, f"M600 80V{middle}H{x + 280}" if place > 1 else f"M410 80H{x + 40}", i, 1.8))
        words = max(1, width(line, 1, "i", 500) * 32 / 524)
        cards.append(card(theme, x, y, 560, 147, i, 24) + mark(product, theme, x + 14, y + 12, 80) + text(x + 108, y + 69, title, 44, theme["ink"], "b", 700)
                     + text(x + 22, y + 124, line, 32 / words, theme["soft"], "i", 500))
    own = text(162, 94, "Skribly", 66, theme["ink"], "b", 800, track=-0.02) + text(50, 152, "one family of tools", 33, theme["accent"], "i", 600)
    return drawn(ropes) + mark("skribly", theme, 44, 24, 98) + own + "".join(cards)


def ecosystem(theme):
    ground = pattern(theme, [(-50, 60, 180, 180, 22), (1080, -60, 200, 200, 24), (1050, 640, 240, 60, 14), (-60, 700, 170, 130, 18), (1090, 860, 160, 190, 20)], 0.1)
    wide, clips = ecosystem_wide(theme)
    issue = f".issue{{animation:issue 14s cubic-bezier(.45,0,.55,1) infinite}}@keyframes issue{{0%,18%{{transform:none;opacity:1}}26%,50%{{transform:translateX({COLUMN + 8}px);opacity:1}}58%,88%{{transform:translateX({COLUMN * 2 + 16}px);opacity:1}}92%{{transform:translateX({COLUMN * 2 + 16}px);opacity:0}}92.01%{{transform:none;opacity:0}}97%,to{{transform:none;opacity:1}}}}"
    frame("ecosystem", theme, 1200, 1010, "The Skribly ecosystem: three apps, Skribly Tracker, Skribly Agent 1.3.0 and agent-skills 0.7.0; the platform with Skribly ID, Hub, API and Feedback; the base with Core, UI, Docs and the Newsletter; and the five people who build it: Dawid Olko, Piotr Smoła, Michał Pilecki, Konrad Pluta and Mateusz Olko.",
          ground + layers(wide, ecosystem_phone(theme)), clips, MOTION + issue)


def footer(theme):
    out = [rings(theme, [(1120, 60, 110), (820, 130, 60)]), logo(theme, 48, 39, 42),
           text(140, 58, "From the first commit to production", 26, theme["ink"], "b", 800), text(140, 86, "dawidolko.pl", 18, theme["accent"], "i", 600)]
    frame("footer", theme, 1200, 120, "From the first commit to production, dawidolko.pl", "".join(out))


for colours in (OWN_LIGHT, OWN_DARK):
    footer(colours)
for colours in (LIGHT, DARK):
    flow(colours)
    ecosystem(colours)
print("\n".join(f"{p.name} {p.stat().st_size // 1024} KB" for p in sorted(OUT.glob("*.svg"))))
