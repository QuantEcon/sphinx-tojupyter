# Lecture builds before 0.8.0 (2026-12-06)

The record #80 S1 asks for. It holds the output of `scripts/check_links.py` on
notebooks built from sphinx-tojupyter `main` at e927316 (after #78 and #79),
for `continuous_time_mcs` (#80's check) and for `lecture-python-intro` (which
#85 checks for 1.0).

## Result

| Series | sphinx-tojupyter | Notebooks | Links | Problems | Output |
|---|---|---|---|---|---|
| continuous_time_mcs | `main` (e927316) | 11 | 230 | **0** | [continuous_time_mcs.txt](continuous_time_mcs.txt) |
| continuous_time_mcs | 0.6.0, the series' pin today | 11 | 230 | 25 | [continuous_time_mcs-0.6.0.txt](continuous_time_mcs-0.6.0.txt) |
| lecture-python-intro | `main` (e927316) | 63 | 1135 | 5 | [lecture-python-intro.txt](lecture-python-intro.txt) |
| lecture-python-intro | #79 S2 | 63 | 1135 | **0** | [lecture-python-intro-79-s2.txt](lecture-python-intro-79-s2.txt) |

- **continuous_time_mcs passes #80's second check on `main`.** It has 69 links into
  `https://continuous-time-mcs.quantecon.org/`: 18 to a page and 51 to a page and anchor.
  Each names a page and id of the series' HTML build. All 137 `](#id)` links
  have a target in their notebook. The other 24 links go to other sites and
  aren't checked. Every notebook passes `nbformat.validate`, and every
  `{code-cell}` block is a code cell.
- **With 0.6.0**, the same series has 25 broken in-notebook links: `{prf:ref}`
  links to theorems, lemmas, corollaries, examples and an algorithm, e.g.
  `ergodicity.ipynb: [Corollary 8.1](#perimposs)`. #79 fixed these. Its links into
  the website were already right, because the series keeps every page in one
  folder and no page name contains a dot.
- **lecture-python-intro on `main` has 5 broken links**, all in `networks.ipynb`:
  `{numref}` links to named figures, e.g. `[Fig. 50.2](#poverty-trap-2)`. The
  figure (`:name: poverty_trap_2`) gets no `<a id>` in the notebook. With 0.6.0
  these were plain text, `Fig. 50.2`. #79 made `{numref}` write links but gave
  anchors only to proof, exercise and admonition blocks, not to figures. A
  release with `main` as it is would turn this plain text into links that go
  nowhere. @mmcky ruled to fix it before 0.8.0, as #79 S2, which gives named
  figures, tables and code blocks anchors: lecture-python-intro then has 0
  problems.
- The 63 lecture-python-intro notebooks include 6 that the build copies
  unchanged from `_static/` (e.g. `_static/lecture_specific/networks/figures.ipynb`).

## How the notebooks and HTML were built

As each series' CI does (`.github/workflows/ci.yml`), with notebook execution off.
Download notebooks carry no outputs, but execution decides which figures exist.
A figure named in a code cell's metadata (`mystnb: figure: name:`) exists only
once the cell runs. With execution off, the 52 references to such figures in
lecture-python-intro are undefined labels, written as text, so this check
doesn't see them. With execution on they are links, and on `main` their
notebooks have no anchor for them, which these builds missed (#92). #79 S2
writes the anchor before the cell, and `tests/test_myst_lecture.py` checks it
with execution on. The series' own code was not run here.
Each series' `lectures/` folder was copied, and `execute_notebooks` in its
`_config.yml` set to `"off"`. Nothing else changed. Then:

```bash
jb build lectures --path-output ./ --builder=custom --custom-builder=jupyter
jb build lectures --path-output ./ -n --keep-going      # HTML
python scripts/check_links.py _build/jupyter _build/html --urlpath <tojupyter_urlpath> --sources lectures
```

| | continuous_time_mcs | lecture-python-intro |
|---|---|---|
| Commit | 809815e | aeef796 |
| `tojupyter_urlpath` | `https://continuous-time-mcs.quantecon.org/` | `https://intro.quantecon.org/` |
| Packages | its `environment.yml` pins: jupyter-book 1.0.4.post1, quantecon-book-theme 0.22.0, sphinx-proof 0.4.0, sphinx-exercise 1.2.2, sphinxext-rediraffe 0.3.0, sphinxcontrib-youtube 1.5.0, sphinx-togglebutton 0.4.5 | its pins: jupyter-book 1.0.4.post1, quantecon-book-theme 0.22.2, sphinx-proof 0.4.1, sphinx-exercise 1.2.2, sphinxext-rediraffe 0.3.0, sphinxcontrib-youtube 1.5.0, sphinx-togglebutton 0.4.5, sphinx-reredirects 1.1.0 |

Both builds used Python 3.13.18, Sphinx 7.4.7, docutils 0.21.2, myst-parser 3.0.1,
myst-nb 1.4.0 and sphinxcontrib-bibtex 2.7.0, which jupyter-book 1.0.4.post1 brings.
sphinx-tojupyter came from this repository (`pip install -e .`) in place of the series' 0.6.0 pin. The
0.6.0 row used `sphinx-tojupyter==0.6.0` from PyPI, and the same HTML build.

Warnings, all from execution being off, and the same in both builds:
- continuous_time_mcs: `markov_prop.md` glues a figure (`flow_fig`) that only
  execution produces, so its `{ref}` is undefined and written as text.
- lecture-python-intro: 52 `undefined label` warnings, for figures that code
  cells name in their metadata (`mystnb: figure: name:`). With no outputs these
  figures don't exist, so their `{numref}`s are text in both builds. In the
  series' own builds, which execute, they are links (see above).
- In the HTML builds, Pygments can't lex `!pip install …` cells as Python.
