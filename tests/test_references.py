"""Each fixture's notebooks match its reference notebooks.

Every folder of tests/ that keeps reference notebooks in ``ipynb/`` is built
once with the jupyter builder, with warnings as errors, and each notebook it
writes is compared with the reference at the same path (see references.py for
what is compared). A change to what goes into a notebook fails here; when the
change is meant, ``nox -s update-references`` rewrites the references, and the
pull request says why each one changed. A second build of each fixture writes
the same bytes.
"""
import json
import re

import pytest

import references

FIXTURES = references.fixtures()
NOTEBOOKS = [(fixture, name)
             for fixture in FIXTURES
             for name in references.reference_notebooks(fixture)]


@pytest.fixture(scope="session")
def built(tmp_path_factory):
    """Build a fixture once per test run; returns the build result and its output folder."""
    builds = {}

    def get(fixture):
        if fixture not in builds:
            out = tmp_path_factory.mktemp(fixture) / "jupyter"
            builds[fixture] = (references.build(fixture, out), out)
        return builds[fixture]

    return get


def test_fixtures_found():
    assert "base" in FIXTURES


@pytest.mark.parametrize("fixture", FIXTURES)
def test_builds_without_warnings(fixture, built):
    result, _ = built(fixture)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("fixture", FIXTURES)
def test_every_notebook_has_a_reference(fixture, built):
    _, out = built(fixture)
    generated = set(references.notebooks(out))
    expected = set(references.reference_notebooks(fixture))
    assert generated - expected == set(), "notebooks with no reference in ipynb/"
    assert expected - generated == set(), "references to notebooks the build no longer writes"


@pytest.mark.parametrize("fixture, name", NOTEBOOKS,
                         ids=["{}/{}".format(*case) for case in NOTEBOOKS])
def test_notebook_matches_reference(fixture, name, built):
    _, out = built(fixture)
    generated = out / name
    assert generated.exists(), "the build no longer writes {}".format(name)
    reference = references.reference_notebooks(fixture)[name]
    changes = references.diff(generated, reference)
    if changes:
        pytest.fail("{} differs from its reference:\n{}".format(name, changes), pytrace=False)


@pytest.mark.parametrize("fixture", FIXTURES)
def test_a_second_build_writes_the_same_bytes(fixture, built, tmp_path):
    result, out = built(fixture)
    assert result.returncode == 0, result.stderr
    again = tmp_path / "jupyter"
    second = references.build(fixture, again)
    assert second.returncode == 0, second.stderr
    first, rebuilt = references.notebooks(out), references.notebooks(again)
    assert sorted(first) == sorted(rebuilt)
    differ = [name for name in first if first[name].read_bytes() != rebuilt[name].read_bytes()]
    assert differ == [], "notebooks that differ between two builds"


def test_comparison_checks_cell_ids(tmp_path):
    """An id counts, except on a cell whose embedded data the comparison leaves out."""
    import nbformat
    from nbformat.v4 import new_markdown_cell, new_notebook

    def write(name, ids):
        nb = new_notebook()
        nb.cells = [new_markdown_cell("Text", id=ids[0]),
                    new_markdown_cell("![x](data:image/png;base64,{})".format(ids[1] * 4), id=ids[1])]
        path = tmp_path / name
        nbformat.write(nb, str(path))
        return path

    reference = write("reference.ipynb", ["aaaa1111", "bbbb2222"])
    assert references.diff(write("same.ipynb", ["aaaa1111", "bbbb2222"]), reference) == ""
    assert references.diff(write("text_id.ipynb", ["cccc3333", "bbbb2222"]), reference) != ""
    assert references.diff(write("data_id.ipynb", ["aaaa1111", "dddd4444"]), reference) == ""


@pytest.mark.parametrize("fixture", FIXTURES)
def test_kernel_metadata(fixture, built):
    """Every notebook names its kernel's language, `python` for `python3` (#84 S3)."""
    _, out = built(fixture)
    for name, path in references.notebooks(out).items():
        meta = json.loads(path.read_text(encoding="utf-8"))["metadata"]
        language = meta["kernelspec"]["language"]
        assert language != "python3", name
        assert meta["language_info"] == {"name": language}, name


@pytest.mark.parametrize("fixture", FIXTURES)
def test_no_raw_latex(fixture, built):
    """Raw LaTeX, such as base's and myst_lecture's \\newpage, is left out (#84 S4)."""
    _, out = built(fixture)
    for name, path in references.notebooks(out).items():
        cells = json.loads(path.read_text(encoding="utf-8"))["cells"]
        assert not any("\\newpage" in "".join(cell["source"]) for cell in cells), name


ADMONITION_LABELS = ["Note", "Warning", "Tip", "Hint", "Important", "Caution", "Danger",
                     "Error", "Attention", "See also", "Custom title"]


def markdown_of(out, name):
    cells = json.loads((out / name).read_text(encoding="utf-8"))["cells"]
    return "\n".join("".join(cell["source"]) for cell in cells if cell["cell_type"] == "markdown")


def test_admonitions_are_labelled_blockquotes(built):
    """Each admonition kind's label opens a blockquote; none is a heading (#84 S7)."""
    _, out = built("base")
    text = markdown_of(out, "notes.ipynb")
    for label in ADMONITION_LABELS:
        assert ">**{}**\n>\n>".format(label) in text, label
    assert not re.search(r"^#+ Custom title", text, re.M)
    _, out = built("myst_lecture")
    text = markdown_of(out, "intro.ipynb")
    assert "<a id='intro-expm'></a>\n\n>**Matrix exponentials**\n>\n>SciPy computes" in text
    assert not re.search(r"^#+ Matrix exponentials", text, re.M)


# a footnote's or citation's anchor and label, as the writer puts them
FOOTNOTE_LABEL = re.compile(r"<a id='([^']+)'></a>\n(?:\*\*\[|\\\[)")
# for each fixture: footnotes and citations whose math and link must render,
# without tojupyter_target_html (base) and with it (myst_lecture)
FOOTNOTE_CASES = {
    "base": [("footnotes.ipynb", "f2", "https://quantecon.org", "t"),
             ("footnotes.ipynb", "ls18", "https://mitpress.mit.edu", "t")],
    "myst_lecture": [("intro.ipynb", "qnote", "https://quantecon.org", r"Q \mathbb{1} = 0")],
}


def parse_markdown(source):
    """The inline content of each paragraph, and each HTML block, of a markdown cell."""
    from markdown_it import MarkdownIt
    from mdit_py_plugins.dollarmath import dollarmath_plugin
    tokens = MarkdownIt("commonmark").use(dollarmath_plugin).parse(source)
    paragraphs = [tokens[i + 1] for i, token in enumerate(tokens) if token.type == "paragraph_open"]
    return paragraphs, [token.content for token in tokens if token.type == "html_block"]


@pytest.mark.parametrize("fixture", FIXTURES)
def test_footnotes_and_citations_are_markdown(fixture, built):
    """Each footnote and citation is a markdown paragraph, so its math and links render (#84 S8)."""
    pytest.importorskip("mdit_py_plugins.dollarmath")
    _, out = built(fixture)
    found = {}
    for name in references.notebooks(out):
        cells = json.loads((out / name).read_text(encoding="utf-8"))["cells"]
        for cell in cells:
            if cell["cell_type"] != "markdown":
                continue
            source = "".join(cell["source"])
            paragraphs, html = parse_markdown(source)
            assert not [block for block in html if "<a id=" in block], name
            for anchor in FOOTNOTE_LABEL.findall(source):
                start = "<a id='{}'></a>".format(anchor)
                inline = [p for p in paragraphs if p.content.startswith(start)]
                assert len(inline) == 1, (name, anchor)
                unparsed = [child.content for child in inline[0].children
                            if child.type == "text" and ("$" in child.content or "](" in child.content)]
                assert unparsed == [], (name, anchor)
                found[name, anchor] = inline[0].children
    for name, anchor, href, math in FOOTNOTE_CASES.get(fixture, []):
        children = found.get((name, anchor))
        assert children is not None, "{} has no footnote or citation {}".format(name, anchor)
        assert href in [child.attrGet("href") for child in children if child.type == "link_open"]
        assert math in [child.content.strip() for child in children if child.type == "math_inline"]
