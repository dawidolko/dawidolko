/*
 * Writes the generated parts of README.md: the selected work between the work markers (data/selected-work.json,
 * pictures in img/work/<slug>.webp) and the full project list between the projects markers (data/projects.json,
 * live star counts, logos in img/project-logos/<slug>.svg or .png), followed by the support line.
 * Run it with `node scripts/build-readme.mjs`; GITHUB_TOKEN is optional but avoids rate limits.
 *
 * The output is HTML on purpose. The same README is the home page of portfolio.dawidolko.pl, and Jekyll leaves
 * Markdown inside <details> as plain text.
 *
 * Date rule for data/projects.json: "end" is "present" only for projects still worked on as living things
 * (the personal sites and CV). Every other project ends in the month of its last feature commit; commits that
 * only touch the README, badges, licences, SEO, accessibility, the footer, support links, PWA files, shared
 * syncs or data snapshots do not count. Keep the dates equal to dawidolko.pl/data/projects.json.
 */
import { access, readFile, writeFile } from "node:fs/promises";

const OWNER = "dawidolko";
const groups = JSON.parse(await readFile("data/projects.json", "utf8"));
const selected = JSON.parse(await readFile("data/selected-work.json", "utf8"));
const headers = { Accept: "application/vnd.github+json" };
if (process.env.GITHUB_TOKEN) headers.Authorization = `Bearer ${process.env.GITHUB_TOKEN}`;

const escape = (text) => text.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll('"', "&quot;");

async function stars(repo) {
  const response = await fetch(`https://api.github.com/repos/${OWNER}/${repo}`, { headers });
  if (!response.ok) throw new Error(`${repo}: GitHub answered ${response.status}`);
  return (await response.json()).stargazers_count;
}

function period(project) {
  if (!project.end) return `Since ${project.start}`;
  return project.start === project.end ? project.start : `${project.start} – ${project.end}`;
}

function title(project) {
  const shows = project.shows.length ? ` Shows: ${project.shows.join(", ")}.` : "";
  const tip = `${project.title}, ${period(project)}. ${project.summary}.${shows}`;
  return `<a href="https://dawidolko.pl/projects/${project.slug}/" title="${escape(tip)}"><b>${escape(project.title)}</b></a>`;
}

function links(project) {
  const code = `<a href="https://github.com/${OWNER}/${project.repo}">Code</a>`;
  return project.live ? `<a href="${project.live}">Live</a> · ${code}` : code;
}

async function logo(project) {
  for (const ext of ["svg", "png"]) {
    const path = `img/project-logos/${project.slug}.${ext}`;
    try {
      await access(path);
      return `<img src="${path}" alt="" width="20" height="20" align="top"> `;
    } catch {}
  }
  return "";
}

function row({ project, count, icon }) {
  const star = count > 0 ? ` <sub>★ ${count}</sub>` : "";
  return [
    "  <tr>",
    `    <td>${icon}${title(project)}${star}<br><sub>${period(project)}</sub></td>`,
    `    <td>${escape(project.summary)}<br><sub>${escape(project.stack.join(", "))}</sub></td>`,
    `    <td>${links(project)}</td>`,
    "  </tr>",
  ].join("\n");
}

function card({ slug, text }) {
  const project = groups.flatMap((group) => group.projects).find((item) => item.slug === slug);
  if (!project) throw new Error(`selected-work.json: no project "${slug}" in projects.json`);
  return [
    '    <td width="50%" valign="top">',
    `      <a href="${project.live || `https://github.com/${OWNER}/${project.repo}`}"><img src="img/work/${slug}.webp" width="440" alt="${escape(project.title)}, the first screen"></a><br>`,
    `      ${title(project)}<br>`,
    `      ${escape(text)}<br>`,
    `      ${links(project)}`,
    "    </td>",
  ].join("\n");
}

const work = ["<table>"];
for (let i = 0; i < selected.length; i += 2) {
  work.push("  <tr>", ...selected.slice(i, i + 2).map(card), "  </tr>");
}
work.push("</table>");

const sections = [];
for (const group of groups) {
  const rows = await Promise.all(
    group.projects.map(async (project) => ({ project, count: await stars(project.repo), icon: await logo(project) })),
  );
  rows.sort((a, b) => b.count - a.count);
  sections.push(
    [
      "<details>",
      `<summary><b>${escape(group.category)}</b> (${rows.length})</summary>`,
      "<table>",
      '  <tr><th align="left" width="32%">Project</th><th align="left">What it is</th><th align="left" width="16%">Links</th></tr>',
      ...rows.map(row),
      "</table>",
      "</details>",
    ].join("\n"),
  );
}
sections.push(
  "Like my projects? You can support their development with [GitHub Sponsors](https://github.com/sponsors/dawidolko), " +
    "monthly or one-time, or with [Buy Coffee](https://buycoffee.to/dawidolko), a one-time tip in PLN.",
);

function fill(text, name, content) {
  const start = `<!-- ${name}:start -->`;
  const end = `<!-- ${name}:end -->`;
  if (!text.includes(start) || !text.includes(end)) throw new Error(`README.md: the ${name} markers are missing`);
  return `${text.slice(0, text.indexOf(start) + start.length)}\n\n${content}\n\n${text.slice(text.indexOf(end))}`;
}

const readme = await readFile("README.md", "utf8");
await writeFile("README.md", fill(fill(readme, "work", work.join("\n")), "projects", sections.join("\n\n")));
