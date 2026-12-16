# Changelog

All notable changes to the website and its tooling are listed here, newest first, in the
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) format.

## [Unreleased]

### Research areas sorted by keyword rules, area texts written by a language model (`feature/research-areas`)

#### Added

- `main.py abstracts`: abstracts and keywords from OpenAlex, then Crossref, then the publisher's page the DOI points
  to (`data/web.py`: `citation_*`/`dc.*` meta tags or the text after an "Abstract" heading; respects `robots.txt`,
  skips bot checks). Stored in `content/abstracts.yaml` with their source: 23 of 29 abstracts automatic (LACCEI from
  its page), 2 from the group's earlier page texts, 4 Springer chapters still missing; keywords for 28 of 29.
- `main.py classify [--all | --check]`: sorts publications into one or more research areas with **keyword rules, no
  language model** (`keywords:` per area in `group.yaml`, English and Spanish; title 3 points, keywords 2, abstract 1;
  4 points needed). Only adds areas; the report shows the matching keywords. `--check` compares the rules with the
  areas set by hand (today 25 of 25 identical). `update` sorts new publications this way, so the monthly workflow
  needs no API key.
- `main.py summarize [--area KEY]`: writes the introduction of research-area pages from the abstracts and keywords in
  four paragraphs (motivation, methods, implementation, results) with `anthropic/claude-sonnet-5.5`; on demand, also
  as the workflow *Write research-area texts* (opens a pull request; secret `OPENROUTER_API_KEY`).
- New publication: *Remote Sensing Temporal Study of Mangrove Cover Changes in the Barra de Santiago Reserve*
  (IGARSS 2026), sorted into Mangroves.
- Areas are data: `group.yaml` areas have `description`, `image`, `image_alt`, `icon`, `keywords`; `render` generates
  the area cards on the home and Research pages and creates missing area pages. Developer docs page *Research areas*.
- LLM plumbing for the area texts: one client factory (`core/llm.py`), prompt in `prompts/`, JSON answers validated
  with bounds, usage and cost per call (report line and local `data/llm_usage.csv`), prompt-injection rules. `.env` is
  read from the root (`python-dotenv`).
- Tests with fake models and fake HTTP; an autouse fixture keeps every test offline and key-free; a test fails if the
  keyword rules would add an area people did not choose (115 tests).

#### Changed

- The introductions of the eight research-area pages are rewritten by the language model from the abstracts and
  keywords (first generation; all numbers checked against the sources).
- Four publications match no area (IoT design methodology, social finance on Web3, radiation monitoring, ESP32-CAM
  object size); they stay unassigned for the group to decide.

#### Removed

- The first version of this PR sorted publications with a language model (`anthropic/claude-haiku-5.5`); replaced by
  the keyword rules, which agree with it on every publication. `MRHUB_CLASSIFY_MODEL` is gone.

**OpenRouter usage:** 48 calls, 126,269 tokens (107,888 in / 18,381 out), $0.2276 (source: OpenRouter responses of
this PR's runs: update 1 call, classify --all 29 (the removed LLM sorting), summarize 8 + 2, final summarize of all
areas 8). The keyword rules made no calls. Claude Code tokens are not included.

### Mobile optimization (`redesign` branch)

#### Added

- `main.py images` (`src/mr_hub/website/images.py`): resizes photos to at most 1400 px, converts PNG photos to JPEG
  and writes 800 × 450 thumbnails for the home page cards; running it again changes nothing.
- Tests for the image command, a size limit on committed photos (500 KB) and a check that the home cards use lazy
  thumbnails (59 tests).

#### Changed

- Photos 5.5 MB → 1.9 MB (`cacao.png` 2.5 MB → `cacao.jpg` 99 KB); the home page on a phone loads 1.1 MB instead of
  6 MB and is 40% shorter.
- Images load lazily, with fixed proportions so the text does not jump while they load.
- Phone layout (below 720 px): compact hero with all buttons on the first screen, research cards with the thumbnail
  beside the text, smaller headings and figures, solid header that also colours the browser bar, no hover effects on
  touch screens, long links wrap.
- Descriptive alt text on the research-page photos, and credits written as "Photo: name / Pixabay".

### Redesign and development repository (`redesign` branch)

#### Added

- **Development repository**: Python package `src/mr_hub/` (src layout, managed with uv: `pyproject.toml`,
  `uv.lock`) with the entry point `main.py`:
    - `update`: adds new publications co-authored by all members from OpenAlex (matched by ORCID) to
      `content/publications.yaml`; never changes or removes stored entries.
    - `render`: writes the generated sections from `content/`: the publication list, each research page's list, the
      home page figures and latest papers. `--check` fails if a page is out of date.
    - `build`: strict build of the website (`site/`) and the developer docs (`site/dev/`).
- `content/group.yaml` (members with ORCID iDs, research areas) and `content/publications.yaml` (28 publications
  converted from the old hand-written list, with ResearchGate links and research areas).
- **Developer docs** (MkDocs, readthedocs theme, `devdocs/`, `mkdocs.dev.yml`), published at `/MR-HUB/dev/`:
  overview, editing guide for non-developers, setup, usage, publications, architecture (Mermaid diagram),
  development, API reference (mkdocstrings) and this changelog.
- **Tests** (`tests/`, 53 tests, 99% coverage, no network needed): OpenAlex client and its failures, merging,
  formatting, generated sections, the command line, `main.py` end to end, a strict offline build of both sites, and a
  check that the committed pages match the YAML.
- **pre-commit** (`.pre-commit-config.yaml`): file hygiene, private-key detection, ruff lint and format, `uv-lock`,
  generated-pages check, docs build, pytest.
- **GitHub Actions**: `ci.yml` with jobs `lint`, `test (ubuntu-latest)`, `test (windows-latest)` and `docs`;
  `pages.yml` publishes both sites on pushes to `main`; `update-content.yml` updates publications monthly and on
  demand and opens a pull request.
- Website redesign: home page with hero, key figures, research-area cards and latest publications; research
  overview page; theme stylesheet `docs/stylesheets/extra.css` (logo teal with a lava accent, light header, rounded
  cards, dark mode, phone layout); `site_url`, descriptions, footer navigation, links to GitHub and the developer docs.
- Material `privacy` plugin: web fonts are served from the site, so visitors' browsers do not contact Google.
- README badges (CI, docs, Python, license), `CONTRIBUTING.md`, `CLAUDE.md`, PR template, `.env.example`,
  `.gitattributes` (LF line endings).

#### Changed

- The publication list and the research-page lists are generated from `content/publications.yaml` in one consistent
  style, members in bold, newest first.
- Publishing moves from `mkdocs gh-deploy` to GitHub Actions (repository setting: Pages source "GitHub Actions").

#### Removed

- `__archive/` (old drafts of the News and Conferences pages; still in the git history).
- `.idea/` from the repository (personal IDE settings; now ignored). `.tmp/` is ignored too.

**LLM usage:** none; the website and its tools make no LLM calls. Claude Code tokens are not included.
