# Lecture builds with the 1.0 candidate (2026-12-06)

The record #85 S1 asks for. `continuous_time_mcs` and `lecture-python-intro`
were built with the 1.0 candidate, sphinx-tojupyter `main` at d88848d, and
with 0.8.0 from PyPI. This folder holds what `scripts/check_links.py` reports
on each build, and how the candidate's notebooks differ from 0.8.0's. Each
kind of difference is mapped to a line of the 1.0.0 entry in `CHANGELOG.md`.

The candidate is installed from d88848d, whose `setup.py` still says `v0.8.0`
until #85 S2 sets 1.0.0, so `pip show` reports 0.8.0 for both builds.

The candidate was first built at 09dd423. After #81 S5 and #83 S3 merged, it
was built again at d88848d, with the HTML. The notebooks and every other
output file were byte for byte the same as 09dd423's, and so were the
warnings, `check_links.py`'s reports and the comparisons below.

## Result

| Series | sphinx-tojupyter | Notebooks | Links | Problems | Output |
|---|---|---|---|---|---|
| continuous_time_mcs | candidate (d88848d) | 11 | 246 | **0** | [continuous_time_mcs-links.txt](continuous_time_mcs-links.txt) |
| continuous_time_mcs | 0.8.0 | 11 | 230 | 0 | [continuous_time_mcs-0.8.0-links.txt](continuous_time_mcs-0.8.0-links.txt) |
| lecture-python-intro | candidate (d88848d) | 63 | 1135 | **0** | [lecture-python-intro-links.txt](lecture-python-intro-links.txt) |
| lecture-python-intro | 0.8.0 | 63 | 1135 | 0 | [lecture-python-intro-0.8.0-links.txt](lecture-python-intro-0.8.0-links.txt) |

- **#85's first check passes for both series.** In the candidate's notebooks:
  - every link that starts with the series' `tojupyter_urlpath` names a page and anchor, or a file under `_static/`, that the series' HTML build produces;
  - every `](#id)` link has a target in its notebook;
  - every notebook passes `nbformat.validate`;
  - every `{code-cell}` block in the sources is a code cell.
- **continuous_time_mcs has 16 more links with the candidate.** Its 8 footnotes each gain two markdown links: the reference in the text, `<sup><a id='fnpde-link'></a>[[2]](#fnpde)</sup>`, and the label that links back to it, `**[[2]](#fnpde-link)**`. 0.8.0 wrote both as HTML `<a href>`, which the check doesn't read as links. lecture-python-intro has no footnotes.
- **#85's second check passes: every kind of difference maps to a changelog line, and none is unmapped.** The table below lists them. [classify.py](classify.py) sorted each difference in the top-level fields, the metadata, the cell ids and every field of every cell into a kind, and left none unsorted ([continuous_time_mcs-differences.txt](continuous_time_mcs-differences.txt), [lecture-python-intro-differences.txt](lecture-python-intro-differences.txt)). It gives a cell a kind only when the new text is exactly the old text rewritten as the kind says, so a changed word, anchor id or link target would be left unsorted. [compare.py](compare.py) lists each difference line by line, in the 11 and 57 notebooks that aren't byte for byte the same ([continuous_time_mcs-diff.txt](continuous_time_mcs-diff.txt), [lecture-python-intro-diff.txt](lecture-python-intro-diff.txt)).
- **Nothing else differs.**
  - Each series writes the same set of notebooks with both versions. The files besides notebooks (4 for continuous_time_mcs, 41 for lecture-python-intro) are byte for byte the same.
  - lecture-python-intro's 6 notebooks copied unchanged from `_static/` are identical.
  - No cell differs in its metadata, attachments, outputs or execution count. The code cells that became markdown had no outputs and no execution count to lose.
  - Both versions give the same warnings: 2 for continuous_time_mcs and 52 for lecture-python-intro, listed below.

## Each kind of difference, and the changelog line for it

The counts are cells or notebooks, continuous_time_mcs + lecture-python-intro. All quoted lines are from the 1.0.0 entry in `CHANGELOG.md`.

| Difference | ctmc | intro | Changelog line |
|---|---|---|---|
| `metadata.date` (the build time) is gone | 11 | 57 | Changed: "Two builds of the same sources write the same bytes … Notebooks no longer record the build time in `metadata.date`" |
| Every cell id is the first 8 hex digits of the SHA-256 of its source (0.8.0's were random) | 11 | 57 | the same line: "each cell's id is the first 8 hex digits of the SHA-256 of its source" |
| `kernelspec` comes from the page's front matter where it has one (`Python 3`, `Python 3 (ipykernel)`), its `language` is `python` rather than `python3`, and `language_info` is `{"name": "python"}` rather than absent | 11 | 57 | Changed: "**Kernel metadata** … A notebook's `kernelspec` is the one in its page's MyST front matter … Its `language` is the kernel's language: `python` for a Python kernel, also where the kernelspec says `python3` … `language_info.name` is set from it" |
| A fenced block in an exercise statement, ```` ```ipython3 ````, ```` ```python ```` or ```` ```python3 ````, is markdown code rather than a code cell, on pages with a `jupytext` header: `kolmogorov_bwd`, `markov_chains_I`, `markov_chains_II`, `lln_clt_intro` | 1 | 3 | Changed: "In a notebook that MyST-NB reads, the code cells are its `{code-cell}` blocks … a `{code-block}` or fenced block is markdown code, whatever `tojupyter_lang_synonyms` says" |
| A `note`'s paragraphs after the first are in its blockquote (0.8.0 quoted only the first) | 1 | 37 | Changed: "**Every admonition is a blockquote led by its bold kind or title** … Only `note` was before, and only its first paragraph was in the blockquote" |
| A `seealso` or `tip` is a blockquote led by `>**See also**` (5) or `>**Tip**` (1). 0.8.0 wrote its text unlabelled and unquoted | 0 | 6 | the same line: "`>**See also**` … `warning`, `tip` and the other kinds lost their label" |
| A blank line between a named note's `<a id>` anchor and its blockquote (`lln_clt_intro`), which changes nothing rendered | 0 | 1 | the same line: the blockquote form it describes |
| Footnotes are markdown: the reference is `<sup><a id='x-link'></a>[[n]](#x)</sup>`, and the footnote an anchor and `**[[n]](#x-link)**` rather than a `<p><a …>` HTML block | 11 | 0 | Fixed: "**Footnotes are markdown under `tojupyter_target_html`** … It is now a markdown paragraph, an anchor and a bold label … the reference in the text, `<sup>[[1]](#id)</sup>`, is a markdown link too" |

This pull request adds the words "and only its first paragraph was in the blockquote" to that changelog line. Before, it said only that `note` was a blockquote, which suggested 0.8.0's notes were already right; these builds show they weren't.

The changes for which 1.0.0's changelog has a line but these series show no difference:
- no raw LaTeX: neither series has a `raw` block for LaTeX;
- no removed-option warnings: neither series sets a removed option;
- the module moves, which change no notebook.

## `ergodicity.ipynb`

#85 asks HumphreyYang to re-check `continuous_time_mcs`' `ergodicity.ipynb` once this merges. Compared with 0.8.0, its differences are:
- the metadata and cell ids above;
- one cell, 19: the note on aperiodicity keeps its later paragraphs in the blockquote.

It has 0 link problems, as with 0.8.0.

## How the notebooks and HTML were built

As each series' CI does, with notebook execution off, as `TESTING_QUANTECON.md` describes.
Each series' `lectures/` folder was copied into a working folder and
`execute: execute_notebooks:` in its `_config.yml` set to `"off"`. Nothing else changed. Then:

```bash
jb build lectures --path-output ./ --builder=custom --custom-builder=jupyter
jb build lectures --path-output ./ -n --keep-going      # HTML, once per series, with the candidate
python scripts/check_links.py _build/jupyter _build/html --urlpath <tojupyter_urlpath> --sources lectures
python classify.py <0.8.0 build>/_build/jupyter <candidate build>/_build/jupyter
python compare.py <0.8.0 build>/_build/jupyter <candidate build>/_build/jupyter
```

The 0.8.0 notebooks were checked against the same HTML build as the candidate's.

| | continuous_time_mcs | lecture-python-intro |
|---|---|---|
| Commit | 809815e | aeef796 |
| `tojupyter_urlpath` | `https://continuous-time-mcs.quantecon.org/` | `https://intro.quantecon.org/` |
| Packages | its `environment.yml` pins: jupyter-book 1.0.4.post1, quantecon-book-theme 0.22.0, sphinx-proof 0.4.0, sphinx-exercise 1.2.2, sphinxext-rediraffe 0.3.0, sphinxcontrib-youtube 1.5.0, sphinx-togglebutton 0.4.5 | its pins: jupyter-book 1.0.4.post1, quantecon-book-theme 0.22.2, sphinx-proof 0.4.1, sphinx-exercise 1.2.2, sphinxext-rediraffe 0.3.0, sphinxcontrib-youtube 1.5.0, sphinx-togglebutton 0.4.5, sphinx-reredirects 1.1.0 |

Both series used:
- Python 3.13.18, Sphinx 7.4.7, docutils 0.21.2, myst-parser 3.0.1, myst-nb 1.4.0, nbformat 5.11.1 and sphinxcontrib-bibtex 2.7.0, which jupyter-book 1.0.4.post1 brings;
- sphinx-tojupyter, installed with `pip install --no-deps`: from a checkout of d88848d for the candidate, and as `sphinx-tojupyter==0.8.0` for 0.8.0.

Warnings, the same with both versions, and all from execution being off:
- continuous_time_mcs: `markov_prop.md` glues a figure (`flow_fig`) that only execution produces, so the glue finds no key and its `{ref}` is undefined and written as text.
- lecture-python-intro: 52 `undefined label` warnings, for figures that code cells name in their metadata (`mystnb: figure: name:`). With no outputs these figures don't exist, so their `{numref}`s are text in both builds. `tests/test_myst_lecture.py` checks links to such figures with execution on.
- In the HTML builds, Pygments can't lex `!pip install …` cells as Python.
- continuous_time_mcs' HTML build also gives "numref reference target not found: memoryless-ex-1" for `memoryless.md`, its own reference.
