# CLAUDE.md

Development repository of the MR-HUB research group website (MkDocs + Material), published on GitHub Pages
together with developer docs (readthedocs theme) under `/dev/`.

## Commands

```bash
uv sync
uv run python main.py update | render [--check] | images | build [--offline]
uv run python -m pytest
uv run pre-commit run --all-files
```

## Conventions

- `content/publications.yaml` is the single source of publications. `docs/publication_list.md` and the text between
  `<!-- BEGIN generated:NAME -->` / `<!-- END generated:NAME -->` markers in `docs/` are generated: change the YAML
  and run `main.py render`, never edit them by hand. A test fails if they are out of date.
- `main.py update` only appends new DOIs; it never changes or removes stored entries (they are curated by hand).
- Tests run offline: OpenAlex is faked (`fetcher=` / `get=`), builds use `--offline` (env `MKDOCS_PRIVACY=false`
  disables the font-downloading privacy plugin).
- Both sites build with `strict: true`; `site/` is the public site, `site/dev/` the developer docs.
- Photos: keep each under 500 KB (a test checks); after adding one run `main.py images`. Home cards use
  `images_index/thumbs/*.jpg` with `{ loading=lazy width=800 height=450 }`.
- Theme colours and layout: `docs/stylesheets/extra.css` (teal `#0f766e`, lava accent `#c2410c`).
- Material for MkDocs reaches end of life on 2027-05-05; Zensical (its successor) already builds this `mkdocs.yml`.
- `.tmp/` holds local notes and is never committed.
