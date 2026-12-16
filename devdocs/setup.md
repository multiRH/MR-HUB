# Setup

## Requirements

- [Git](https://git-scm.com/)
- [uv](https://docs.astral.sh/uv/getting-started/installation/), which also installs the right Python (3.12+)

## Install

```bash
git clone git@github.com:multiRH/MR-HUB.git
cd MR-HUB
uv sync                          # creates .venv with the exact versions from uv.lock
uv run pre-commit install        # runs the checks on every commit
```

`uv sync` installs three groups of packages, all pinned in `uv.lock`:

| Group | Packages | Used for |
|---|---|---|
| (main) | `pillow`, `pyyaml`, `requests` | the `mr_hub` package: content files, OpenAlex, photos |
| `docs` | `mkdocs`, `mkdocs-material`, `mkdocstrings` | building the website and these docs |
| `dev` | `pytest`, `pytest-cov`, `ruff`, `pre-commit` | tests and checks |

## Optional settings

Copy `.env.example` to `.env` (ignored by git) to set:

| Variable | Purpose |
|---|---|
| `OPENALEX_MAILTO` | Contact e-mail sent to OpenAlex to use its faster "polite pool". Optional; never written to any file. |

The variable is read from the environment; export it in your shell or set it as a repository secret for GitHub
Actions.
