# myst_lecture

A lecture-like MyST project, modelled on `ergodicity.md` in
QuantEcon/continuous_time_mcs, whose notebooks `tests/test_myst_lecture.py`
checks for broken links, missing anchors, invalid notebooks and `{code-cell}`
blocks that did not become code cells (see `tests/anchor_check.py`).
`tests/test_references.py` also compares its notebooks with `ipynb/`, built
with `conf.py` as it is.

| Page | What it holds |
|------|---------------|
| `index.md` | a numbered toctree, links to a page and to a section of the dotted page, and the bibliography |
| `intro.md` | labelled sections, a `{contents}` block, a footnote, a citation, labelled equations (one inside a list), two numbered amsmath `equation` environments (one inside a list), a `prf:theorem`, a `prf:algorithm`, a named admonition, a `{code-cell}`, a `{code-block}`, a fenced code block, and links to every kind of target on every page |
| `sub/kolmogorov.fwd.md` | a page whose name holds a dot, a labelled section and equation, a `{code-cell}`, a figure, a table and a captioned `{code-block}` named with `:name:`, a figure labelled with `(label)=`, `{numref}` links to each, and links to the root and to a sibling |
| `sub/ergodicity.md` | a tagged `{code-cell}`, `prf:theorem`, `prf:proof` and `prf:corollary`, two exercises with solutions, a citation, `{ref}`, `{eq}`, `{prf:ref}` and `{numref}` links, untitled `{ref}` links to an exercise and a solution, and links to the root |

Most link texts name where the link starts and what it targets ("ergodicity to
root theorem"), so a test can name a link by its notebook and text.

The toctree lists pages only (`:maxdepth: 1`). Listing their sections too
would make `index.ipynb` differ between Sphinx versions: with Sphinx 7.4 and
myst-parser 4, a toctree entry for a labelled section links to the heading's
own id (`intro.html#overview`), and with Sphinx 8 and later to its label
(`intro.html#intro-overview`).

Build it by hand with:

```bash
python -m sphinx -b jupyter tests/myst_lecture tests/myst_lecture/_build/jupyter
python -m sphinx -b jupyter -D tojupyter_target_html=0 tests/myst_lecture tests/myst_lecture/_build/relative
```

It needs `myst-nb`, `sphinx-proof`, `sphinx-exercise` and `sphinxcontrib-bibtex`.
