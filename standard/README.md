# The standard of my repositories

Every project keeps its own look and technology. Everything around the code has one shape, so that a person or a tool that knows one repository finds its way in all of them. `standard.mjs` checks that shape and writes the shared parts.

```bash
node standard/standard.mjs check                 # every checkout beside this one, changes nothing
node standard/standard.mjs check Obwodnik        # one of them
node standard/standard.mjs sync Obwodnik         # writes the files; look at the diff, then commit
node --test standard/standard.test.mjs
```

`sync` never touches a checkout that has uncommitted changes or is not on its default branch.

## What each repository has

| File | What it holds | Who writes it |
| --- | --- | --- |
| `README.md` | banner, one sentence, badges, links, then the sections below | by hand; `sync` evens out the names of sections, the links to them, the licence line and the author |
| `AGENTS.md` | what the project is, its own rules, its commands | by hand; the block between the markers comes from here |
| `CLAUDE.md` | `@AGENTS.md`, nothing else | `sync`, when missing |
| `CHANGELOG.md` | what changed for users, by version | by hand; the first one is made from the GitHub releases |
| `SECURITY.md`, `CONTRIBUTING.md`, `.editorconfig` | the same text everywhere | `sync`, when missing |
| `.docs/README.md` | the index of the documentation | the block between the markers comes from here |
| `.claude/skills/` | `repo-standard`, `release`, `ui-review`, and the project's own skills | the three from `skills/`, the rest by hand |
| `docs/readme/` | banner and screenshots | by hand |
| accessibility panel, support button | copies of `a11y/` and `shared/support/` | `sync` |

## Sections of a README, in this order

Features, Screenshots, the sections that only this project needs, Technology Stack, Getting Started, Accessibility, Project Structure, Deployment, Support, Credits, License, Author. No emoji in headings, no rules between sections. `check` names a README without a banner or without Getting Started.

## Code

English names, one block comment at the top of a source file that says what it is for, no other comments unless the reason cannot be read from the code. `check` counts the files without that comment.

## Exceptions

The long course documentation of the older projects (`longReadme` in `config.json`) stays word for word: `sync` leaves those README files alone. Markdown aligned by a project's own formatter counts as the same text.

The others are listed with a reason in `config.json`: archived repositories, the thesis, private ones and the profile itself.
