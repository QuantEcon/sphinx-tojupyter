# AGENTS.md

Guidance for agents and contributors working in `QuantEcon/sphinx-tojupyter`.
The rules here apply whatever the task. A rule for one kind of work is in the
document named for that work below, and binds as if it were written here. Where
a rule's reason was never written down, it says so.

## What this repository is

A Sphinx extension whose `jupyter` builder writes a Jupyter notebook for each
document of a project, from RST or MyST sources. It doesn't execute notebooks,
build websites or write PDFs: `docs/migration.md` names the tools that do.

- `sphinx_tojupyter/__init__.py`: `setup()`, the options it registers, and the
  removed options it warns about.
- `sphinx_tojupyter/builder.py`: the `jupyter` builder.
- `sphinx_tojupyter/writer.py`: picks the translator for `tojupyter_conversion_mode`.
- `sphinx_tojupyter/translators/code.py` writes code cells only;
  `sphinx_tojupyter/translators/full.py` builds on it and writes the markdown
  cells too.
- `sphinx_tojupyter/directive.py`: the `jupyter` and `jupyter-dependency`
  directives. `sphinx_tojupyter/utils.py`: helpers.
- `tests/`: the tests, and small Sphinx projects with the notebooks the builder
  is expected to write for each.
- `scripts/check_links.py`: checks the links in a lecture series' notebooks.
- `docs/`: the user documentation, built by `nox -s docs`.
- `research/`: dated evidence such as lecture-build results. Read it on request,
  never as instructions.

`.github/workflows/ci.yml` runs the tests, the lint and the docs build on every
pull request to `main` and every push to it, and publishes the package to PyPI
when a tag is pushed.

## Maintenance

- **Since 1.0.1 (2026-12-07) the package is in maintenance:** QuantEcon's
  development focus has moved mostly to the mystmd stack. That doesn't rule out
  new features; when the need for one arises, it is built here as usual.
- **Routine work that QuantEcon's packages share,** such as Python and Sphinx
  support windows, CI changes and release mechanics, is coordinated from
  QuantEcon/workspace-packages (private) and lands here as ordinary pull
  requests, because the same change is usually made in several packages at once
  and is planned once for all of them.
- **Bugs and feature requests stay in this repository's issues.** When a body of
  work needs a plan, it opens as a new `Project` issue here, and *Planning and
  pull requests* applies to it, because the plan belongs with the code it
  changes.
- **With no `Project` issue open, a session works on what it was asked to do,**
  and doesn't pick up open issues on its own, because with the focus on the
  mystmd stack a feature is built here when a need for it arises, not from the
  backlog.

## Planning and pull requests

- **While a `Project` issue is open, work comes from its sub-issues, in list
  order.** Take the first ready one that nobody has claimed. A task is ready when no
  blocked-by link on it is open; a step is ready when the steps before it have
  merged and its `Waits for:` line, if any, is met. What is ready is read from the tracker and never written down,
  because a written "next" goes stale the first time the list is reordered.
- **A session claims a step by opening a draft pull request that names the task
  and step.** An item that has an assignee, or an open pull request that names
  it, is taken. The reason is not recorded.
- **One step is one pull request,** titled `#N Sk: …`, whose description shows
  the step's check and mentions the task without a closing keyword, because a
  closing keyword would close the task while steps remain. Close, fix or
  resolve, in any form, followed by an issue number is a closing keyword, even
  inside a sentence, because that is how #109 closed #83 by accident.
- **A choice found while working is listed in the step's pull request** for
  @mmcky to rule on. The session doesn't settle it by guessing, and goes on with
  other ready work meanwhile. The reason is not recorded.
- **No plan, state, next-steps, decision or summary files:** plans and state
  live in the tracker, and decisions in the issue that records them and the
  commit that applies them, because an agent can't tell a stale note from a rule
  in force.

## Merging and closing

- **A session merges its own step pull request when CI is green and the
  description shows the check.** The reason is not recorded.
- **Release pull requests, such as #80 S2 and #85 S2, and tags wait for
  @mmcky.** The reason is not recorded.
- **@mmcky closes tasks,** because a merge can't tell whether a task's goal has
  been met. When a task's done-when is met, the session posts the evidence on the
  task and names the task under *Needs from a person* in the tracker's status
  block. When that block newly names a person, the session also posts one short
  comment on the tracker that mentions them, because an edit to a body notifies
  nobody. While it waits, the session may start a task whose only open blocker is
  that task.

## Before each kind of work, read

- **Before you change what goes into a notebook** (a translator, the builder, or
  a fixture under `tests/`), read `tests/README.md`. A pull request that changes
  notebook content runs `nox -s update-references` to rewrite the reference
  notebooks, and its description says why each reference changed. The reason is
  not recorded.
- **Before you run or change the tests or a nox session,** read `TESTING.md`.
- **Before you build a QuantEcon lecture series with this package,** such as to
  check a release, read `TESTING_QUANTECON.md`.
- **Before you add, remove or rename an option,** read
  `docs/config-extension-notebooks.md` and `docs/migration.md`, the pages that
  describe the options. `tests/test_docs.py` fails if a page or `README.md` names
  an option that `setup()` doesn't register, or if the migration page's table of
  removed options differs from the list `setup()` warns about.

## Writing code and documentation

- **Keep changes small and the code deliberately simple,** to lower long-term
  maintenance costs: small, focused functions, clear names, and the standard
  library and the helpers in `sphinx_tojupyter/` before a new dependency.
- **Follow PEP 8, add type hints where they are obvious, and fail fast with a
  helpful message rather than passing silently.** The reason is not recorded.
- **Why a surprising choice or a trade-off was made is a short comment at the
  code,** and the message of the commit that makes it. The reason is not
  recorded.
- **Documentation is updated in place under `docs/`, with the change it
  describes,** rather than in a new overview or summary document, because a copy
  and its original are updated at different times, sooner or later disagree, and
  a reader can't tell which is right.
- **No ad-hoc new top-level folders or parallel documentation trees.** The
  reason is not recorded.
- **Capture long `gh` output in a file, such as under `/tmp`, and read it from
  there,** so that the result can be viewed reliably.
