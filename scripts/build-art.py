"""
Draws the still pictures of the profile README, each in a light and a dark version, into img/readme/: the footer in the
violet, white and black of dawidolko.pl, the way of a task and the map of the ecosystem in the amber of Skribly. The
header, which moves, comes from build-orbit.py.

The marks come from img/skribly/ and the portraits from img/skribly/ecosystem.svg, so a picture never needs a second
request. Needs fonttools and brotli:
  python scripts/build-art.py
"""
import re

from artkit import DARK, LIGHT, OUT, OWN_DARK, OWN_LIGHT, ROOT, frame, logo, mark, pattern, rings, text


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
    footer(colours)
for colours in (LIGHT, DARK):
    flow(colours)
    ecosystem(colours)
print("\n".join(f"{p.name} {p.stat().st_size // 1024} KB" for p in sorted(OUT.glob("*.svg"))))
