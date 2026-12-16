# Architecture

```mermaid
flowchart LR
    OA[(OpenAlex API)] -->|main.py update| PUB[content/publications.yaml]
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
  core/config.py            paths and settings (Settings)
  data/models.py            Publication, Member, Area, Group
  data/store.py             reading and writing the YAML content files
  data/openalex.py          OpenAlex client and conversion to Publication
  publications/update.py    merging new works into the store
  publications/formatting.py  Markdown references, member names in bold
  website/sections.py       generated page sections between markers
  website/build.py          building both sites with MkDocs
  website/images.py         photo resizing and card thumbnails
content/
  group.yaml                members (ORCID), research areas, founding year
  publications.yaml         all publications
docs/                       public website (MkDocs, Material theme), stylesheets/extra.css
devdocs/                    these developer docs (MkDocs, readthedocs theme)
tests/                      pytest, no network needed
mkdocs.yml, mkdocs.dev.yml  site configurations
.github/workflows/          ci.yml, pages.yml, update-content.yml
```

## Design choices

- **Generated sections between markers.** Pages stay hand-written; only marked parts are replaced, so editors can
  change texts freely and the script never touches them.
- **The YAML file wins over OpenAlex.** The source only adds; people curate.
- **Strict builds.** Both sites are built with `--strict`, so a broken internal link fails CI instead of reaching the
  website.
- **Fonts served from the site.** The Material `privacy` plugin downloads the web fonts at build time, so visitors'
  browsers never contact Google.
- **Phones first.** Most visitors use phones: photos are resized and the home cards use 800 × 450 thumbnails, images
  load lazily, and below 720 px the cards put the thumbnail beside the text, the header is solid (Material copies
  its colour into the browser bar) and hover effects are off.
- **One Pages deployment for two sites.** The developer docs are built into `site/dev/` and published together with
  the website.
