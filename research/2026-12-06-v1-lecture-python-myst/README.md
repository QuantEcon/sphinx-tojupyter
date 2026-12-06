# lecture-python.myst built with 0.6.0, 0.8.0 and the 1.0 candidate (2026-12-06)

The record #85 S3 asks for. `lecture-python.myst` (cc3b856), which pins
sphinx-tojupyter 0.6.0, was built with 0.6.0 and 0.8.0 from PyPI, and with
the 1.0 candidate. This folder holds what `scripts/check_links.py` reports on
each build, how the candidate's notebooks differ from 0.8.0's, and how
0.8.0's differ from 0.6.0's. Each kind of difference is mapped to a line of
`CHANGELOG.md`.

The candidate is `main` at 5b7bb57 with this pull request's fix to MyST hard
line breaks (d22ed2b, below). Its `setup.py` still says `v0.8.0` until #85
S2 sets 1.0.0, so `pip show` reports 0.8.0 for it.

## Result

| sphinx-tojupyter | Notebooks | Links | Problems | Output |
|---|---|---|---|---|
| candidate (d22ed2b) | 165 | 8853 | **1** | [lecture-python.myst-links.txt](lecture-python.myst-links.txt) |
| 0.8.0 | 165 | 8813 | 1 | [lecture-python.myst-0.8.0-links.txt](lecture-python.myst-0.8.0-links.txt) |
| 0.6.0 | 165 | 8516 | 253 | [lecture-python.myst-0.6.0-links.txt](lecture-python.myst-0.6.0-links.txt) |

- **One problem is left in the candidate's notebooks, and it is the series' own.** `theil_2` links to its companion lecture as `https://python.quantecon.org/theil_1.html#certainty-equiv-theil1`, and `theil_1.html` has no such id. In `theil_1.md` the label `(certainty_equiv_theil1)=` stands before the `{raw} jupyter` block of the notebook header, not before the title, and the HTML build leaves that block out with the label's id. The website's own link from `theil_2.html` (`href="theil_1.html#certainty-equiv-theil1"`) is broken the same way. The fix is in the series: move the label below the raw block, to just before the title. 0.8.0 and 0.6.0 report the same problem.
- **0.6.0's other 252 problems are in-notebook links with no anchor:** links to exercises, solutions and sphinx-proof blocks, for which 0.8.0 added anchors.
- **The candidate has 40 more links than 0.8.0:** its 20 footnotes' references and labels are markdown links, which 0.8.0 wrote as HTML `<a href>`, which the check doesn't read as links. 0.8.0 has 297 more than 0.6.0, from the references 0.8.0 turned from plain text into links.
- **Every kind of difference maps to a changelog line, and none is unmapped,** for both comparisons. [classify.py](classify.py) (0.8.0 to the candidate) and [classify060.py](classify060.py) (0.6.0 to 0.8.0) sorted each difference in the top-level fields, the metadata, the cell ids and every field of every cell into a kind, and left none unsorted ([lecture-python.myst-differences.txt](lecture-python.myst-differences.txt), [lecture-python.myst-0.8.0-differences.txt](lecture-python.myst-0.8.0-differences.txt)). Each gives a cell a kind only when the new text is exactly the old text rewritten as the kind says, so a changed word, anchor id or link target would be left unsorted. On the two series of #85 S1, `classify.py` gives the same output as S1's. The tables below list the kinds.
- **Nothing else differs.**
  - Each version writes the same 165 notebooks. The one notebook copied from `_static/` is identical in all three builds.
  - The 96 other files in the notebook build are byte for byte the same with 0.8.0 and the candidate. With 0.6.0, `_static/proof.css` and `_static/exercise.css` are missing: sphinx-proof and sphinx-exercise write them when the build finishes, and 0.6.0's builder ended the process before that. 0.7.0's changelog has the fix: "**Exit status of the `jupyter` builder** (#69): `finish()` no longer calls `exit()`".
  - No cell differs in its metadata, attachments, outputs or execution count, in either comparison. The code cells that became markdown had no outputs and no execution count to lose.
  - The three versions give the same 78 warnings in the notebook build ([lecture-python.myst-warnings.txt](lecture-python.myst-warnings.txt)), all from execution being off: 75 `undefined label` warnings for figures that code cells name in their metadata (`mystnb: figure: name:`), which exist only with outputs, and 3 glue keys that only execution writes. So the series' CI, which builds the notebooks with `-W`, fails no more with 1.0 than with 0.6.0. The candidate's HTML build gives 154 ([lecture-python.myst-html-warnings.txt](lecture-python.myst-html-warnings.txt)): the same 75, and 79 from Pygments, which can't lex `!pip install …` cells as Python.

## What these builds found

**A MyST hard line break ran the words on each side together.** MyST passes a line that ends in two spaces or a backslash on as a raw `<br />` for HTML followed by a raw `\\` for LaTeX. 0.6.0 and 0.8.0 wrote the LaTeX half and a new paragraph. The candidate leaves raw LaTeX out (#84), and raw HTML too by default, so in `navy_captain` "where we borrow" and "loss parameters" became "where we borrowloss parameters". The series has this one hard break. This pull request writes the hard break as `<br />`, whatever `tojupyter_drop_raw_html` says, with a test (`tests/test_raw.py`) and a changelog line. The builds above are with the fix.

**`check_links.py` reported 12 problems that weren't.** The check in `tests/anchor_check.py` now reads these cases as Jupyter does, with a test for each in `tests/test_anchor_check.py`:

| Reported | Notebooks | Why it isn't a problem |
|---|---|---|
| 9 links such as `[R/n - 1](-\bar{b})` | `finite_markov`, `misspecified_recovery`, `rational_learning_re`, `two_computation` | They are inside math, which Jupyter renders first. A link that starts inside `$…$` or `$$…$$` is no longer checked. Math, like Jupyter's, ends at a blank line and doesn't end at `\$`, so no link outside math is skipped: these 9 are the only links the change skips in the three builds |
| `[Maximum likelihood estimation with `statsmodels`](#Maximum-likelihood-estimation-with-statsmodels)` | `mle` | A `{contents}` link to a heading with inline code. Jupyter takes a heading's id from its rendered text, without backticks |
| a `{code-cell}` block is not a code cell | `markov_perf` | The block has a `:load:` option, so the code cell holds the file it names. The check now compares the file |
| a `{code-cell}` block is not a code cell | `cross_product_trick` | The block is empty. The check leaves out a block with no code |

`continuous_time_mcs` and `lecture-python-intro`, built for #85 S1 ([research/2026-12-06-v1-lecture-builds/](../2026-12-06-v1-lecture-builds/)), still have 0 problems, with the same link counts, with both 0.8.0 and the candidate.

**One notebook is not the same in two builds.** myst-parser gives each numbered amsmath environment (`\begin{equation}` without `*`) a random id, `equation-` and a uuid4, and sphinx-tojupyter writes an anchor for it. `divergence_measures` has 3. Two builds of the candidate differ only in those 3 anchors (and in the hard-break fix, between the build before it and the one after). The changelog's "Two builds of the same sources write the same bytes" doesn't hold for such a page. Nothing can link to such an id, since it changes on every build. This is listed for @mmcky in the pull request.

## 0.8.0 to the candidate: each kind of difference, and the changelog line for it

The counts are cells, or notebooks for the metadata and ids. A run of cells that changes together counts once, and a cell with two kinds counts under each. All quoted lines are from the 1.0.0 entry in `CHANGELOG.md`.

| Difference | Count | Changelog line |
|---|---|---|
| `metadata.date` (the build time) is gone | 164 | Changed: "Two builds of the same sources write the same bytes … Notebooks no longer record the build time in `metadata.date`" |
| Every cell id is the first 8 hex digits of the SHA-256 of its source (0.8.0's were random) | 164 | the same line: "each cell's id is the first 8 hex digits of the SHA-256 of its source" |
| `kernelspec` comes from the page's front matter (`Python 3 (ipykernel)` 109, `Python 3` 55), its `language` is `python` rather than `python3`, and `language_info` is `{"name": "python"}` rather than absent | 164 | Changed: "**Kernel metadata** … A notebook's `kernelspec` is the one in its page's MyST front matter … Its `language` is the kernel's language: `python` for a Python kernel, also where the kernelspec says `python3` … `language_info.name` is set from it" |
| A fenced ```` ```ipython3 ```` (1), ```` ```python ```` (2) or ```` ```python3 ```` (1) block is markdown code rather than a code cell, on pages with a `jupytext` header | 4 | Changed: "In a notebook that MyST-NB reads, the code cells are its `{code-cell}` blocks … a `{code-block}` or fenced block is markdown code, whatever `tojupyter_lang_synonyms` says" |
| All of a `note` is in its blockquote. 0.8.0 quoted only its first paragraph, and sometimes only that paragraph's first line | 152 | Changed: "**Every admonition is a blockquote led by its bold kind or title** … Only `note` was before, and only its first paragraph was in the blockquote" |
| A `hint` (6), `seealso` (7), `warning` (4) or `important` (1) is a blockquote led by its bold label, `>**Hint**` and so on. 0.8.0 wrote its text unlabelled and unquoted | 18 | the same line: "`warning`, `tip` and the other kinds lost their label" |
| A titled `admonition` is a blockquote led by `>**Title**`. 0.8.0 wrote the title as a heading, which started a new cell, and the text after it unquoted; the blockquote now stays in the cell before | 33 | the same line: "a titled `admonition`'s title became a heading at the current section level" |
| A blank line between a named note's `<a id>` anchor and its blockquote, which changes nothing rendered | 1 | the same line: the blockquote form it describes |
| Footnotes are markdown: the reference is `<sup><a id='x-link'></a>[[n]](#x)</sup>`, and the footnote an anchor and `**[[n]](#x-link)**` rather than a `<p><a …>` HTML block | 29 | Fixed: "**Footnotes are markdown under `tojupyter_target_html`** … the reference in the text, `<sup>[[1]](#id)</sup>`, is a markdown link too" |
| A MyST hard line break is `<br />` rather than `\\` and a new paragraph | 1 | Fixed: "**A MyST hard line break is `<br />`** (#85)", added by this pull request |
| A numbered amsmath equation's anchor has a new random id | 1 | none: not a change between versions, as two builds of the same version differ the same way. See above |

Where a blockquote ends, 0.8.0 sometimes left two blank lines and the candidate leaves one. `classify.py` lets such a blank line go, as it changes nothing rendered.

The changes for which 1.0.0's changelog has a line but this series shows no difference: no `raw` block for LaTeX; no removed option set; the module moves, which change no notebook.

## 0.6.0 to 0.8.0: each kind of difference, and the changelog line for it

The counts are cells, or notebooks for the metadata and ids. An anchor in a cell of its own, which 0.8.0 adds where the block it marks follows a code cell, counts under the block. All quoted lines are from the 0.8.0 entry in `CHANGELOG.md`, except the last.

| Difference | Count | Changelog line |
|---|---|---|
| `metadata.date`, the build time, differs | 164 | none: both versions record it |
| Cell ids differ | 164 | none: both versions' ids are random |
| An `<a id>` anchor before an exercise (430) or a solution (424) | 854 | Fixed: "**Anchors for proof, exercise and admonition blocks** (#79, #32, #60). Each sphinx-proof directive, each sphinx-exercise exercise and solution … gets an `<a id='…'></a>` for each of its ids, at the end of the cell before it" |
| An `<a id>` anchor before a sphinx-proof block (theorem, definition, proposition and so on) | 162 | the same line |
| An `<a id>` anchor, indented, before a labelled equation in a list (`cass_fiscal`, `var_dmd`) | 2 | Fixed: "A labelled equation inside a list keeps its anchor" |
| Plain text such as "Exercise 135.1" is a link: to an id in the notebook (239) or on another page of the website (28) | 267 | Fixed: "`{numref}` links, and sphinx-exercise's `{ref}` to an exercise without a title, are links. They were plain text" |
| A numbered amsmath equation's anchor has a new random id | 1 | none: as above |
| `_static/proof.css` and `_static/exercise.css` are written | 2 files | 0.7.0, Fixed: "**Exit status of the `jupyter` builder** (#69): `finish()` no longer calls `exit()`" |

0.8.0's other link changes (targets from a subfolder, `<urlpath>#id` on the same page, pages with a dot in their name, spaces at the ends of a link's text) and exercise titles show no difference here: the series has no subfolders or dotted page names, and no link or title they would change.

## How the notebooks and HTML were built

As the series' CI does, with notebook execution off, as `TESTING_QUANTECON.md` describes. The `lectures/` folder was copied into a working folder and `execute: execute_notebooks:` in its `_config.yml` set to `"off"`. Nothing else changed. Then:

```bash
jb build lectures -n --keep-going --path-output ./ --builder=custom --custom-builder=jupyter
jb build lectures --path-output ./ -n --keep-going      # HTML, with the candidate
python scripts/check_links.py _build/jupyter <HTML build>/_build/html --urlpath https://python.quantecon.org/ --sources lectures
python classify.py <0.8.0 build>/_build/jupyter <candidate build>/_build/jupyter
python classify060.py <0.6.0 build>/_build/jupyter <0.8.0 build>/_build/jupyter https://python.quantecon.org/
```

The series' CI builds the notebooks with `-W` too; here `-W` was left out so that every warning is listed. Each build's notebooks were checked against the candidate's HTML build. [compare.py](../2026-12-06-v1-lecture-builds/compare.py) from #85 S1 lists each difference line by line; its output, about 300 KB for each comparison, is not kept here.

The three builds used the same packages ([lecture-python.myst-packages.txt](lecture-python.myst-packages.txt)), apart from sphinx-tojupyter:
- Python 3.13.18, and the pins of the series' `environment.yml`: jupyter-book 1.0.4.post1, quantecon-book-theme 0.22.2, sphinxext-rediraffe 0.3.0, sphinx-exercise 1.2.2, sphinx-proof 0.4.1, sphinxcontrib-youtube 1.5.0, sphinx-togglebutton 0.4.5, sphinx-reredirects 1.1.0;
- Sphinx 7.4.7, docutils 0.21.2, myst-parser 3.0.1, myst-nb 1.4.0, nbformat 5.11.1 and sphinxcontrib-bibtex 2.7.0, which jupyter-book brings;
- sphinx-tojupyter, installed with `pip install --no-deps`: from a checkout of d22ed2b for the candidate, and as `sphinx-tojupyter==0.8.0` and `==0.6.0` from PyPI.

The series' own code never ran.
