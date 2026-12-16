# MR-HUB developer docs

This repository is the **development repository** of the Multi-Research-HUB website,
<https://multirh.github.io/MR-HUB/>. It holds the page content, the data the publication lists are generated from,
a small Python package that keeps those lists up to date, tests, and the automation that publishes the site.

These docs explain how to work with it. They are published next to the website, at
<https://multirh.github.io/MR-HUB/dev/>.

## What is where

| You want to… | Go to |
|---|---|
| Change a text, a photo or a team bio, without installing anything | [Editing guide](editing-guide.md) |
| Run the site on your computer | [Setup](setup.md) and [Usage](usage.md) |
| Add or fix a publication, understand the monthly update | [Publications](publications.md) |
| Understand how the parts fit together | [Architecture](architecture.md) |
| Run the tests and checks, open a pull request, publish | [Development](development.md) |
| Read the code documentation | [API reference](reference.md) |

## In one paragraph

Pages are Markdown files in `docs/`, built with MkDocs and the Material theme. Publications are kept once, in
`content/publications.yaml`; `main.py render` writes them into the publication page, each research page and the home
page. `main.py update` asks OpenAlex for new papers by the members (every month automatically, or on demand) and opens
a pull request with what it found. Every push to `main` builds the website and these docs and publishes both on GitHub
Pages.
