# Editing guide

For group members who want to change the website **without installing anything**. Everything happens on
github.com, and the site updates itself a few minutes after a change reaches `main`.

## Change the text of a page

1. Open the repository on GitHub: <https://github.com/multiRH/MR-HUB>.
2. Find the page in the `docs/` folder:

    | Page | File |
    |---|---|
    | Home | `docs/index.md` |
    | A research area | `docs/research/<area>.md` |
    | Team and history | `docs/about.md` |
    | Research overview | `docs/research/index.md` |

3. Click the pencil icon (*Edit this file*), make the change and click **Commit changes…**.
4. Choose **Create a new branch … and start a pull request**. A colleague reviews it; after merging, the site is
   updated automatically.

The Spanish version of a page is the file with `.es` before `.md` (e.g. `docs/about.es.md`). Fix a Spanish
wording there directly. After changing an English page, run **Actions → Update the site texts → Run workflow**: it
updates the area texts, translates the changed pages and opens a pull request (see [Spanish version](translation.md)).

Pages are written in [Markdown](https://www.markdownguide.org/basic-syntax/): `#` for headings, `**bold**`,
`[link text](https://…)`, `![description](image.jpg)` for images.

!!! warning "Do not edit generated parts"
    Text between `<!-- BEGIN generated:… -->` and `<!-- END generated:… -->`, and the whole
    `docs/publication_list.md`, are written by a script from `content/publications.yaml`. Changes there are
    overwritten. To change a publication, edit `content/publications.yaml` instead (see [Publications](publications.md)).

## Add or fix a publication

Edit `content/publications.yaml` on GitHub. Each publication is a block like:

```yaml
- doi: 10.1109/ANDESCON61840.2024.10755697
  title: Mobile Air Quality Sensor System for GIS Mapping, Study Case in San Salvador City
  authors: O. O. Flores-Cortez, C. O. Pocasangre, F. Arevalo, B. A. Castillo and L. D. Segovia
  year: 2024
  venue: 2024 IEEE ANDESCON, Cusco, Peru, 2024, pp. 1-6
  kind: proceedings          # journal, chapter or proceedings
  url: https://www.researchgate.net/publication/…   # optional; empty links the DOI
  areas:                     # research pages that list it (keys in content/group.yaml)
  - air_quality
```

Open a pull request. A check runs that tells you if the pages need regenerating; a maintainer then runs
`uv run python main.py render` (see [Usage](usage.md)), or you can ask Claude Code or a colleague to do it.

## Add a photo

1. Upload the image to `docs/images_index/` (*Add file → Upload files*). Prefer JPEG under 500 KB: most visitors
   use phones, and large photos make the site slow. A maintainer runs `uv run python main.py images`, which shrinks
   photos and makes the thumbnails used on the home page cards (a test fails while a photo is too large).
2. Reference it in the page: `![What the photo shows](../images_index/photo.jpg){ loading=lazy }` from a research
   page. Home page cards use the thumbnail: `images_index/thumbs/photo.jpg`.
3. Always write a description in the square brackets: it is read aloud to blind visitors and indexed by search engines.
4. Credit the photographer if the licence asks for it, e.g. *Photo: Name / Pixabay*.

## Add a research area

See [Research areas](research-areas.md#adding-a-research-area): an area is a few lines in `content/group.yaml`
plus a photo and its keywords; the page and its cards are generated. In short:


1. Create `docs/research/<new_area>.md` with a `# Title`, the text, and at the end:

    ```markdown
    ## Publications

    <!-- BEGIN generated:publications -->
    <!-- END generated:publications -->
    ```

2. Add the page to the menu (`nav:` in `mkdocs.yml`), a card on the home page (`docs/index.md`) and on
   `docs/research/index.md`.
3. Add the area to `content/group.yaml` (`key`, `title`, `page`) and its key to the publications in
   `content/publications.yaml`.
