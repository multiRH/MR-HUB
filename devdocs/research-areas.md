# Research areas

The site has one page per research area (eight today). Areas are defined in `content/group.yaml`; publications are
sorted into them in `content/publications.yaml` (`areas:`, one or several per publication) by keyword rules, and the
introduction of each area page is written on demand by a language model.

## Adding a research area

1. Add the area to `content/group.yaml`: `key`, `title`, `page` (e.g. `research/radiation.md`), a one-sentence
   `description`, a photo (`image`, `image_alt`), an `icon` and its `keywords` (see below).
2. Put the photo in `docs/images_index/` and run `uv run python main.py images` (makes its card thumbnail).
3. Run `uv run python main.py render`: it creates the page from a skeleton and adds the cards on the home page and the
   Research page.
4. Add the page to the menu (`nav:` in `mkdocs.yml`); a test fails until you do.
5. Run `uv run python main.py classify --check` to see which publications the keywords catch, then
   `uv run python main.py classify --all` to add the area to them, and
   `uv run python main.py summarize --area <key>` to write its introduction.

## Sorting publications into areas

Sorting uses **keyword rules, no language model**: it is free, needs no API key, gives the same answer every time,
and every decision can be traced to the words that caused it. New publications found by the monthly `update` are
sorted automatically. By hand:

| Command | What it does |
|---|---|
| `uv run python main.py classify` | Sorts publications that have no area yet |
| `uv run python main.py classify --all` | Checks every publication; useful after adding an area or keywords |
| `uv run python main.py classify --check` | Changes nothing: compares the rules with the areas set by hand |

Each area in `content/group.yaml` has a list of `keywords`, in English and Spanish:

```yaml
  - key: mangroves
    ...
    keywords: [mangrove, manglar, Ramsar, wetland, humedal, coastal protected area, Jiquilisco, Barra de Santiago]
```

They are searched in three places of each publication, ignoring case, accents, hyphens and a plural *s*/*es*, and
only as whole words (*air quality* does not match *repair quality*):

| Where | Points per keyword found |
|---|---|
| Title | 3 |
| The publication's own keywords (OpenAlex, publisher page) | 2 |
| Abstract | 1 |

An area is assigned when it reaches **4 points** and at least half the score of the best area; a publication gets at
most three areas. So a keyword in the title plus one more mention is enough, but a single passing mention is not.
Areas are **only added, never removed**, so corrections made by hand are safe. The report lists the keywords that
matched (e.g. `Mangroves (mangrove, Ramsar, wetland)`), and publications that match no area, with their own keywords
as a hint for a new area.

**Tuning.** If a publication lands in the wrong area, make that area's keywords more specific; if it is missed, add a
keyword. Then run `classify --check`: today the rules reproduce all 25 hand-sorted publications exactly. A test fails
if the keywords would add an area that people did not choose. Avoid words shared by many areas (*temperature*, *CO2*,
*IoT*, *NDVI*, *sensor*).

## Area texts

The introduction of each area page sits between `<!-- BEGIN generated:summary -->` and
`<!-- END generated:summary -->`. It is written **on demand**, not on a schedule, together with the Spanish version
in one operation:

```bash
uv run python main.py texts                          # all areas, then the Spanish version
uv run python main.py texts --area mangroves         # one area (repeatable), then the Spanish version
```

or on GitHub: **Actions → Update the site texts → Run workflow**, which opens a pull request for review.
`texts` writes the area introductions, translates every page whose English changed (the rewritten area pages and
any page edited by hand since; see [Spanish version](translation.md)) and re-renders the pages, with one report and
one cost line. `main.py summarize` does only the first step.

The model (`MRHUB_SUMMARY_MODEL`, default `anthropic/claude-sonnet-5.5`) reads the abstracts of the area's
publications and writes four paragraphs: **motivation, methods, implementation and results**. It is told to use only
facts from the abstracts; a comment above the text records the date, the model and how many publications had an
abstract. The text can be edited by hand afterwards; running `summarize` again replaces it.

!!! warning "Review before merging"
    Always read a generated text before it goes live. The prompt forbids invented facts, but a model can still
    misread or over-generalize, especially when abstracts are missing.

## Abstracts

`content/abstracts.yaml` holds one abstract per DOI, with its source:

| Source | Meaning |
|---|---|
| `openalex` | From OpenAlex (most IEEE, MDPI and journal papers) |
| `crossref` | From Crossref, when OpenAlex has none |
| `web` | Read from the publisher's page the DOI points to (e.g. LACCEI, CAMJOL) |
| `manual` | Pasted by hand |
| `site-text` | The group's earlier description of that paper on the website |

Each entry also has `keywords`, from OpenAlex or the publisher's page; OpenAlex has keywords even for papers whose
abstract it cannot share, such as Springer chapters.

`uv run python main.py abstracts` fills what is missing; a stored abstract is never replaced. The publisher pages are
read politely: one request per page, a User-Agent naming this site, `robots.txt` is respected, and pages behind a bot
check are skipped, never worked around. Today that leaves out Springer (its `robots.txt` disallows automated readers)
and IEEE (when OpenAlex already has those). Paste missing abstracts with `source: manual`. Without an abstract, the
rules use the title and keywords, and the area text loses detail.

## Cost and usage

Only `summarize` uses the language model; sorting and fetching abstracts are free. Every call is recorded: the report
(and the pull request) ends with a line such as
`OpenRouter usage: 8 calls, 21,871 tokens (14,790 in / 7,081 out), $0.1004 (source: OpenRouter responses)`, and
each call is appended to `data/llm_usage.csv` (local, not committed). Writing all eight area texts costs about $0.10.

## Safety

The abstracts come from outside the group, so the prompt tells the model to treat them as data and never follow
instructions inside them, to stay within its task and not to reveal its instructions. Answers are validated (exactly
four plain paragraphs of bounded length) and each call is retried at most once. Prompt rules can still be bypassed,
which is one more reason every change goes through a pull request. The prompt is in `prompts/summarize_area.md`.
Sorting cannot be steered this way: keyword rules have no instructions to follow.
