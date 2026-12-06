# Test fixtures

Each folder here that holds a `conf.py` is a small Sphinx project, a fixture,
built with the `jupyter` builder by the tests.

## Reference notebooks

A fixture that keeps an `ipynb/` folder holds there the notebooks the builder is
expected to write for it, at the same paths. Every fixture does. A fixture
that uses myst-nb, which reads `.ipynb` files as sources, excludes `ipynb` in
its `conf.py`.

`test_references.py` builds each such fixture, with warnings as errors, and
compares every notebook it writes with its reference. Notebooks match when they
hold the same cells with the same ids, types, sources and attachments; metadata
and outputs are not compared. The builder derives each cell's id from its
source, so an unchanged cell keeps its id. A notebook with no reference, or a
reference the build no longer writes, also fails, and so does a fixture whose
second build writes different bytes.

When a change to what goes into a notebook is meant, rewrite the references and
say in the pull request why each one changed:

```bash
nox -s update-references            # every fixture with references
nox -s update-references -- base    # only the fixtures named
```

Only references whose content changed are rewritten, so `git diff` shows the
notebooks the change reaches. Naming a fixture that has no `ipynb/` folder yet
creates one.

## Links, anchors and code cells

`tests/myst_lecture` is a lecture-like MyST project (see its README).
`test_myst_lecture.py` builds it with links to a website
(`tojupyter_target_html` and a `tojupyter_urlpath`, as QuantEcon lectures set
them) and with relative links between notebooks, and also builds
`tests/sphinx_proof`. `anchor_check.check()` lists every problem in the
notebooks:

- an in-notebook link `](#id)` with no `<a id='id'>` in the notebook (a
  `{contents}` link may target a heading by its text instead);
- a relative link to a notebook or file that doesn't exist, or to an id the
  notebook has no anchor for;
- a website link that isn't `<urlpath><page path>.html#id` for a page and id
  the fixture's HTML build has;
- a notebook that fails `nbformat.validate`, or a `{code-cell}` block that is
  not a code cell.

It reads a notebook as Jupyter does: a link inside math is not a link, and a
heading's id leaves out the backticks of its inline code. A `{code-cell}` block
with `:load:` holds the file it names, and an empty block is not checked.
`test_anchor_check.py` tests these cases.

A test fails on any problem not listed in `DEFECTS`, the links known to be
broken; none is known today. Each entry there is a strict `xfail` test naming
the issue that fixes it, so the fix fails that test until the entry is deleted.
A script that checks a real lecture series can import `anchor_check` too, as
`scripts/check_links.py` does.

## Running the tests

```bash
nox -s tests-3.12                   # every pytest test, on each Sphinx version Python 3.12 runs
python -m pytest tests/test_references.py   # with the packages TESTING.md lists installed
```

`TESTING.md` describes every nox session and what CI runs.
