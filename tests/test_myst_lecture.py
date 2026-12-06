"""Links, anchors, validity and code cells in notebooks of a lecture-like project.

tests/myst_lecture is built with the jupyter builder in two configurations:
`website`, its conf.py, which has continuous_time_mcs's settings and links
other pages to https://example.org/lectures/, and `relative`
(`-D tojupyter_target_html=0`), which links them as notebooks. Its HTML build
is the website that `website` links must reach. tests/sphinx_proof is checked
as it is configured, with relative links. anchor_check.check() lists every
broken link, missing anchor, invalid notebook and {code-cell} block that did
not become a code cell.

The links that are broken today are listed in DEFECTS, by notebook and link
text, under the issue that fixes them. test_no_problems_but_known_defects fails
on any other problem, so a link or anchor that works today cannot break
unnoticed. Each defect is a strict xfail test, which fails once the defect is
fixed, so that its entry here is deleted along with the fix.
"""
import subprocess
import sys
from pathlib import Path

import pytest

import anchor_check

pytest.importorskip("sphinx_proof")
pytest.importorskip("sphinx_exercise")
pytest.importorskip("sphinxcontrib.bibtex")

TESTS = Path(__file__).parent
FIXTURE = TESTS / "myst_lecture"
URLPATH = "https://example.org/lectures/"

BUILDS = {
    "html": ["-b", "html"],
    "website": ["-b", "jupyter"],
    "relative": ["-b", "jupyter", "-D", "tojupyter_target_html=0"],
    "urlpath-without-slash": ["-b", "jupyter", "-D", "tojupyter_urlpath=" + URLPATH.rstrip("/")],
    # tojupyter_target_html with no tojupyter_urlpath: relative links to .html pages
    "html-without-urlpath": ["-b", "jupyter", "-D", "tojupyter_urlpath="],
    # Sphinx-exercise's default style titles a solution "Solution to Exercise N",
    # a link to the exercise on the same page
    "default-exercise-style": ["-b", "jupyter", "-D", "exercise_style="],
}


@pytest.fixture(scope="session")
def built(tmp_path_factory):
    """Build tests/myst_lecture (or another fixture) once per run; returns the output folder."""
    builds = {}

    def get(name, fixture=FIXTURE):
        key = (fixture, name)
        if key not in builds:
            out = tmp_path_factory.mktemp(name)
            cmd = [sys.executable, "-m", "sphinx", "-q", "-W", "--keep-going",
                   *BUILDS[name], str(fixture), str(out)]
            result = subprocess.run(cmd, capture_output=True, text=True)
            assert result.returncode == 0, result.stderr
            builds[key] = out
        return builds[key]

    return get


def problems(built, config):
    if config == "sphinx_proof":
        return anchor_check.check(built("relative", TESTS / "sphinx_proof"),
                                  sources=TESTS / "sphinx_proof")
    urlpath = URLPATH if config == "website" else None
    return anchor_check.check(built(config), urlpath=urlpath, html=built("html"), sources=FIXTURE)


# The links broken today: {defect: (issue, {config: {notebook: [link text, ...]}})}
# None is known today: #78 and #79 fixed those the fixture was built to find.
# A defect found later is listed here under the issue that fixes it.
DEFECTS = {}
# {numref} and an untitled {ref} to an exercise, which were plain text before #79
NUMBER_REFERENCE_LINKS = {"sub/ergodicity.ipynb": ["ergodicity numref to exercise 3.1", "Exercise 3.2"]}
CONFIGS = ["website", "relative", "sphinx_proof"]


def known(config):
    return {(notebook, text)
            for _, by_config in DEFECTS.values()
            for notebook, texts in by_config.get(config, {}).items()
            for text in texts}


@pytest.mark.parametrize("config", CONFIGS)
def test_no_problems_but_known_defects(config, built):
    expected = known(config)
    unexpected = [p for p in problems(built, config) if (p.notebook, p.text) not in expected]
    assert unexpected == [], "\n".join(map(str, unexpected))


@pytest.mark.parametrize("config", CONFIGS)
def test_known_defects_are_still_links(config, built):
    # every link named in DEFECTS exists, so a rename in the fixture cannot
    # leave an entry that matches nothing
    nbs = anchor_check.read_notebooks(
        built("relative", TESTS / "sphinx_proof") if config == "sphinx_proof" else built(config))
    present = {(name, text) for name, nb in nbs.items() for text, _ in anchor_check.links(nb)}
    assert known(config) - present == set()


DEFECT_CASES = [
    pytest.param(name, config, marks=pytest.mark.xfail(strict=True, reason="{}: {}".format(issue, name)),
                 id="{}-{}".format(config, name))
    for name, (issue, by_config) in DEFECTS.items()
    for config in by_config
]


@pytest.mark.parametrize("name, config", DEFECT_CASES)
def test_defect(name, config, built):
    links = {(notebook, text) for notebook, texts in DEFECTS[name][1][config].items()
             for text in texts}
    broken = [p for p in problems(built, config) if (p.notebook, p.text) in links]
    assert broken == [], "\n".join(map(str, broken))


@pytest.mark.parametrize("config", ["website", "relative"])
def test_numref_and_untitled_ref_to_exercise_are_links(config, built):
    nbs = anchor_check.read_notebooks(built(config))
    present = {(name, text) for name, nb in nbs.items() for text, _ in anchor_check.links(nb)}
    expected = {(name, text) for name, texts in NUMBER_REFERENCE_LINKS.items() for text in texts}
    assert expected - present == set()


def test_urlpath_without_trailing_slash(built):
    with_slash = anchor_check.read_notebooks(built("website"))
    without = anchor_check.read_notebooks(built("urlpath-without-slash"))
    for name, nb in with_slash.items():
        assert anchor_check.links(without[name]) == anchor_check.links(nb), name


def test_html_links_without_urlpath_are_relative(built):
    # every link to another page is a relative .html link to a page and id of
    # the HTML build; in-notebook links are checked in the website build
    found = [p for p in anchor_check.check(built("html-without-urlpath"), html=built("html"))
             if not p.target.startswith("#")]
    assert found == [], "\n".join(map(str, found))
    nb = anchor_check.read_notebooks(built("html-without-urlpath"))["sub/ergodicity.ipynb"]
    assert ("ergodicity to root theorem", "../intro.html#intro-thm") in anchor_check.links(nb)


def test_solution_title_links_within_its_notebook(built):
    # a link to a target on the same page stays an in-notebook link
    nb = anchor_check.read_notebooks(built("default-exercise-style"))["sub/ergodicity.ipynb"]
    targets = {text.strip(): target for text, target in anchor_check.links(nb)}
    assert targets["Exercise 3.1"] == "#ergodicity-ex-1"
    assert targets["Exercise 3.2"] == "#ergodicity-ex-2"


def test_solution_title_reads_solution_to_exercise(built):
    nb = anchor_check.read_notebooks(built("default-exercise-style"))["sub/ergodicity.ipynb"]
    titles = [line for line in anchor_check.markdown(nb).splitlines()
              if line.startswith("## Solution")]
    assert len(titles) == 2, titles
    for number, title in zip(["3.1", "3.2"], titles):
        assert title.startswith("## Solution to [Exercise {}](".format(number)), title


EXERCISE_OUTSIDE_THE_TOCTREE = """\
---
orphan: true
---
# Extra

## Exercises

```{exercise}
:label: ex-b
Show that 2 + 2 = 4.
```

```{solution} ex-b
Count.
```
"""


def test_exercise_with_no_number_is_titled_exercise(tmp_path):
    # An exercise on a page outside the toctree has no number. Its title is
    # "Exercise", without a warning; the build used to stop with UnboundLocalError.
    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text('extensions = ["myst_parser", "sphinx_exercise", "sphinx_tojupyter"]\n')
    (src / "index.md").write_text("# Index\n")
    (src / "extra.md").write_text(EXERCISE_OUTSIDE_THE_TOCTREE)
    cmd = [sys.executable, "-m", "sphinx", "-q", "-W", "-b", "jupyter", str(src), str(tmp_path / "out")]
    result = subprocess.run(cmd, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    nb = anchor_check.read_notebooks(tmp_path / "out")["extra.ipynb"]
    lines = [line.rstrip() for line in anchor_check.markdown(nb).splitlines()]
    assert "## Exercise" in lines
    assert "## Solution to [Exercise](#ex-b)" in lines
    assert "ex-b" in anchor_check.anchors(nb)


FIGURES_IN_OUTPUTS = """\
---
jupytext:
  text_representation:
    extension: .md
    format_name: myst
kernelspec:
  display_name: Python 3
  language: python
  name: python3
---
# Figures

A figure named in a cell's metadata sits in the cell's output.

```{code-cell} ipython3
---
mystnb:
  figure:
    caption: A plotted figure
    name: fig-cell
---
import matplotlib.pyplot as plt
fig, ax = plt.subplots()
ax.plot([1, 2, 3])
plt.show()
```

```{code-cell} ipython3
from myst_nb import glue
glue("plot", fig, display=False)
```

```{glue:figure} plot
:name: fig-glue

The same figure, glued
```

See {numref}`fig-cell`, {numref}`fig-glue` and {ref}`the plotted figure <fig-cell>`.
"""


def test_figures_named_in_cell_metadata_or_glued_have_anchors(tmp_path):
    # Executed, as the series' CI builds them: {numref} and {ref} to these
    # figures resolve to links, which need an anchor in the notebook. A
    # figure in a cell's output gets it before the cell, since the builder
    # skips outputs.
    pytest.importorskip("matplotlib")
    pytest.importorskip("ipykernel")
    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text(
        'extensions = ["myst_nb", "sphinx_tojupyter"]\n'
        'numfig = True\n'
        'nb_execution_mode = "force"\n'
        'tojupyter_lang_synonyms = ["ipython3"]\n')
    (src / "index.md").write_text(FIGURES_IN_OUTPUTS)
    out = tmp_path / "out"
    cmd = [sys.executable, "-m", "sphinx", "-q", "-W", "-b", "jupyter", str(src), str(out)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    nb = anchor_check.read_notebooks(out)["index.ipynb"]
    assert ("Fig. 1", "#fig-cell") in anchor_check.links(nb)
    assert ("Fig. 2", "#fig-glue") in anchor_check.links(nb)
    assert ("the plotted figure", "#fig-cell") in anchor_check.links(nb)
    found = anchor_check.check(out)
    assert found == [], "\n".join(map(str, found))
    written = anchor_check.ANCHOR.findall(anchor_check.markdown(nb))
    assert sorted(a for a in written if a.startswith("fig-")) == ["fig-cell", "fig-glue"]
    plotted = next(i for i, cell in enumerate(nb.cells)
                   if cell.cell_type == "code" and "plt.subplots" in cell.source)
    assert "<a id='fig-cell'></a>" in nb.cells[plotted - 1].source


@pytest.mark.parametrize("config", ["website", "relative"])
def test_each_anchor_is_written_once(config, built):
    # A block labelled with (label)= has its label's anchor from its target;
    # anchoring the block by its ids must not write that anchor again
    for name, nb in anchor_check.read_notebooks(built(config)).items():
        written = anchor_check.ANCHOR.findall(anchor_check.markdown(nb))
        twice = sorted({ident for ident in written if written.count(ident) > 1})
        assert twice == [], "{}: {}".format(name, twice)
    nb = anchor_check.read_notebooks(built(config))["sub/kolmogorov.fwd.ipynb"]
    assert "fwd-flow-labelled" in anchor_check.anchors(nb)


def test_display_math_delimiters_stand_alone(built):
    # Jupyter reads display math from a line that holds only $$ (in a list or
    # blockquote, after its indent or >) to the next; a $$ glued to a list
    # item's text, as a numbered amsmath environment in a list first got once
    # it had no anchor (#85 S4), starts no equation
    for name, nb in anchor_check.read_notebooks(built("website")).items():
        glued = [line for line in anchor_check.markdown(nb).splitlines()
                 if "$$" in line and line.lstrip(" >") != "$$"]
        assert glued == [], "{}: {}".format(name, glued)


@pytest.mark.parametrize("config", ["website", "relative"])
def test_code_cells_and_validity(config, built):
    # also part of test_no_problems_but_known_defects; here on their own, so
    # that a failure says which check broke
    found = [p for p in problems(built, config)
             if p.reason.startswith(("invalid notebook", "a {code-cell}"))]
    assert found == [], "\n".join(map(str, found))
    nbs = anchor_check.read_notebooks(built(config))
    # #84 S1: in a MyST-NB notebook the {code-cell} blocks are the code cells,
    # in order, and {code-block} and fenced blocks stay markdown
    for name, nb in nbs.items():
        source = (FIXTURE / (name[:-len(".ipynb")] + ".md")).read_text(encoding="utf-8")
        code = [cell.source.strip() for cell in nb.cells if cell.cell_type == "code"]
        assert code == anchor_check.code_cell_blocks(source), name
    intro = "".join(cell.source for cell in nbs["intro.ipynb"].cells if cell.cell_type == "markdown")
    assert "```python\nfrom scipy.linalg import expm\n```" in intro
    assert "```python\nP = expm(Q)\n```" in intro
