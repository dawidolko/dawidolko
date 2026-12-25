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

## Pictures of shared links

A link to any project shows the project itself above one black band: its logo and name on the left, its address on dawidolko.pl on the right. `share/share.mjs` draws these pictures, and `share/jobs.json` lists them for every project. The paths in the list start in the folder that holds all checkouts:

```bash
cd ..
export PLAYWRIGHT=/path/to/playwright-core/index.mjs CHROME=/path/to/chrome-headless-shell
node dawidolko/standard/share/share.mjs dawidolko/standard/share/jobs.json              # all of them
node dawidolko/standard/share/share.mjs dawidolko/standard/share/jobs.json Citymatch    # one project
```

- The live site is photographed, so draw a picture after the deployment, look at it, then commit it in the project under the name that `og:image` already has. The `og:image:alt` says what is seen.
- A site with a picture for every page has one entry with `site`; the script finds the pages in the sitemap.
- Keep a file under 600 kB. A larger png is mostly a photograph: fewer colours (`magick in.png -colors 256 out.png`) or a jpg.
- The project pages of dawidolko.pl have their own list, made by `scripts/share-pictures.mjs` there. ReelCut draws its cards with `scripts/shots.mjs og`, and the band is added with `image`.
- The banner of a repository on GitHub (Settings, Social preview) is the same job with `"repo": true`, 1280 by 640. GitHub has no API for it, so it is uploaded by hand. The wiki of each project keeps a copy in `images/banner.jpg`.

## Sections of a README, in this order

Features, Screenshots, the sections that only this project needs, Technology Stack, Getting Started, Accessibility, Project Structure, Deployment, Support, Credits, License, Author. No emoji in headings, no rules between sections. `check` names a README without a banner or without Getting Started.

## Code

English names, one block comment at the top of a source file that says what it is for, no other comments unless the reason cannot be read from the code. `check` counts the files without that comment.

## Exceptions

The long course documentation of the older projects (`longReadme` in `config.json`) stays word for word: `sync` leaves those README files alone. Markdown aligned by a project's own formatter counts as the same text.

The others are listed with a reason in `config.json`: archived repositories, the thesis, private ones and the profile itself.
