# CLAUDE.md

Development repository of the MR-HUB research group website (MkDocs + Material), published on GitHub Pages
together with developer docs (readthedocs theme) under `/dev/`.

## Commands

```bash
uv sync
uv run python main.py update | abstracts | classify [--all|--check] | texts [--area KEY] | summarize [--area KEY] | translate [--page P|--all] | render [--check] | images | build [--offline]
uv run python -m pytest
uv run pre-commit run --all-files
```

## Conventions

- `content/publications.yaml` is the single source of publications. `docs/publication_list.md` and the text between
  `<!-- BEGIN generated:NAME -->` / `<!-- END generated:NAME -->` markers in `docs/` are generated: change the YAML
  and run `main.py render`, never edit them by hand. A test fails if they are out of date.
- `main.py update` only appends new DOIs; it never changes or removes stored entries (they are curated by hand).
- Research areas live in `content/group.yaml`; `render` generates the area cards (home, Research page) and creates
  missing area pages. The `summary` section of area pages is written only by `main.py summarize` / `texts` (LLM, on demand).
- Sorting into areas is LLM-free: keyword rules (`research/classify.py`, `keywords:` in `group.yaml`), only adds
  areas; check keyword edits with `main.py classify --check` (a test fails if rules add an area people did not choose).
  Publisher pages (`data/web.py`): respect robots.txt and skip bot checks, never work around them.
- LLM, on demand only: `texts` = `summarize` (area texts) + `translate` (Spanish) in one run, one report; workflow
  `update-texts.yml`. OpenRouter via `core/llm.make_chat_model`; prompts in `prompts/*.md` (`## System` /
  `## Human`). `.env` (root, gitignored) holds `OPENROUTER_API_KEY`: never commit or print it.
- Tests run offline (autouse fixture: no key, no .env, `requests.get` blocked): OpenAlex is faked (`fetcher=` / `get=`),
  the LLM by `tests.conftest.fake_model` via `model_factory=`, builds use `--offline` (env `MKDOCS_PRIVACY=false`
  disables the font-downloading privacy plugin).
- Both sites build with `strict: true`; `site/` is the public site, `site/dev/` the developer docs.
- Photos: keep each under 500 KB (a test checks); after adding one run `main.py images`. Home cards use
  `images_index/thumbs/*.jpg` with `{ loading=lazy width=800 height=450 }`.
- Spanish site (`/es/`, mkdocs-static-i18n): `docs/<page>.es.md`, written by `main.py translate` (LLM, on demand,
  only pages whose English changed: hash in the closing note). Generated sections are emptied before translation and
  filled by `render` in Spanish (labels in `website/i18n.py`, area names in `content/group.es.yaml`); publication
  titles are never translated. Menu names: `nav_translations` in `mkdocs.yml`. No `navigation.instant` (it breaks
  the language switch's same-page link).
- Theme colours and layout: `docs/stylesheets/extra.css` (teal `#0f766e`, lava accent `#c2410c`).
- `mkdocs.yml` hook `src/mr_hub/website/cache_busting.py` adds `?v=<hash>` to `extra_css` / `extra_javascript`, so
  browsers never mix new pages with cached old CSS/JS; files loaded by our JS carry their version in the name.
- Publications page script: `docs/javascripts/publications.js` (runs via Material's `document$`). Plotly is vendored,
  byte-identical, in `docs/javascripts/vendor/` (excluded from hooks; a test checks its SHA-256): to upgrade, verify
  the npm package integrity, add the file under its new versioned name, update the name and the hash. Plotly annotations on a category axis need the
  category index as `x`, not the year string.
- Material for MkDocs reaches end of life on 2027-05-05; Zensical (its successor) already builds this `mkdocs.yml`.
- `.tmp/` holds local notes and is never committed.
