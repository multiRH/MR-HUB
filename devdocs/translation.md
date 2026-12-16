# Spanish version

The public site is written in English and has a Spanish version under `/es/`, with a language switch in the
header that opens the same page in the other language. The Spanish text is translated by a language model **on
demand**; publication titles and references are never translated.

## How it is built

- The [mkdocs-static-i18n](https://ultrabug.github.io/mkdocs-static-i18n/) plugin (in `mkdocs.yml`) builds the
  English site at `/` and the Spanish one at `/es/`. A Spanish page is the English file name with `.es` before
  `.md`: `docs/about.md` → `docs/about.es.md`. A page without a Spanish file is shown in English in the Spanish
  site.
- Menu names are translated in `mkdocs.yml` (`nav_translations` under the `i18n` plugin). Add a line there when
  you add a page to the menu.
- Material's instant navigation is off: with it, the switch would point to the first page loaded instead of the
  current one.
- The generated sections (publication lists, home figures, area cards, the publication page with its filter and
  chart) are written by `main.py render` in both languages. Their fixed labels are in `src/mr_hub/website/i18n.py`;
  the area titles, descriptions and photo descriptions come from `content/group.es.yaml`.
- `docs/publication_list.es.md` is generated as a whole by `render`, like the English list.

## Updating the texts: one operation

The language-model texts are updated **on demand, in one operation**: the research-area introductions and the
Spanish version together.

```bash
uv run python main.py texts                                # area introductions, then the Spanish version
uv run python main.py texts --area mangroves               # only this area's introduction, then the Spanish version
```

Or on GitHub, without installing anything: **Actions → Update the site texts → Run workflow**. It opens a pull
request with the changes and one report (what was written, what was translated, one cost line) for review. Both
need `OPENROUTER_API_KEY` (in `.env` locally, as a repository secret on GitHub).

The steps can also be run on their own:

```bash
uv run python main.py summarize                            # only the area introductions (English)
uv run python main.py translate                            # only the translation: pages whose English changed
uv run python main.py translate --page about.md            # one page (repeatable), even if unchanged
uv run python main.py translate --all                      # every page again
```

What `translate` does:

1. Takes every English page except the publication list, and empties its generated sections, except the area
   introductions (`summary`), which are prose.
2. Skips pages whose English is unchanged since the last translation: each Spanish page ends with a note recording
   a hash of the English text it came from.
3. Sends each remaining page to the model (`prompts/translate_page.md`). The answer is accepted only if it keeps the
   generated-section markers, link and image targets, attribute lists (`{ .md-button }`), icons, heading levels
   and front-matter keys of the original; otherwise the model is asked once more, then the page is reported as not
   translated and left as it was.
4. Translates the area titles, descriptions and photo descriptions into `content/group.es.yaml`
   (`prompts/translate_areas.md`) when they changed in `content/group.yaml`.
5. Runs `render`, which fills the generated sections of the Spanish pages in Spanish.

Names of people, institutions, places and projects, acronyms and sensor names stay as they are. The model setting
is `MRHUB_TRANSLATE_MODEL` (default `anthropic/claude-sonnet-5.5`).

## Corrections

Spanish pages and `content/group.es.yaml` can be corrected by hand. `translate` replaces a Spanish page only when
its English page changes (or with `--page` / `--all`), so a correction stays until the English text is edited.
Edit outside the generated sections: those are rewritten by `render`.

After a change to an English page, the Spanish page shows the old translation until the texts are updated
(`texts` or `translate`). `summarize` alone leaves the Spanish area pages behind; `texts` avoids that.

## Cost

The first translation of the whole site (11 pages and the area names) took 12 calls, 30,635 tokens and $0.17.
Later runs translate only the pages that changed. Every call is logged in `data/llm_usage.csv` and summed in the
report.
