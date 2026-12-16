# Publications

## One source, several pages

Every publication is stored once, in `content/publications.yaml`. `main.py render` writes it into:

| Page | Content |
|---|---|
| `docs/publication_list.md` | Type filter buttons, a chart of publications per year (data in `data-chart`, drawn by `docs/javascripts/publications.js` with Plotly) and its table, then all publications in two tabs: by year and by type (Journals, Chapters, Conference papers), newest first |
| `docs/research/<area>.md` | Publications whose `areas` include that area |
| `docs/index.md` | The number of publications and the five newest |

Members' names are shown in **bold**, using the `name_pattern` of each member in `content/group.yaml`.

## Fields

| Field | Required | Meaning |
|---|---|---|
| `doi` | yes | DOI without `https://doi.org/`; must be unique |
| `title` | yes | Title, without quotes |
| `authors` | yes | Author list as it should appear |
| `year` | yes | Publication year (sort order) |
| `venue` | yes | Journal, book or conference, with volume and pages |
| `kind` | yes | `journal`, `chapter` or `proceedings` |
| `url` | no | Link for the title (e.g. ResearchGate, publisher); empty links the DOI |
| `areas` | no | Research-area keys from `content/group.yaml` |

## Automatic updates from OpenAlex

[OpenAlex](https://openalex.org) is a free, open index of scholarly works. `main.py update` asks it for every work
that lists **all members' ORCID iDs** among its authors, and appends the DOIs that are not stored yet.

- Stored entries are **never changed or removed**, so manual corrections (titles, author spelling, links, areas) are
  safe, and papers missing from OpenAlex stay listed.
- New entries get their abstract and keywords and are sorted into research areas by keyword rules (see
  [Research areas](research-areas.md)); the pull request lists them, with the keywords that matched, so someone can
  check authors, title and areas.
- If OpenAlex cannot be reached, nothing is changed and the command fails with a message.

ORCID iDs are used rather than OpenAlex author IDs, because OpenAlex sometimes splits one person into several author
records.

!!! note "Limits"
    A work is found only when OpenAlex links it to all three ORCID iDs. Papers with only some of the members, or not
    indexed by OpenAlex, must be added by hand. Google Scholar and ResearchGate cannot be queried automatically.

## Monthly workflow

`.github/workflows/update-content.yml` runs on the first day of each month at 06:00 UTC and on demand
(**Actions → Update content → Run workflow**). It runs `main.py update` and opens a pull request with the changes and
the report.

It needs the repository setting **Settings → Actions → General → Workflow permissions → Allow GitHub Actions to
create and approve pull requests**.
