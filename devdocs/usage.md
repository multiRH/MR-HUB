# Usage

All commands run from the repository root.

## Preview the website

```bash
uv run mkdocs serve                         # public site at http://127.0.0.1:8000, reloads on save
uv run mkdocs serve -f mkdocs.dev.yml       # these developer docs
```

## `main.py`

`main.py` is the entry point of the maintenance tools.

| Command | What it does |
|---|---|
| `uv run python main.py update` | Asks OpenAlex for works by all members, adds new DOIs to `content/publications.yaml`, fetches their abstracts and keywords, sorts them into research areas (keyword rules), then runs `render`. |
| `uv run python main.py abstracts` | Fetches missing abstracts and keywords from OpenAlex, Crossref and publisher pages into `content/abstracts.yaml`. |
| `uv run python main.py classify [--all \| --check]` | Sorts publications without an area (or all) into research areas with keyword rules; only adds areas. `--check` compares the rules with the areas set by hand. |
| `uv run python main.py texts [--area KEY]` | The on-demand text update in one run: area introductions, then the Spanish version (pages whose English changed), then `render`; one report. See [Spanish version](translation.md). |
| `uv run python main.py summarize [--area KEY]` | Writes the introduction of research-area pages from the abstracts (on demand). |
| `uv run python main.py translate [--page PAGE \| --all]` | Translates the pages whose English changed, and the area names, into Spanish (on demand); see [Spanish version](translation.md). |
| `uv run python main.py update --dry-run` | Only reports what is new. |
| `uv run python main.py render` | Writes the generated sections: publication list, research-page lists, area cards, home figures and latest papers, in English and in the Spanish pages. Creates missing area pages. |
| `uv run python main.py render --check` | Fails if a generated page is out of date (used by pre-commit and CI). |
| `uv run python main.py images` | Resizes photos in `docs/images_index/` (max 1400 px, JPEG) and writes the 800 × 450 card thumbnails into `thumbs/`. Safe to run repeatedly. |
| `uv run python main.py build` | Builds the public site into `site/` and these docs into `site/dev/`, in strict mode. |

Typical session after editing `content/publications.yaml`:

```bash
uv run python main.py render
uv run mkdocs serve
```

`update`, `abstracts`, `classify`, `texts`, `summarize` and `translate` accept `--report FILE`. Only `texts`,
`summarize` and `translate` use the language model; their reports end with a usage and cost line; see
[Research areas](research-areas.md) and [Spanish version](translation.md).

## Update publications on demand

Either run `uv run python main.py update` locally and open a pull request, or on GitHub go to
**Actions → Update content → Run workflow**. The workflow opens a pull request when it finds new papers. It also runs
by itself on the first day of every month.
