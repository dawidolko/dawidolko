/* Tests of the README rules in standard.mjs: names of sections, links to them, code blocks, licence, author, repeatability, and of the docs index. */
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdirSync, mkdtempSync, readFileSync, symlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { headingName, licenseText, markdownIn, put, readme, same } from "./standard.mjs";

const MIT = "MIT License\n\nCopyright (c) 2026 Dawid Olko\n";
const SAMPLE = `# App

**[Live](https://x.test)** · [Pictures](#️-screenshots) · [Start](#-getting-started)

---

## 🎯 Key Features

- 🧭 **Map** — shows the way
- **List** - shows the rest

## 🖼️ Screenshots

A picture.

## 🚀 Getting Started

\`\`\`bash
## 🎯 not a heading
---
- **not** — a feature
\`\`\`

## 📄 License

MIT © [Dawid Olko](https://dawidolko.pl) Fonts and other third-party material keep their own licences, listed in [CREDITS.md](CREDITS.md).

---

## 🚢 Deployment

By a push.
`;

test("a heading loses its emoji and gets the common name", () => {
  assert.equal(headingName("🎯 Key Features"), "Features");
  assert.equal(headingName("🖼️ Screenshots"), "Screenshots");
  assert.equal(headingName("Stack"), "Technology Stack");
  assert.equal(headingName("🧮 The Pace Calculator"), "The Pace Calculator");
  assert.equal(headingName("404 and other errors"), "404 and other errors");
});

test("links to sections follow their new names", () => {
  const out = readme(SAMPLE, { license: MIT, hasCredits: true });
  assert.match(out, /\[Pictures\]\(#screenshots\)/);
  assert.match(out, /\[Start\]\(#getting-started\)/);
});

test("a link that was already broken by a lost emoji is mended", () => {
  assert.match(readme("# App\n\n[Pictures](#-screenshots)\n\n## Screenshots\n\nOne.\n"), /\(#screenshots\)/);
});

test("code blocks stay as they were", () => {
  assert.ok(readme(SAMPLE, { license: MIT }).includes("## 🎯 not a heading\n---\n- **not** — a feature\n"));
});

test("licence and author close the page, once each", () => {
  const out = readme(SAMPLE, { license: MIT, hasCredits: true, support: "Support {title}.", title: "App" });
  assert.deepEqual(
    [...out.replace(/^```[\s\S]*?^```/gm, "").matchAll(/^## (.+)$/gm)].map((found) => found[1]),
    ["Features", "Screenshots", "Getting Started", "Deployment", "Support", "License", "Author"],
  );
  assert.match(out, /\[MIT\]\(LICENSE\) © \[Dawid Olko\]\(https:\/\/dawidolko\.pl\)\. Fonts and other/);
  assert.match(out, /Support App\./);
  assert.ok(out.includes("- **Map**: shows the way\n- **List**: shows the rest"));
});

test("a second run changes nothing", () => {
  const options = { license: MIT, hasCredits: true, support: "Support {title}.", title: "App" };
  const once = readme(SAMPLE, options);
  assert.equal(readme(once, options), once);
});

test("a licence that is not plain MIT of the owner keeps its words", () => {
  const other = "MIT. Copyright (c) 2020 Someone and Copyright (c) 2024 Dawid Olko, see [LICENSE](LICENSE).";
  assert.equal(licenseText(other, "MIT License\n\nCopyright (c) 2020 Someone\n", true), other);
  const partial = "MIT © [Dawid Olko](https://dawidolko.pl) for the code. The photos keep their own licences.";
  assert.equal(licenseText(partial, MIT, true), partial);
});

test("a file is written inside the checkout and never through a link", () => {
  const base = mkdtempSync(join(tmpdir(), "standard-"));
  mkdirSync(join(base, "repo"));
  mkdirSync(join(base, "other"));
  put(join(base, "repo"), ".docs/README.md", "text");
  assert.equal(readFileSync(join(base, "repo/.docs/README.md"), "utf8"), "text\n");
  symlinkSync(join(base, "other"), join(base, "repo/.claude"));
  symlinkSync(join(base, "other/new.md"), join(base, "repo/SECURITY.md"));
  assert.throws(() => put(join(base, "repo"), ".claude/skills/a/SKILL.md", "x"), /leads out/);
  assert.throws(() => put(join(base, "repo"), "SECURITY.md", "x"));
});

test("Markdown aligned by a formatter is the same text, other words are not", () => {
  const one = "| A | B |\n| --- | --- |\n| x | y |\nend";
  assert.ok(same("a.md", one, "\n| A   | B   |\n| --- | --- |\n\n| x   | y   |\n\nend\n"));
  assert.ok(!same("a.md", one, one.replace("y", "z")));
  assert.ok(!same("a.js", "a\n\nb", "a\nb"));
});

test("the docs index lists tracked and new files, never ignored ones", () => {
  const repo = mkdtempSync(join(tmpdir(), "standard-"));
  execFileSync("git", ["init", "-q", repo]);
  mkdirSync(join(repo, "docs/sources"), { recursive: true });
  writeFileSync(join(repo, ".gitignore"), "docs/sources/\ndocs/private.md\n");
  for (const name of ["tracked", "new", "private", "sources/one"]) writeFileSync(join(repo, `docs/${name}.md`), `# Page ${name}\n`);
  execFileSync("git", ["-C", repo, "add", ".gitignore", "docs/tracked.md"]);
  assert.deepEqual(markdownIn(repo, "docs"), [
    ["new.md", "Page new"],
    ["tracked.md", "Page tracked"],
  ]);
  assert.deepEqual(markdownIn(repo, ".docs"), []);
});
