# Test fixtures

Each folder here that holds a `conf.py` is a small Sphinx project, a fixture,
built with the `jupyter` builder by the tests.

## Reference notebooks

A fixture that keeps an `ipynb/` folder holds there the notebooks the builder is
expected to write for it, at the same paths. Today every fixture but
`images_embed` and `images_embed_glue` does; `test_images_embed.py` checks those two.

`test_references.py` builds each such fixture, with warnings as errors, and
compares every notebook it writes with its reference. Notebooks match when they
hold the same cells with the same types, sources and attachments; cell ids,
metadata and outputs are not compared, because the builder gives each cell a
random id and records the build time. A notebook with no reference, or a
reference the build no longer writes, also fails.

When a change to what goes into a notebook is meant, rewrite the references and
say in the pull request why each one changed:

```bash
nox -s update-references            # every fixture with references
nox -s update-references -- base    # only the fixtures named
```

Only references whose content changed are rewritten, so `git diff` shows the
notebooks the change reaches. Naming a fixture that has no `ipynb/` folder yet
creates one.

## Running the tests

```bash
nox -s tests-3.12                   # every pytest test, on each tested Sphinx version
python -m pytest tests/test_references.py   # in an environment with `.[test]` installed
```
