# Testing with Nox

The tests, the lint and the docs build run as [Nox](https://nox.thea.codes/)
sessions defined in `noxfile.py`. CI runs the same sessions.

```bash
pip install nox        # or: pip install -e ".[dev]", which includes it
nox                    # the default sessions: every tests session, and lint
nox -l                 # list the sessions
```

Each session installs what it needs in its own environment under `.nox/`,
and reuses it on the next run.

## Sessions

| Session | What it does |
|---|---|
| `tests-3.11`, `tests-3.12`, `tests-3.13` | Run every pytest test in `tests/`, once for each Sphinx version in `SPHINX_VERSIONS` (7.4, 8.2, 9.2), with the latest patch release of that version and the extensions the fixtures use. Sphinx 9.2 needs Python 3.13, so its session is skipped on 3.11 and 3.12. `nox -s tests` runs them all. |
| `tests-full` | Run every pytest test with the latest Sphinx and extensions, on the Python that runs nox. |
| `update-references` | Rebuild the fixtures and rewrite the reference notebooks whose content changed: see `tests/README.md`. |
| `lint` | flake8 on `sphinx_tojupyter/` with only the checks `E9,F63,F7,F82` (syntax errors, undefined names, and a few other mistakes that fail at run time), and a check that the package imports. |
| `docs` | Build `docs/` to `docs/_build/html` with `-W --keep-going`, so that any warning fails the build and every warning is reported. |
| `test-glue` | Build `tests/glue` with `-W` and check that its notebooks are written. |
| `test-proof` | Build `tests/sphinx_proof` with `-W` and check that its notebooks are written. |
| `build-package` | Build the sdist and wheel, and run `twine check` on them. |
| `dev-install` | Make `.nox/dev-install`, an environment with the package installed editable, myst-parser, myst-nb, sphinx-exercise, sphinx-proof, sphinx-book-theme and JupyterLab. |
| `check-manifest` | Run `check-manifest`. |
| `clean` | Delete `_build`, `__pycache__`, `.pytest_cache`, `build`, `dist`, `*.egg-info` and `.nox`. |

One Python and Sphinx version:

```bash
nox -s "tests-3.12(sphinx='8.2')"
```

The `tests` and `tests-full` sessions take no arguments: to run one test file,
or to pass options to pytest, run pytest yourself in an environment with the
packages the fixtures need (`FIXTURE_PACKAGES` in `noxfile.py`):

```bash
pip install -e . pytest nbdime myst-parser myst-nb sphinx-exercise sphinx-proof sphinxcontrib-bibtex matplotlib
python -m pytest tests/test_references.py -v
```

Without them, some test files skip, so the run checks less, and
`tests/test_references.py` fails.

## What CI runs

`.github/workflows/ci.yml` runs on every pull request to `main` and every push to it:

| Job | Session | Where |
|---|---|---|
| Python *x* - Sphinx *y* | `tests-x(sphinx='y')` | Ubuntu: Python 3.11, 3.12 and 3.13 with Sphinx 7.4 and 8.2, and Python 3.13 with Sphinx 9.2 |
| Full test suite (Python *x*) | `tests-full` | Ubuntu, macOS and Windows, with Python 3.11 and 3.12 |
| Linting | `lint` | Ubuntu, Python 3.11 |
| Documentation | `docs` | Ubuntu, Python 3.11; the HTML is kept as the run's `documentation` artifact |

When a tag is pushed, and every job above passes, the `publish` job builds the
package and uploads it to PyPI.

`test-glue`, `test-proof`, `build-package` and `check-manifest` are not run in
CI. The pytest tests build `tests/glue` and `tests/sphinx_proof` too.

## When a session fails

- After a dependency changes, recreate the session's environment:
  `nox -s tests-full --no-reuse-existing-virtualenvs`.
- A failure in `tests/test_references.py` shows how a notebook differs from its
  reference. If the change is meant, rewrite the references as
  `tests/README.md` says.
