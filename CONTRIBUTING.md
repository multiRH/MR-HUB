# Contributing

Full details: [developer docs → Development](https://multirh.github.io/MR-HUB/dev/development/).

## Setup

```bash
uv sync
uv run pre-commit install
```

## Rules

- Work on a branch (`feature/…`, `fix/…`, `docs/…`); never commit to `main`.
- Commit subjects in the imperative ("Add mangrove photos"), under ~72 characters.
- Edit publications in `content/publications.yaml`, never in the generated pages; then run
  `uv run python main.py render`.
- Do not commit secrets (`.env`), personal data or generated files (`site/`).

## Before opening a pull request

1. Update `CHANGELOG.md` (a section for the PR), and `README.md`, `CLAUDE.md` and the developer docs (`devdocs/`) if
   setup, usage or layout changed. Add new local files to `.gitignore`.
2. `uv run pre-commit run --all-files` passes (the same checks CI runs: lint, docs, tests).
