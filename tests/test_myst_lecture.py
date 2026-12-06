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
SUBFOLDER_LINKS = {
    "sub/ergodicity.ipynb": [
        "again", "(1.1)", "jump chain algorithm", "Stachurski, 2009", "(2.1)",
        "ergodicity to root section", "ergodicity to root theorem",
        "ergodicity to root page", "ergodicity to index page"],
    "sub/kolmogorov.fwd.ipynb": [
        "dotted page to root section", "dotted page to sibling section",
        "dotted page to root page", "dotted page to references"],
}
DOTTED_PAGE_LINKS = {
    "index.ipynb": ["The Kolmogorov Forward Equation", "index to dotted page section"],
    "intro.ipynb": ["intro to dotted page", "intro to dotted page section"],
}
DEFECTS = {
    "link from a page in a subfolder (#31)": ("#78", {"website": SUBFOLDER_LINKS}),
    "link to a page whose name contains a dot": ("#78", {
        "website": DOTTED_PAGE_LINKS,
        "relative": {**DOTTED_PAGE_LINKS, "sub/ergodicity.ipynb": ["again", "(2.1)"]},
    }),
    "relative link to a section with no anchor in its notebook": ("#78", {
        "sphinx_proof": {"index.ipynb": [
            "Theorem", "Axiom", "Lemma", "Definition", "Remark", "Conjecture", "Corollary",
            "Algorithm", "Criterion", "Example", "Property", "Observation", "Proposition",
            "Assumption", "Notation", "Named Theorem", "Named Definition", "Named Lemma",
            "Unnumbered Example", "Another Numbered Theorem", "Cross-referencing",
            "Theorem with Proof", "Simple Proof", "Proof with Class Name"]},
    }),
    "theorem anchor": ("#79", {
        "website": {"sub/ergodicity.ipynb": ["ergodicity to same-page theorem", "Theorem 3.1"]},
        "relative": {"intro.ipynb": ["intro to sub theorem"],
                     "sub/ergodicity.ipynb": ["ergodicity to same-page theorem", "Theorem 3.1",
                                              "ergodicity to root theorem"]},
        "sphinx_proof": {"test_numbered_directives.ipynb": [
            "Theorem 2", "Definition 2", "Lemma 2", "Theorem 3"]},
    }),
    "corollary anchor": ("#79", {
        config: {"sub/ergodicity.ipynb": ["ergodicity to same-page corollary", "Corollary 3.1"]}
        for config in ("website", "relative")
    }),
    "algorithm anchor": ("#79", {
        "website": {"intro.ipynb": ["intro to same-page algorithm"]},
        "relative": {"intro.ipynb": ["intro to same-page algorithm"],
                     "sub/ergodicity.ipynb": ["jump chain algorithm"]},
    }),
    "exercise anchor": ("#79", {
        "website": {"sub/ergodicity.ipynb": ["ergodicity to exercise"]},
        "relative": {"intro.ipynb": ["intro to sub exercise"],
                     "sub/ergodicity.ipynb": ["ergodicity to exercise"]},
    }),
    "solution anchor": ("#79", {
        "website": {"sub/ergodicity.ipynb": ["Solution"]},
        "relative": {"intro.ipynb": ["intro to sub solution"],
                     "sub/ergodicity.ipynb": ["Solution"]},
    }),
    "named admonition anchor (#32)": ("#79", {
        config: {"intro.ipynb": ["intro to named admonition"]} for config in ("website", "relative")
    }),
    "anchor of an equation inside a list": ("#79", {
        config: {"intro.ipynb": ["(1.2)"]} for config in ("website", "relative")
    }),
}
# {numref} and an untitled {ref} to an exercise are written as plain text today:
# links that should exist, by notebook and text
PLAIN_TEXT_LINKS = {"sub/ergodicity.ipynb": ["ergodicity numref to exercise 3.1", "Exercise 3.2"]}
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


@pytest.mark.xfail(strict=True, reason="#79: {numref} and an untitled {ref} to an exercise are plain text")
@pytest.mark.parametrize("config", ["website", "relative"])
def test_numref_and_untitled_ref_to_exercise_are_links(config, built):
    nbs = anchor_check.read_notebooks(built(config))
    present = {(name, text) for name, nb in nbs.items() for text, _ in anchor_check.links(nb)}
    expected = {(name, text) for name, texts in PLAIN_TEXT_LINKS.items() for text in texts}
    assert expected - present == set()


@pytest.mark.xfail(strict=True, reason="#78: a urlpath without a trailing slash is joined without one")
def test_urlpath_without_trailing_slash(built):
    with_slash = anchor_check.read_notebooks(built("website"))
    without = anchor_check.read_notebooks(built("urlpath-without-slash"))
    for name, nb in with_slash.items():
        assert anchor_check.links(without[name]) == anchor_check.links(nb), name


@pytest.mark.xfail(strict=True, reason="#78: a link to the same page gets the website prefix")
def test_solution_title_links_within_its_notebook(built):
    nb = anchor_check.read_notebooks(built("default-exercise-style"))["sub/ergodicity.ipynb"]
    targets = {text.strip(): target for text, target in anchor_check.links(nb)}
    assert targets["Exercise 3.1"] == "#ergodicity-ex-1"
    assert targets["Exercise 3.2"] == "#ergodicity-ex-2"


@pytest.mark.xfail(strict=True, reason="#79: a solution title reads 'Solution to[ Exercise 3.1]'")
def test_solution_title_reads_solution_to_exercise(built):
    nb = anchor_check.read_notebooks(built("default-exercise-style"))["sub/ergodicity.ipynb"]
    titles = [line for line in anchor_check.markdown(nb).splitlines()
              if line.startswith("## Solution")]
    assert len(titles) == 2, titles
    for number, title in zip(["3.1", "3.2"], titles):
        assert title.startswith("## Solution to [Exercise {}](".format(number)), title


@pytest.mark.parametrize("config", ["website", "relative"])
def test_code_cells_and_validity(config, built):
    # also part of test_no_problems_but_known_defects; here on their own, so
    # that a failure says which check broke
    found = [p for p in problems(built, config)
             if p.reason.startswith(("invalid notebook", "a {code-cell}"))]
    assert found == [], "\n".join(map(str, found))
    nbs = anchor_check.read_notebooks(built(config))
    blocks = anchor_check.code_cell_blocks((FIXTURE / "intro.md").read_text(encoding="utf-8"))
    assert len(blocks) == 1 and sum(c.cell_type == "code" for c in nbs["intro.ipynb"].cells) >= 1
