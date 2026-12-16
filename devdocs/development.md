# Development

## Tests

```bash
uv run python -m pytest
```

The tests need no network and no API key: an autouse fixture removes `OPENROUTER_API_KEY`, ignores `.env` and blocks
`requests.get`; OpenAlex and Crossref are replaced by fakes, the language model by LangChain's `GenericFakeChatModel`,
and the site build skips the font download. They cover the
OpenAlex conversion and its failures, merging, formatting, the generated sections, the command line (`main.py` end to
end), a full strict build of both sites, and that the committed pages match `content/publications.yaml`. Coverage is
printed after each run.

## Checks (pre-commit)

`.pre-commit-config.yaml` runs on every commit (after `uv run pre-commit install`), and the same file runs in CI:

| Hook | Checks |
|---|---|
| file hygiene | trailing whitespace, final newline, line endings, YAML/TOML syntax, merge conflicts, large files, private keys |
| `ruff` | lint (`E, W, F, I, UP, B, RUF`, line length 120), with automatic fixes |
| `ruff-format` | code formatting |
| `uv-lock` | `uv.lock` matches `pyproject.toml` |
| `render-check` | generated pages match `content/publications.yaml` |
| `docs` | both sites build in strict mode |
| `pytest` | the test suite |

Run them all by hand with `uv run pre-commit run --all-files`. Never skip them with `--no-verify`; fix the cause.

## Continuous integration

`.github/workflows/ci.yml` runs on pull requests and on pushes to `main`:

| Job | Runs |
|---|---|
| `lint` | all pre-commit hooks except `pytest` and `docs` |
| `test (ubuntu-latest)`, `test (windows-latest)` | `pytest` |
| `docs` | `main.py build` (both sites, strict, with fonts) |

If a branch ruleset requires these checks, keep the job names in step with it.

## Pull requests

1. Work on a branch (`feature/…`, `fix/…`, `docs/…`), never on `main`.
2. Before opening the PR, update in the same PR: `CHANGELOG.md` (a section for the PR), `README.md` and these docs
   if behaviour or layout changed, and `.gitignore` for new local files.
3. `uv run pre-commit run --all-files` must pass.

## Publishing

`.github/workflows/pages.yml` builds both sites on every push to `main` that touches the content, docs, code or
configuration, and deploys `site/` to GitHub Pages: the website at `/MR-HUB/`, these docs at `/MR-HUB/dev/`.

One-time repository settings:

- **Settings → Pages → Build and deployment → Source: GitHub Actions** (instead of the `gh-pages` branch).
- **Settings → Actions → General → Workflow permissions → Allow GitHub Actions to create and approve pull requests**
  (for the monthly update).

`mkdocs gh-deploy` is no longer used.
