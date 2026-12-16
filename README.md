# MR-HUB website

[![CI](https://github.com/multiRH/MR-HUB/actions/workflows/ci.yml/badge.svg)](https://github.com/multiRH/MR-HUB/actions/workflows/ci.yml)
[![Docs](https://img.shields.io/badge/docs-developer-blue?logo=readthedocs&logoColor=white)](https://multirh.github.io/MR-HUB/dev/)
[![Python](https://img.shields.io/badge/python-3.12%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Development repository of the **Multi-Research-HUB (MR-HUB)** website: <https://multirh.github.io/MR-HUB/>

MR-HUB is a research group from El Salvador that builds low-cost IoT sensing, data platforms and machine learning
for environmental monitoring. This repository holds the website's pages, the publication data, a small Python
package that keeps the publication lists up to date, tests, and the automation that publishes the site.

**Developer documentation:** <https://multirh.github.io/MR-HUB/dev/>

## For group members (short version)

You can change the website from your browser, without installing anything:

1. Open the page's file in [`docs/`](docs/) on GitHub (home: `docs/index.md`, research: `docs/research/`,
   team: `docs/about.md`) and click the pencil icon.
2. Edit the text (Markdown) and choose **Create a new branch and start a pull request**.
3. To add or correct a publication, edit [`content/publications.yaml`](content/publications.yaml) instead: the
   publication lists are generated from it.
4. After the pull request is merged, the website updates itself within a few minutes.
5. New papers are found automatically every month and proposed as a pull request.

Details: [Editing guide](https://multirh.github.io/MR-HUB/dev/editing-guide/).

## Quick start (developers)

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv sync                                   # install pinned dependencies
uv run pre-commit install                 # checks on every commit
uv run mkdocs serve                       # preview the website at http://127.0.0.1:8000
uv run python main.py update              # add new publications from OpenAlex, re-render the pages
uv run python main.py classify            # sort publications into research areas (keyword rules; --check to test them)
uv run python main.py summarize           # rewrite the research-area texts (LLM, needs OPENROUTER_API_KEY)
uv run python main.py translate           # translate changed pages into Spanish (LLM, needs OPENROUTER_API_KEY)
uv run python main.py render              # re-render the generated sections after editing content/
uv run python main.py images              # shrink photos, write card thumbnails
uv run python main.py build               # strict build: website -> site/, developer docs -> site/dev/
uv run python -m pytest                   # tests (no network needed)
```

## How it works

- Pages are Markdown in `docs/`, built with [MkDocs](https://www.mkdocs.org/) and
  [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/).
- Publications live once in `content/publications.yaml`. `main.py render` writes them into the publication page,
  each research page and the home page (figures and latest papers), between `<!-- BEGIN/END generated -->` markers.
- `main.py update` asks [OpenAlex](https://openalex.org) for works co-authored by all members (matched by ORCID),
  adds new DOIs, fetches their abstracts and keywords (OpenAlex, Crossref, publisher pages) and sorts them into
  research areas with keyword rules from `content/group.yaml` (no language model).
  It runs monthly and on demand in GitHub Actions and opens a pull request.
- `main.py summarize` writes each research area's introduction (motivation, methods, implementation, results) from
  the abstracts, on demand, as a pull request for review.
- The site is also in Spanish (`/es/`, language switch in the header). `main.py translate` translates the pages
  whose English changed with a language model, on demand; publication titles stay as published.
- Every push to `main` builds the website and the developer docs and publishes both on GitHub Pages.

## Structure

```text
main.py                     entry point: update, render, build
src/mr_hub/                 Python package: core/ (settings), data/ (models, YAML store, OpenAlex),
                            publications/ (merge, formatting), research/ (areas, texts),
                            website/ (generated sections, images, build)
content/                    group.yaml (members, areas), publications.yaml, abstracts.yaml
prompts/                    prompt for the language model (area texts)
docs/                       website pages; stylesheets/extra.css holds the theme,
                            javascripts/ the publication filter and chart (Plotly)
devdocs/                    developer documentation (Read the Docs theme)
tests/                      pytest suite
mkdocs.yml, mkdocs.dev.yml  site configurations
.github/workflows/          ci.yml (lint, test, docs), pages.yml (publish), update-content.yml (monthly)
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and the [CHANGELOG](CHANGELOG.md).

## Team

Fernando Arévalo, Omar Otoniel Flores-Cortez and Carlos Pocasangre, together with many researchers.

## License

[MIT](LICENSE)
