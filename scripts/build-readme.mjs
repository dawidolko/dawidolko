/*
 * Writes the project list in README.md from data/projects.json, with each project's logo from
 * img/project-logos/<slug>.svg or .png, followed by the support line (GitHub Sponsors and Buy Coffee badges).
 * The tables are HTML, because the README is also the home page of portfolio.dawidolko.pl, where Jekyll leaves
 * Markdown inside <details> as plain text. A project with "details": false has no page on dawidolko.pl yet, and one with
 * an empty "repo" has no public code: it gets no Code link and keeps the place it has in the file.
 * Run it with `node scripts/build-readme.mjs`. The star counts only set the order of the rows and are not
 * printed; they take one request per hundred repositories, so GITHUB_TOKEN is optional.
 *
 * Date rule for data/projects.json: "end" is "present" only for projects still worked on as living things
 * (the personal sites and CV). Every other project ends in the month of its last feature commit; commits that
 * only touch the README, badges, licences, SEO, accessibility, the footer, support links, PWA files, shared
 * syncs or data snapshots do not count. Keep the dates equal to dawidolko.pl/data/projects.json.
 */
import { access, readFile, writeFile } from "node:fs/promises";

const OWNER = "dawidolko";
const START = "<!-- projects:start -->";
const END = "<!-- projects:end -->";

const groups = JSON.parse(await readFile("data/projects.json", "utf8"));
const readme = await readFile("README.md", "utf8");
const headers = { Accept: "application/vnd.github+json" };
if (process.env.GITHUB_TOKEN) headers.Authorization = `Bearer ${process.env.GITHUB_TOKEN}`;

async function publicStars() {
  const counts = new Map();
  for (let page = 1; ; page += 1) {
    const address = `https://api.github.com/users/${OWNER}/repos?per_page=100&page=${page}`;
    const response = await fetch(address, { headers });
    if (!response.ok) throw new Error(`The list of repositories: GitHub answered ${response.status}`);
    const repos = await response.json();
    for (const repo of repos) counts.set(repo.name, repo.stargazers_count);
    if (repos.length < 100) return counts;
  }
}

const counts = await publicStars();

function stars(repo) {
  if (!repo) return 0;
  if (!counts.has(repo)) throw new Error(`${repo}: no public repository of ${OWNER} has this name`);
  return counts.get(repo);
}

function period(project) {
  if (!project.end) return `Since ${project.start}`;
  return project.start === project.end ? project.start : `${project.start} – ${project.end}`;
}

const escape = (text) => text.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll('"', "&quot;");

function tooltip(project) {
  const shows = project.shows.length ? ` Shows: ${project.shows.join(", ")}.` : "";
  return escape(`${project.title}, ${period(project)}. ${project.summary}.${shows}`);
}

async function logo(project) {
  for (const ext of ["svg", "png"]) {
    const path = `img/project-logos/${project.slug}.${ext}`;
    try {
      await access(path);
      return `<img src="${path}" alt="" width="20" height="20" align="top"> `;
    } catch {}
  }
  throw new Error(`${project.slug}: add its logo to img/project-logos/`);
}

function row({ project, icon }) {
  const links = [
    ...(project.details === false
      ? []
      : [`<a href="https://dawidolko.pl/projects/${project.slug}/" title="${tooltip(project)}">ⓘ Details</a>`]),
    ...(project.repo ? [`<a href="https://github.com/${OWNER}/${project.repo}">Code</a>`] : []),
    ...(project.live ? [`<a href="${project.live}">Live</a>`] : []),
  ];
  const cells = [
    `${icon}<b>${escape(project.title)}</b>`,
    period(project),
    escape(project.summary),
    escape(project.stack.join(", ")),
    links.join(" · "),
  ];
  return `<tr>${cells.map((cell) => `<td>${cell}</td>`).join("")}</tr>`;
}

const HEAD = `<tr>${["Project", "When", "What it is", "Stack", "Links"].map((name) => `<th>${name}</th>`).join("")}</tr>`;

const sections = [];
for (const group of groups) {
  const rows = await Promise.all(
    group.projects.map(async (project) => ({ project, count: stars(project.repo), icon: await logo(project) })),
  );
  rows.sort((a, b) => b.count - a.count);
  sections.push(
    [`<h3>${escape(group.category)}</h3>`, "<table>", HEAD, ...rows.map(row), "</table>"].join("\n"),
  );
}

const support = [
  "<h3>❤️ Support</h3>",
  "",
  "<p>Like my projects? You can support development with GitHub Sponsors (monthly or one-time) or Buy Coffee (a one-time tip in PLN).</p>",
  "",
  '<a href="https://github.com/sponsors/dawidolko"><img src="https://img.shields.io/badge/GitHub%20Sponsors-EA4AAA?style=flat&logo=githubsponsors&logoColor=white&labelColor=2A1602" alt="GitHub Sponsors" /></a>',
  '<a href="https://buycoffee.to/dawidolko"><img src="https://img.shields.io/badge/Buy%20Coffee-FFDD00?style=flat&logo=buymeacoffee&logoColor=white&labelColor=2A1602" alt="Buy Coffee" /></a>',
].join("\n");
sections.push(support);

const before = readme.slice(0, readme.indexOf(START) + START.length);
const after = readme.slice(readme.indexOf(END));
await writeFile("README.md", `${before}\n\n${sections.join("\n\n")}\n\n${after}`);
