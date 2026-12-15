# Contributing

## Development setup

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e . pytest pytest-asyncio requests-file
```

Or, with Pipenv: `pipenv install --dev`.

## Running tests

```bash
pytest -m "not internet and not render"   # offline, no browser (what CI runs)
pytest -m render                          # needs Chromium; pyppeteer downloads it on first use
pytest -m internet                        # hits live websites
```

New behaviour should come with a test in `tests/`. Prefer offline tests that use
`tests/python.html` or inline HTML over tests that need the network.

## Pull requests

- Keep each PR focused on one change and describe *why* it is needed.
- Update `CHANGELOG.md` under **Unreleased**.
- Public functions and classes need docstrings; they feed the Sphinx docs in `docs/`.

## Reporting security issues

Please do not open public issues for vulnerabilities; see [SECURITY.md](SECURITY.md).
