/*
 * One shape for every repository of the owner: README sections, AGENTS.md, CLAUDE.md, CHANGELOG, security and
 * contributing files, the docs index, project skills and the shared widgets.
 *
 *   node standard/standard.mjs check [repo ...]   prints what each repository lacks, changes nothing
 *   node standard/standard.mjs sync [repo ...]    writes the shared files; leaves the commit to you
 *
 * Without names it takes every checkout beside this repository. A checkout with uncommitted changes, or one that is
 * not on its default branch, is checked but never written. Facts come from the repository itself (package.json, git,
 * its releases) and from data/projects.json. Files that already exist are the project's own: only the part between
 * the markers "standard:start" and "standard:end" is replaced. See standard/README.md.
 *
 * The docs index lists only files a reader can open on GitHub: tracked ones and new ones about to be added, never
 * ignored ones.
 */
import { execFileSync } from "node:child_process";
import { existsSync, lstatSync, mkdirSync, readFileSync, readdirSync, realpathSync, writeFileSync } from "node:fs";
import { basename, dirname, isAbsolute, join, relative, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const PROFILE = resolve(HERE, "..");
const ROOT = resolve(PROFILE, "..");
const START = "<!-- standard:start -->";
const END = "<!-- standard:end -->";
const config = JSON.parse(readFileSync(join(HERE, "config.json"), "utf8"));
const projects = new Map(
  JSON.parse(readFileSync(join(PROFILE, "data/projects.json"), "utf8"))
    .flatMap((group) => group.projects)
    .map((project) => [project.repo, project]),
);

const EMOJI = "(?:\\p{Extended_Pictographic}|\\p{Emoji_Presentation}|[\\u200d\\ufe0f\\u{1f3fb}-\\u{1f3ff}\\u{1f1e6}-\\u{1f1ff}])+";
const NAMES = new Map(
  Object.entries({
    "key features": "Features",
    features: "Features",
    "tech stack": "Technology Stack",
    stack: "Technology Stack",
    "technology stack": "Technology Stack",
    "getting started": "Getting Started",
    "quick start": "Getting Started",
    "project structure": "Project Structure",
    "data sources": "Data Sources",
    "design system": "Design System",
    "related projects": "Related Projects",
    "image credits": "Image Credits",
    licence: "License",
  }),
);
const LAST = ["Support", "Credits", "License", "Author"];

const read = (path) => (existsSync(path) ? readFileSync(path, "utf8") : "");
const git = (dir, ...args) =>
  execFileSync("git", ["-C", dir, ...args], { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"], maxBuffer: 64e6 }).trim();
const slug = (heading) =>
  heading
    .toLowerCase()
    .replace(/[^\p{L}\p{N}\p{M}\s_-]/gu, "")
    .trimEnd()
    .replace(/\s/g, "-");

export function put(dir, name, text) {
  const path = join(dir, name);
  let near = path;
  while (!lstatSync(near, { throwIfNoEntry: false })) near = dirname(near);
  const inside = relative(realpathSync(dir), realpathSync(near));
  if (lstatSync(near).isSymbolicLink() || inside.startsWith("..") || isAbsolute(inside)) throw new Error(`${path} leads out of the checkout`);
  mkdirSync(dirname(path), { recursive: true });
  writeFileSync(path, text.endsWith("\n") ? text : `${text}\n`);
}

function block(text, body) {
  const part = `${START}\n${body.trim()}\n${END}`;
  const from = text.indexOf(START);
  if (from < 0) return `${text.trimEnd()}\n\n${part}\n`;
  return text.slice(0, from) + part + text.slice(text.indexOf(END) + END.length);
}

export function headingName(raw) {
  const plain = raw.replace(new RegExp(`^${EMOJI}\\s*`, "u"), "").trim();
  return NAMES.get(plain.toLowerCase()) ?? plain;
}

function outsideCode(text, change) {
  return text
    .split(/(^```[\s\S]*?^```[^\n]*$)/m)
    .map((part, index) => (index % 2 ? part : change(part)))
    .join("");
}

export function licenseText(section, license, hasCredits) {
  const ownMit = /MIT License/i.test(license) && license.match(/Copyright \(c\)[^\n]*/i)?.[0].endsWith(config.author);
  if (!ownMit) return section;
  const first =
    /^(?:\[MIT\]\(LICENSE\)(?: © (?:Dawid Olko|\[Dawid Olko\]\(https:\/\/dawidolko\.pl\)))?|MIT © \[Dawid Olko\]\(https:\/\/dawidolko\.pl\)|MIT(?:,| —) see \[LICENSE\]\(LICENSE\)|MIT(?=\.)|This project is (?:open source and available under|licensed under|open source under) the \[MIT License\]\(LICENSE\)|The code is open source under the \[MIT License\]\(LICENSE\))\.?/;
  if (!first.test(section)) return section;
  const rest = section.replace(first, "").trim();
  if (/^for the code|^, incl/.test(rest)) return section;
  const line = `[MIT](LICENSE) © [${config.author}](${config.links[0][1]}).`;
  const credits = "Fonts and other third-party material keep their own licences, listed in [CREDITS.md](CREDITS.md).";
  return [line, rest || (hasCredits ? credits : "")].filter(Boolean).join(" ");
}

export function readme(text, { license = "", hasCredits = false, support = "", title = "" } = {}) {
  const moved = new Map();
  let out = outsideCode(text, (part) =>
    part
      .replace(/^(#{2,4}) (.+)$/gm, (line, marks, raw) => {
        const name = marks === "##" ? headingName(raw) : raw.replace(new RegExp(`^${EMOJI}\\s*`, "u"), "").trim();
        if (name !== raw) moved.set(slug(raw), slug(name));
        return `${marks} ${name}`;
      })
      .replace(/^---\n/gm, "")
      .replace(new RegExp(`^(\\s*[-*] |> )${EMOJI}\\s*(?=\\*\\*)`, "gmu"), "$1")
      .replace(/^(\s*[-*] \*\*[^*\n]+\*\*) (?:—|–|-) /gm, "$1: "),
  );
  const headings = new Set([...out.matchAll(/^#{1,4} (.+)$/gm)].map((found) => slug(found[1])));
  out = out.replace(/\]\(#([^)\s]+)\)/g, (link, target) => {
    const plain = decodeURIComponent(target);
    const bare = plain.replace(/^[^\p{L}\p{N}]+/u, "");
    const next = moved.get(plain) ?? moved.get(`-${bare}`) ?? (headings.has(plain) || !headings.has(bare) ? undefined : bare);
    return next ? `](#${next})` : link;
  });

  const parts = out.split(/^(?=## )/m);
  const nameOf = (part) => part.match(/^## (.+)$/m)?.[1];
  const tail = new Map();
  const head = [];
  let fence = false;
  for (const part of parts) {
    const name = fence ? undefined : nameOf(part);
    if (name && LAST.includes(name)) tail.set(name, part.replace(/^## .+\n+/, "").trim());
    else if (fence) head[head.length - 1] += part;
    else head.push(part);
    if ((part.match(/^```/gm) ?? []).length % 2) fence = !fence;
  }
  const links = config.links.map(([name, url]) => `[${name}](${url})`).join(" · ");
  tail.set("Author", `**${config.author}**, ${config.role}\n\n${links}`);
  if (tail.has("License")) tail.set("License", licenseText(tail.get("License"), license, hasCredits));
  if (!tail.has("Support") && support) tail.set("Support", support.replaceAll("{title}", title));
  const end = LAST.filter((name) => tail.has(name)).map((name) => `## ${name}\n\n${tail.get(name)}\n`);
  return `${head.join("").trimEnd()}\n\n${end.join("\n")}`.replace(/\n{3,}/g, "\n\n");
}

function commands(dir) {
  const found = [];
  const tracked = git(dir, "ls-files").split("\n");
  const near = (name) => tracked.filter((path) => (typeof name === "string" ? basename(path) === name : name.test(basename(path))) && path.split("/").length <= 3);
  const at = (path) => (dirname(path) === "." ? "" : `cd ${dirname(path)} && `);
  const wanted = ["dev", "start", "serve", "verify", "check", "build", "typecheck", "lint", "test", "test:unit", "test:browser", "test:e2e"];
  for (const path of near("package.json")) {
    const scripts = JSON.parse(read(join(dir, path))).scripts ?? {};
    found.push(`- \`${at(path)}npm ${existsSync(join(dir, dirname(path), "package-lock.json")) ? "ci" : "install"}\``);
    for (const name of wanted) if (scripts[name]) found.push(`- \`${at(path)}npm run ${name}\`: \`${scripts[name].replaceAll("`", "'")}\``);
  }
  for (const [name, command] of [
    ["composer.json", "composer install"],
    ["artisan", "php artisan test"],
    ["requirements.txt", "pip install -r requirements.txt"],
    ["pom.xml", "mvn verify"],
    ["gradlew", "./gradlew build"],
    [/\.sln$/, "dotnet build"],
  ])
    for (const path of near(name)) found.push(`- \`${at(path)}${command}\``);
  for (const path of near(/^(?:docker-)?compose\.ya?ml$/)) found.push(`- \`${at(path)}docker compose up\``);
  if (!found.length && tracked.includes("index.html")) found.push("- No build step. Serve the folder with any static server, for example `python3 -m http.server`.");
  return [...found, "", "The steps in full, with what they need, are under Getting Started in [README.md](README.md)."].slice(found.length ? 0 : 1);
}

/* Markdown that a project's own formatter has aligned still counts as the same text. */
export function same(path, one, two) {
  if (one === two) return true;
  if (!path.endsWith(".md")) return false;
  const plain = (text) => text.replace(/^\|.*\|$/gm, (row) => row.replace(/-{3,}/g, "---").replace(/\s+/g, " ")).replace(/\n{2,}/g, "\n").trim();
  return plain(one) === plain(two);
}

export function visible(dir) {
  return new Set(git(dir, "ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0").filter((path) => path && existsSync(join(dir, path))));
}

export function markdownIn(dir, folder) {
  const from = join(dir, folder);
  return [...visible(dir)]
    .filter((path) => path.startsWith(`${folder}/`))
    .map((path) => path.slice(folder.length + 1))
    .filter((name) => name.endsWith(".md") && name !== "README.md" && !/^(readme|media)\//.test(name))
    .sort()
    .map((name) => [name, read(join(from, name)).match(/^# (.+)$/m)?.[1] ?? basename(name, ".md")]);
}

const rules = (dir) =>
  [
    "## Shared rules",
    "",
    "The same in every repository of the owner. Their source is `standard/` in [dawidolko/dawidolko](https://github.com/dawidolko/dawidolko/tree/main/standard).",
    "",
    "- Code, file names, commits and docs are in English. Visible texts live in the language files, with the same keys in every language, where the project has them.",
    "- A source file opens with one block comment that says what it is for. No other comments unless the reason cannot be read from the code, and then as a block.",
    "- Never invent a number, a review, a client or a source. An unknown value stays empty.",
    "- Never commit a secret. Keys come from the environment.",
    "- A change that a user can see updates `README.md`, `CHANGELOG.md` and the docs in the same commit.",
    "- Interface: WCAG 2.2 AA, no sideways scroll at 320 px, reduced motion respected. Look at real pictures before calling it done (skill `ui-review`).",
    "- Commits are short, in the imperative, and carry no trailers of tools.",
    `- Skills for this repository: ${skillsOf(dir)}.`,
  ].join("\n");

function skillsOf(dir) {
  const own = existsSync(join(dir, ".claude/skills")) ? readdirSync(join(dir, ".claude/skills")).filter((name) => !name.startsWith(".")) : [];
  return [...new Set([...readdirSync(join(HERE, "skills")), ...own])]
    .sort()
    .map((name) => `\`${name}\``)
    .join(", ");
}

function releases(repo) {
  try {
    return JSON.parse(
      execFileSync("gh", ["api", `repos/${config.owner}/${repo}/releases?per_page=50`], { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] }),
    ).filter((item) => !item.draft);
  } catch {
    return [];
  }
}

function changelog(repo) {
  const list = releases(repo).map((item) => {
    const body = (item.body ?? "").replace(/\r/g, "").replace(/^#{1,3} /gm, "### ").replace(new RegExp(`${EMOJI}\\s*`, "gu"), "").trim();
    return `## ${item.tag_name.replace(/^v(?:er)?\.?(?=\d)/i, "")} (${item.published_at.slice(0, 10)})\n\n${body || "First release."}\n`;
  });
  if (!list.length) return "";
  return `# Changelog\n\nWhat changed for the people who use the project. Versions follow [SemVer](https://semver.org).\n\n## Unreleased\n\n${list.join("\n")}`;
}

function describe(dir) {
  const repo = basename(dir);
  const project = projects.get(repo);
  const text = read(join(dir, "README.md"));
  return {
    repo,
    title: project?.title ?? text.match(/^# (.+)$/m)?.[1] ?? repo,
    summary: project?.summary ?? "",
    stack: project?.stack ?? [],
    live: project?.live && !/youtu/.test(project.live) ? project.live : "",
  };
}

const SUPPORT =
  "If {title} was useful to you, you can support further work through [GitHub Sponsors](https://github.com/sponsors/dawidolko) or [Buy Coffee](https://buycoffee.to/dawidolko).";

function files(dir) {
  const about = describe(dir);
  const tracked = new Set(git(dir, "ls-files").split("\n"));
  const wanted = new Map();
  const add = (name, text) => text && wanted.set(name, text.endsWith("\n") ? text : `${text}\n`);
  const own = config.ownReadme.includes(about.repo);
  const shown = visible(dir);
  const agentsShown = shown.has("AGENTS.md") || !existsSync(join(dir, "AGENTS.md"));

  if (!own && !config.longReadme.includes(about.repo)) {
    const support = about.live && !config.noSupport.includes(about.repo) ? SUPPORT : "";
    add(
      "README.md",
      readme(read(join(dir, "README.md")), {
        license: read(join(dir, "LICENSE")),
        hasCredits: tracked.has("CREDITS.md"),
        support,
        title: about.title,
      }),
    );
  }

  const agents =
    read(join(dir, "AGENTS.md")) ||
    [
      `# ${about.title}`,
      "",
      [about.summary && `${about.summary}.`, about.stack.length && `Built with ${about.stack.join(", ")}.`, about.live && `Live at ${about.live}.`]
        .filter(Boolean)
        .join(" ") || "See `README.md`.",
      "",
      "## Commands",
      "",
      ...commands(dir),
    ].join("\n");
  add("AGENTS.md", block(agents, rules(dir)));
  if (!existsSync(join(dir, "CLAUDE.md"))) add("CLAUDE.md", "@AGENTS.md");

  if (!existsSync(join(dir, "CHANGELOG.md"))) add("CHANGELOG.md", changelog(about.repo));
  if (!existsSync(join(dir, "SECURITY.md")))
    add(
      "SECURITY.md",
      `# Security\n\nFound a weakness in ${about.title}? Please do not open a public issue. Use [Report a vulnerability](https://github.com/${config.owner}/${about.repo}/security/advisories/new) on GitHub and say what you did, what happened and which version or address it was.\n\nOnly the newest version on the default branch is looked after.`,
    );
  if (!existsSync(join(dir, "CONTRIBUTING.md")))
    add(
      "CONTRIBUTING.md",
      `# Contributing\n\nCorrections and ideas are welcome.\n\n1. For anything larger than a small fix, open an issue first.\n2. The commands and the rules of the code are in ${agentsShown ? "[AGENTS.md](AGENTS.md)" : "[README.md](README.md)"}; they are the same for people and for tools.\n3. Run the checks named there before a pull request.\n4. A change that a user can see comes with its line in [CHANGELOG.md](CHANGELOG.md).`,
    );
  if (!existsSync(join(dir, ".editorconfig")))
    add(
      ".editorconfig",
      "root = true\n\n[*]\ncharset = utf-8\nend_of_line = lf\ninsert_final_newline = true\ntrim_trailing_whitespace = true\nindent_style = space\nindent_size = 2\n\n[*.{php,py,java,kt,cs}]\nindent_size = 4\n\n[*.md]\ntrim_trailing_whitespace = false\n\n[Makefile]\nindent_style = tab",
    );

  const before = read(join(dir, ".docs/README.md"));
  const written = before.includes(START) ? before.slice(0, before.indexOf(START)) + before.slice(before.indexOf(END)) : before;
  const pages = [...markdownIn(dir, ".docs").filter(([name]) => !written.includes(`(${name})`)).map(([name, title]) => `- [${title}](${name})`), ...markdownIn(dir, "docs").filter(([name]) => !written.includes(`docs/${name})`)).map(([name, title]) => `- [${title}](../docs/${name})`)];
  const index = [
    "| What | Where |",
    "| --- | --- |",
    "| What it is and how to run it | [README.md](../README.md) |",
    agentsShown && "| Rules and commands | [AGENTS.md](../AGENTS.md) |",
    "| What changed | [CHANGELOG.md](../CHANGELOG.md) |",
    `| Longer guides | [Wiki](https://github.com/${config.owner}/${about.repo}/wiki) |`,
    about.live && `| The live site | ${about.live} |`,
    pages.length && "\nPages:\n",
    ...pages,
  ]
    .filter(Boolean)
    .join("\n");
  add(".docs/README.md", block(before || `# ${about.title}: documentation`, index));

  for (const name of readdirSync(join(HERE, "skills"))) {
    const to = `.claude/skills/${name}/SKILL.md`;
    const mine = read(join(dir, to));
    const master = read(join(HERE, "skills", name, "SKILL.md"));
    if (!mine || /standard\/standard\.mjs|dawidolko\/data\/projects\.json|the way its owner does/.test(mine)) add(to, master);
  }

  for (const [name, source] of Object.entries(config.shared))
    for (const path of tracked) if (basename(path) === name && !path.startsWith("dist/")) add(path, read(join(PROFILE, source)));

  return wanted;
}

const SOURCE = /\.(?:m?[jt]sx?|vue|svelte|astro|css|scss|php|py|java|kt|cs|dart)$/;
const FOREIGN = /(?:^|\/)(?:node_modules|vendor|dist|build|public|static|assets|wp-content|wwwroot|migrations|generated|\.next)\//;

function notes(dir) {
  const list = [];
  const text = readme(read(join(dir, "README.md")));
  if (!/docs\/readme\/(share-)?banner\./.test(text) && !config.ownReadme.includes(basename(dir))) list.push("README without the banner");
  if (!/^## Getting Started/m.test(text) && !config.ownReadme.includes(basename(dir))) list.push("README without Getting Started");
  if (!existsSync(join(dir, "LICENSE")) && !config.ownReadme.includes(basename(dir))) list.push("no LICENSE");
  const source = git(dir, "ls-files").split("\n").filter((path) => SOURCE.test(path) && !FOREIGN.test(path));
  const bare = source.filter((path) => {
    const head = read(join(dir, path)).slice(0, 400).replace(/^(?:<\?php|#!.*|---|<script[^>]*>|<template>|'use client';?|"use client";?|\s)+/, "");
    return !/^(?:\/\*|<!--|"""|'''|\{\/\*)/.test(head);
  });
  if (bare.length) list.push(`${bare.length} of ${source.length} source files without a header comment`);
  return list;
}

function blocked(dir) {
  const branch = git(dir, "branch", "--show-current");
  let main = "main";
  try {
    main = git(dir, "symbolic-ref", "--short", "refs/remotes/origin/HEAD").replace("origin/", "");
  } catch {}
  if (branch !== main) return `on the branch ${branch}`;
  return git(dir, "status", "--porcelain") ? "uncommitted changes" : "";
}

function run() {
  const [action = "check", ...names] = process.argv.slice(2);
  if (!["check", "sync"].includes(action)) throw new Error("Use check or sync.");
  const all = readdirSync(ROOT).filter((name) => !name.startsWith("_") && existsSync(join(ROOT, name, ".git")));
  let open = 0;
  for (const name of names.length ? names.map((path) => basename(resolve(path))) : all) {
    if (config.skip[name]) {
      if (names.length) console.log(`${name}: skipped, ${config.skip[name]}`);
      continue;
    }
    const dir = join(ROOT, name);
    const differ = [...files(dir)].filter(([path, text]) => !same(path, read(join(dir, path)), text)).map(([path]) => path);
    const why = blocked(dir);
    if (action === "sync" && !why) {
      const next = files(dir);
      for (const path of differ) put(dir, path, next.get(path));
    }
    const done = action === "sync" && !why;
    const rest = notes(dir);
    if (!done && differ.length) open += 1;
    console.log(
      `${name}: ${differ.length ? `${done ? "written" : "differs"} ${differ.join(", ")}` : "in shape"}${why && action === "sync" ? ` (not written: ${why})` : ""}${rest.length ? `\n    by hand: ${rest.join("; ")}` : ""}`,
    );
  }
  process.exitCode = open ? 1 : 0;
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? "").href) run();
