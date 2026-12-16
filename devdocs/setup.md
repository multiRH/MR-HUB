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
| (main) | `langchain-openai`, `python-dotenv`, `pillow`, `pyyaml`, `requests` | the `mr_hub` package: language model, content files, OpenAlex, photos |
| `docs` | `mkdocs`, `mkdocs-material`, `mkdocstrings` | building the website and these docs |
| `dev` | `pytest`, `pytest-cov`, `ruff`, `pre-commit` | tests and checks |

## Optional settings

Copy `.env.example` to `.env` (ignored by git) to set:

| Variable | Purpose |
|---|---|
| `OPENROUTER_API_KEY` | Key for the language model ([OpenRouter](https://openrouter.ai/keys)); needed only by `summarize` (area texts) and `translate` (Spanish version). |
| `MRHUB_SUMMARY_MODEL` | Optional OpenRouter model id for the area texts (default: `anthropic/claude-sonnet-5.5`). |
| `MRHUB_TRANSLATE_MODEL` | Optional OpenRouter model id for the Spanish translation (default: `anthropic/claude-sonnet-5.5`). |
| `OPENALEX_MAILTO` | Contact e-mail sent to OpenAlex to use its faster "polite pool". Optional; never written to any file. |

`main.py` reads `.env` from the repository root; variables already set in the environment win. For GitHub Actions,
add `OPENROUTER_API_KEY` (only for the *Write research-area texts* and *Translate the site into Spanish* workflows) and optionally `OPENALEX_MAILTO` under
**Settings → Secrets and variables → Actions**.
`.env` is ignored by git: never commit it.
