# Research areas

The site has one page per research area (eight today). Areas are defined in `content/group.yaml`; publications are
sorted into them in `content/publications.yaml` (`areas:`, one or several per publication).

## Adding a research area

1. Add the area to `content/group.yaml`: `key`, `title`, `page` (e.g. `research/radiation.md`), a one-sentence
   `description`, a photo (`image`, `image_alt`) and an `icon`.
2. Put the photo in `docs/images_index/` and run `uv run python main.py images` (makes its card thumbnail).
3. Run `uv run python main.py render`: it creates the page from a skeleton and adds the cards on the home page and the
   Research page.
4. Add the page to the menu (`nav:` in `mkdocs.yml`); a test fails until you do.
5. Run `uv run python main.py classify --all` to find publications that belong to it, then
   `uv run python main.py summarize --area <key>` to write its introduction.

## Sorting publications into areas

New publications found by the monthly `update` are sorted automatically. By hand:

| Command | What it does |
|---|---|
| `uv run python main.py classify` | Sorts publications that have no area yet |
| `uv run python main.py classify --all` | Checks every publication; useful after adding an area |

The language model (`MRHUB_CLASSIFY_MODEL`, default `anthropic/claude-haiku-5.5`) sees every area (key, title,
description and up to six example titles) and the publication's title, venue and abstract. It answers with the
matching area keys (at most three). Areas are **only added, never removed**, so corrections made by hand are safe.
When no area fits, the report suggests a new one instead of forcing a match.

## Area texts

The introduction of each area page sits between `<!-- BEGIN generated:summary -->` and
`<!-- END generated:summary -->`. It is written **on demand**, not on a schedule:

```bash
uv run python main.py summarize                      # all areas
uv run python main.py summarize --area mangroves     # one area (repeatable)
```

or on GitHub: **Actions → Write research-area texts → Run workflow**, which opens a pull request for review.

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
| `manual` | Pasted by hand |
| `site-text` | The group's earlier description of that paper on the website |

`uv run python main.py abstracts` fills the missing ones; stored entries are never replaced. Springer book chapters
and some conference papers share no abstract: paste them with `source: manual`. Without an abstract the model only
sees the title, so the area text loses detail.

## Cost and usage

Every call is recorded: the report (and the pull request) ends with a line such as
`OpenRouter usage: 8 calls, 21,871 tokens (14,790 in / 7,081 out), $0.1004 (source: OpenRouter responses)`, and
each call is appended to `data/llm_usage.csv` (local, not committed). Sorting one publication costs about $0.0003;
writing all eight area texts about $0.10.

## Safety

The abstracts come from outside the group, so the prompts tell the model to treat them as data and never follow
instructions inside them, to stay within its task and not to reveal its instructions. Answers are validated (known
area keys only, at most three; exactly four plain paragraphs of bounded length) and each call is retried at most
once. Prompt rules can still be bypassed, which is one more reason every change goes through a pull request.
The prompts are in `prompts/classify_publication.md` and `prompts/summarize_area.md`.
