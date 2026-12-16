# Changelog

All notable changes to the website and its tooling are listed here, newest first, in the
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) format.

## [Unreleased]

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
