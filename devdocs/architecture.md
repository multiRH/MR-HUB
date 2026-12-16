# Architecture

```mermaid
flowchart LR
    OA[(OpenAlex / Crossref /<br>publisher pages)] -->|main.py update| PUB[content/publications.yaml]
    OA -->|abstracts, keywords| ABS[content/abstracts.yaml]
    ABS --> RULES[keyword rules<br>group.yaml]
    RULES -->|classify: areas| PUB
    ABS --> LLM{{OpenRouter LLM<br>on demand}}
    LLM -->|summarize: area texts| PAGES
    LLM -->|translate: Spanish pages| PAGES
    GROUP[content/group.yaml] --> RENDER
    PUB --> RENDER[main.py render]
    RENDER --> PAGES[docs/*.md<br>generated sections]
    HAND[hand-written pages<br>docs/*.md] --> MK
    PAGES --> MK[MkDocs + Material]
    DEV[devdocs/*.md + src docstrings] --> MKD[MkDocs readthedocs theme]
    MK --> SITE[site/]
    MKD --> SITEDEV[site/dev/]
    SITE --> GHP[GitHub Pages]
    SITEDEV --> GHP
```

## Repository layout

```text
main.py                     entry point: update, render, build
src/mr_hub/
  cli.py                    commands and argument parsing
  core/config.py            paths and settings (Settings), reads .env
  core/llm.py               chat-model factory, JSON answers, usage tracking
  core/prompts.py           loading prompts/*.md
  data/models.py            Publication, Member, Area, Group
  data/store.py             reading and writing the YAML content files
  data/openalex.py          OpenAlex client and conversion to Publication
  data/abstracts.py         abstracts and keywords from OpenAlex, Crossref and publisher pages
  data/web.py               reading publisher pages (meta tags, robots.txt, bot checks)
  publications/update.py    merging new works into the store
  publications/formatting.py  Markdown references, member names in bold
  research/classify.py      sorting publications into research areas (keyword rules)
  research/summarize.py     writing the research-area texts (language model)
  translation/pages.py      translating pages and area names into Spanish (language model)
  website/sections.py       generated page sections between markers, in each language
  website/i18n.py           languages: labels of the generated sections, translated area names
  website/cache_busting.py  MkDocs hook: ?v=<content hash> on the site's CSS and JS
  website/build.py          building both sites with MkDocs
  website/images.py         photo resizing and card thumbnails
content/
  group.yaml                members (ORCID), research areas, founding year
  group.es.yaml             Spanish area titles and descriptions (written by translate)
  publications.yaml         all publications
  abstracts.yaml            abstracts by DOI, with their source
prompts/                    prompts for the language model (system + human)
docs/                       public website (MkDocs, Material theme); <page>.es.md = Spanish; stylesheets/extra.css,
                            javascripts/publications.js (type filter, Plotly chart; vendor/ = Plotly)
devdocs/                    these developer docs (MkDocs, readthedocs theme)
tests/                      pytest, no network needed
mkdocs.yml, mkdocs.dev.yml  site configurations
.github/workflows/          ci.yml, pages.yml, update-content.yml, summarize-areas.yml, translate-site.yml
```

## Design choices

- **Generated sections between markers.** Pages stay hand-written; only marked parts are replaced, so editors can
  change texts freely and the script never touches them.
- **The YAML file wins over OpenAlex and the model.** Sources only add publications and areas; people curate.
- **Rules for sorting, a language model only for writing.** Sorting is keyword rules: free, repeatable and
  explainable. The model only writes area texts, on demand.
- **Everything behind a pull request.** Sorting and area texts are suggestions that a person reviews; every model call
  is logged with its cost.
- **Strict builds.** Both sites are built with `--strict`, so a broken internal link fails CI instead of reaching the
  website.
- **Fonts served from the site.** The Material `privacy` plugin downloads the web fonts at build time, so visitors'
  browsers never contact Google.
- **Phones first.** Most visitors use phones: photos are resized and the home cards use 800 × 450 thumbnails, images
  load lazily, and below 720 px the cards put the thumbnail beside the text, the header is solid (Material copies
  its colour into the browser bar) and hover effects are off.
- **One Pages deployment for two sites.** The developer docs are built into `site/dev/` and published together with
  the website.
