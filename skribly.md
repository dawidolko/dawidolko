---
layout: default
title: Skribly — developer tools for AI coding agents
description: Skribly is a private, non-commercial project of five developers from Rzeszów — a family of developer tools for planning work and building software with AI coding agents.
permalink: /skribly/
---

<p align="center">
  <picture><source media="(prefers-color-scheme: dark)" srcset="/img/skribly/skribly-logo-lockup-dark.svg"><img src="/img/skribly/skribly-logo-lockup.svg" alt="Skribly" width="320"></picture>
</p>

<p align="center"><strong>Ink and rubric.</strong> Tools for planning work and building software with AI agents — designed as one family.</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-in%20active%20development-14171D?style=for-the-badge" alt="In active development">
  <a href="https://www.linkedin.com/in/dawidolko/"><img src="https://img.shields.io/badge/Follow%20the%20progress-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="Follow on LinkedIn"></a>
</p>

---

## Why Skribly

Skribly is built by **Dawid Olko**, **[Piotr Smoła](https://github.com/PiotrSmola)**, **[Michał Pilecki](https://github.com/Prawy126)**, **[Konrad Pluta](https://github.com/g00staw)** and **[Mateusz Olko](https://github.com/OlkoMateusz)** — five developers from Rzeszów.

A medieval scribe — *skryba* in Polish, the word behind our name — copied texts by hand, in black ink, with red rubrics marking what mattered. That is the idea behind the brand: careful, readable work where the important things stand out. Everything under the Skribly name is built the same way — documented, accessible, tested, and meant to keep running after the demo.

Skribly is a private project I build with four friends. It is an open ecosystem of developer tools, integrations and apps for people who work with AI coding agents, built on shared foundations. It is non-commercial: nothing is sold, it has no clients and offers no services. Three apps do the work — Skribly Agent and agent-skills, both released and open source under the MIT licence on **[github.com/skribly](https://github.com/skribly)**, and Skribly Tracker, live since 12 December 2026 — and three shared pieces stand behind them: Skribly Core, Skribly UI and Skribly Docs. More pieces joined them: one sign-in for the apps (Skribly ID) and the console of the platform (Skribly Hub), both live, and the templates every new app and site starts from, in development; their repositories open when they are ready.

## The family

### <picture><source media="(prefers-color-scheme: dark)" srcset="/img/skribly/tracker-mark-dark.svg"><img src="/img/skribly/tracker-mark-light.svg" width="28" align="center" alt=""></picture> Skribly Tracker

The **issue tracker** of the family, built on **Node.js, TypeScript and PostgreSQL**: projects, issues with keys such as `SKR-12`, Kanban boards, comments and subtasks — in the browser and inside Skribly Agent. Its REST API v1 has 80 operations, each checked by contract tests against the shared schemas of Skribly Core; it is described in OpenAPI and documented at [docs.skribly.pl](https://docs.skribly.pl). Row-level security in PostgreSQL keeps one organisation's data apart from another's, and the code is split into modules. It is the default tracker in Skribly Agent, and the agent-skills `task` skill supports it as one of six trackers, next to Redmine, Jira, GitHub, GitLab and Linear. The first edition ran on Laravel; its last release, 0.1.27, is now legacy. The Node.js Tracker is live since 12 December 2026 at tracker.skribly.pl, with a sign-in through Skribly ID.

### <picture><source media="(prefers-color-scheme: dark)" srcset="/img/skribly/agent-mark-dark.svg"><img src="/img/skribly/agent-mark-light.svg" width="28" align="center" alt=""></picture> Skribly Agent

A **desktop app for AI coding agents** on macOS, Windows and Linux. Claude Code, Codex, Cursor Agent, Gemini CLI and more run side by side in workspaces, tabs and split panes — and the app shows which agent is working, which one waits for a decision and which one has finished. Version **1.2.0** was released on 5 December 2026 for macOS 12 or newer, Windows 10 or 11 and Linux, with installers at **[agent.skribly.pl](https://agent.skribly.pl)** (or `curl -fsSL https://agent.skribly.pl/install.sh | bash`). It is open source under the MIT licence at **[github.com/skribly/agent](https://github.com/skribly/agent)**, needs no account and sends no telemetry. 13 coding agents and your own commands are supported, and 1.2.0 adds extensions an agent builds from a wish you describe, under the app's guard and with your review at the end.

- Agent states read from the live screen, notifications, sessions restored after a restart and one history of past sessions across agents
- Tasks from Skribly Tracker, Jira, Redmine, GitHub, GitLab and Linear — start one and an agent gets the branch, the task file and the prompt
- A git worktree per agent, pipelines of several agents, review notes written on a diff and sent to an agent, commit proposals without AI trailers
- Security, WCAG and SEO audits and a browser inside the app shared with agents
- A list of the MCP servers of every agent with a connection test, and import and export of your own data
- A `skribly` command and an MCP server that only reads by default and asks in the app before any change
- An inbox of the agents that wait for you, and a board of the tokens used per day, agent and project
- Light, dark and high-contrast themes from Skribly UI and the same accessibility switches as the Skribly sites

<p align="center">
  <img src="/img/skribly/agent-workflow-dashboard.jpg" width="900" alt="Skribly Agent — dashboard">
</p>

<p align="center">
  <img src="/img/skribly/agent-workflow-agents.jpg" width="900" alt="Skribly Agent — agents in split panes">
</p>

### <picture><source media="(prefers-color-scheme: dark)" srcset="/img/skribly/skills-mark-dark.svg"><img src="/img/skribly/skills-mark-light.svg" width="28" align="center" alt=""></picture> agent-skills

A library of **60 portable skills** — task workflow, commits, reviews, backend and end-to-end tests, PageSpeed, security and WCAG audits, migrations, Docker, CI, decision records and more — with **one installer for 15 coding agents**, among them Claude Code, Codex, Cursor, Gemini CLI, OpenCode, GitHub Copilot and Antigravity. Each skill carries the fields of the open Agent Skills specification. The current version is **0.4.0** (5 December 2026), open source under the MIT licence at **[github.com/skribly/agent-skills](https://github.com/skribly/agent-skills)**, with the catalogue at **[skills.skribly.pl](https://skills.skribly.pl)**. Install it with `npx github:skribly/agent-skills init`, or as a plugin for Claude Code, Codex and Gemini CLI.

- **Adapts to each project** through a project profile
- **Learns:** confirmed lessons are kept per project
- **Cheap on tokens:** tool output is condensed before an agent reads it — a 455 KB Lighthouse report becomes 754 bytes
- **Safe by default:** a risky step waits for your OK, and commits carry no AI trailers
- **Works anywhere:** it works in any repository, with no account and no npm package

### <picture><source media="(prefers-color-scheme: dark)" srcset="/img/skribly/core-mark-dark.svg"><img src="/img/skribly/core-mark-light.svg" width="28" align="center" alt=""></picture> Skribly Core

The **shared contracts** of the family and the **server kit** the apps are built on, written in TypeScript. The contracts are the Tracker API schemas and client, webhook signing and verification, a catalogue of events in the CloudEvents format and an app registry. The server kit gives each app database access that keeps every organisation's data apart, events, the HTTP layer, an MCP layer, seeds and test helpers; Skribly Tracker already runs on it. An independent review of the server kit in November 2026 found 19 problems, and all 19 are closed. Version 0.3.0 is released inside the project and is not published as a package; the server kit for new apps is in development.

### <picture><source media="(prefers-color-scheme: dark)" srcset="/img/skribly/ui-mark-dark.svg"><img src="/img/skribly/ui-mark-light.svg" width="28" align="center" alt=""></picture> Skribly UI

The **design system**: design tokens, plain CSS classes that work on any page, 275 React components in 26 groups built on React Aria, the app shell the apps are laid out with, and the Astro site kit behind skribly.pl, docs.skribly.pl and ui.skribly.pl. It has light, dark and high-contrast themes and a brand section with the marks of the family, and it is built to WCAG 2.2 AA as a target. The current version is 0.3.0, and the live gallery is at **[ui.skribly.pl](https://ui.skribly.pl)**.

### <picture><source media="(prefers-color-scheme: dark)" srcset="/img/skribly/docs-mark-dark.svg"><img src="/img/skribly/docs-mark-light.svg" width="28" align="center" alt=""></picture> Skribly Docs

The **documentation** at **[docs.skribly.pl](https://docs.skribly.pl)**, in English and Polish: installing and using Skribly Agent, agent-skills and Skribly Tracker, the Tracker REST API reference, and the Core and UI packages. It documents only what exists and marks everything else as planned.

### <picture><source media="(prefers-color-scheme: dark)" srcset="/img/skribly/newsletter-mark-dark.svg"><img src="/img/skribly/newsletter-mark-light.svg" width="28" align="center" alt=""></picture> Skribly Newsletter

A free **daily digest of AI news for developers**, in Polish or English, at **[newsletter.skribly.pl](https://newsletter.skribly.pl)**. Every item comes with its source and there are no ads.

The sites of the family share one header, one page layout and one accessibility panel, and are in English and Polish where they have text to read.

## The public sites

| Address | What is there |
| --- | --- |
| [skribly.pl](https://skribly.pl) | The home of the ecosystem; the downloads lead to agent.skribly.pl |
| [agent.skribly.pl](https://agent.skribly.pl) | The site of Skribly Agent, with the installers of version 1.2.0 |
| [skills.skribly.pl](https://skills.skribly.pl) | The agent-skills catalogue: all 60 skills, with filters |
| [docs.skribly.pl](https://docs.skribly.pl) | Documentation in English and Polish |
| [ui.skribly.pl](https://ui.skribly.pl) | The Skribly UI gallery and the brand marks |
| [newsletter.skribly.pl](https://newsletter.skribly.pl) | A daily AI digest for developers, in Polish or English |
| [projects.skribly.pl](https://projects.skribly.pl) | What each project of the team is, what it is made of and where it stands |
| [status.skribly.pl](https://status.skribly.pl) | The state of the public sites, checked on a schedule |
| [trust.skribly.pl](https://trust.skribly.pl) | Security reports, personal data, accessibility and licences |
| [tools.skribly.pl](https://tools.skribly.pl) | The tools that are live today, each with its status |
| [dc.skribly.pl](https://dc.skribly.pl) | Forwards to the Skribly Discord server |
| [github.com/skribly](https://github.com/skribly) | The open-source code of Skribly Agent and agent-skills |

## What went live and what is next

These pieces are live since 12 December 2026 on the Skribly server: [id](https://id.skribly.pl) creates an account, [tracker](https://tracker.skribly.pl) and [hub](https://hub.skribly.pl) sign in with it, and [api](https://api.skribly.pl) answers with its manifest. [Feedback](https://feedback.skribly.pl) is still in development and shows its plan.

- **Skribly ID** — one sign-in for the Skribly apps: OpenID with passkeys, organisations and scoped tokens.
- **Skribly API** — the public API host of the ecosystem, one address for the REST APIs of the apps, and later the gateway to their MCP servers.
- **Skribly Hub** — the console of the platform: every app and repository with its version and its checks.
- **Skribly Feedback** — the public roadmap of Skribly, where people vote on ideas linked to Tracker issues; its plan is written.
- **App and site templates** — the starting point of every new Skribly app (Next.js on the server kit of Skribly Core) and every new site (Astro on the site kit of Skribly UI).

## How they fit together

<p align="center">
  <img src="/img/skribly/ecosystem.svg" width="100%" alt="The Skribly project: three apps (Skribly Agent 1.2.0 and agent-skills 0.5.0, both released and open source, and Skribly Tracker on Node.js, live since December 2026), the shared pieces (Skribly Core 0.3.0 with the server kit, Skribly UI, Skribly Docs and the templates), the pieces added in December 2026 (Skribly ID, Skribly API and Skribly Hub live, Skribly Feedback in development), how a task flows from the Tracker through the Agent and agent-skills to a reviewed commit, the twelve public addresses, skills.skribly.pl and the public GitHub organisation included, and the five authors: Dawid Olko, Piotr Smoła, Michał Pilecki, Konrad Pluta and Mateusz Olko">
</p>

A task comes from **Skribly Tracker** or another tracker such as Jira, Redmine or GitHub. **Skribly Agent** turns it into a branch, a task file and an agent session; the agents work with **agent-skills** for tests, audits, documentation and clean commits, and a person reviews the change before it is committed. **Skribly Core** holds the shared contracts and the server kit the Tracker runs on, **Skribly UI** the look of the apps and the sites, and **Skribly Docs** the explanations, and **Skribly Newsletter** brings a daily AI digest to your inbox. **Skribly ID** gives the apps one sign-in, **Skribly API** one address for their APIs and **Skribly Hub** one console for all of them; all three are live since 12 December 2026.

## Status

Released: **Skribly Agent 1.2.0** and **agent-skills 0.5.0**, both open source under the MIT licence, and Skribly Core 0.3.0 and Skribly UI 0.3.0 inside the project. The website **[skribly.pl](https://skribly.pl)**, the site of the Agent **[agent.skribly.pl](https://agent.skribly.pl)**, the skills catalogue **[skills.skribly.pl](https://skills.skribly.pl)**, the documentation **[docs.skribly.pl](https://docs.skribly.pl)**, the design system **[ui.skribly.pl](https://ui.skribly.pl)**, the newsletter **[newsletter.skribly.pl](https://newsletter.skribly.pl)** and the sites listed above are public. Live since 12 December 2026: Skribly Tracker on Node.js, Skribly ID, Skribly API and Skribly Hub. In development: Skribly Feedback, the MCP gateway and the templates; their repositories stay private until each part is ready. Questions go to **contact@dawidolko.pl**.

<p align="center"><a href="/">← Back to the profile</a></p>
