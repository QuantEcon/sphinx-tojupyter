"""tests/anchor_check.py on notebooks and sources written here (#85 S3).

Each case is one that the check got wrong on lecture-python.myst.
"""
import nbformat.v4

import anchor_check


def notebook(*sources):
    return nbformat.v4.new_notebook(cells=[nbformat.v4.new_markdown_cell(s) for s in sources])


def test_a_link_inside_math_is_not_a_link():
    nb = notebook("$ [R/n - 1](-\\bar{b}) $ and [Intro](intro.ipynb)",
                  "$$\n[Q_t f](x) = E[S_t f(X_t)]\n$$")
    assert anchor_check.links(nb) == [("Intro", "intro.ipynb")]


def test_a_link_may_hold_math():
    # a {contents} entry for a heading with math in it
    nb = notebook("[Big $ K $](#Big-$-K-$)")
    assert anchor_check.links(nb) == [("Big $ K $", "#Big-$-K-$")]


def test_math_does_not_run_on_past_a_blank_line():
    # an unclosed $ is a dollar sign, as in Jupyter, and \$ is never a delimiter
    nb = notebook("costs $5 and \\$6\n\nsee [Intro](intro.ipynb) for $ x $")
    assert anchor_check.links(nb) == [("Intro", "intro.ipynb")]


def test_a_heading_with_inline_code_is_a_contents_target():
    # Jupyter takes a heading's id from its rendered text, without backticks
    nb = notebook("[Estimation with `statsmodels`](#Estimation-with-statsmodels)",
                  "## Estimation with `statsmodels`")
    text, target = anchor_check.links(nb)[0]
    assert anchor_check._in_notebook("a.ipynb", nb, text, target[1:]) is None


def test_a_loaded_code_cell_holds_its_file(tmp_path):
    (tmp_path / "duopoly.py").write_text("import numpy as np\n", encoding="utf-8")
    source = "```{code-cell} ipython3\n:load: duopoly.py\n\n```\n"
    assert anchor_check.code_cell_blocks(source, tmp_path) == ["import numpy as np"]
    assert anchor_check.code_cell_blocks(source) == []


def test_an_empty_code_cell_has_nothing_to_check():
    source = "```{code-cell} ipython3\n\n```\n\n```{code-cell} ipython3\nx = 1\n```\n"
    assert anchor_check.code_cell_blocks(source) == ["x = 1"]
