"""Which blocks become code cells (#84 S1).

In a notebook that MyST-NB reads, a MyST text notebook or a .ipynb file, the
{code-cell} blocks (or the notebook's code cells) become code cells, whatever
their language, and a {code-block} or fenced block is markdown, whatever
`tojupyter_lang_synonyms` says. Other documents, RST and MyST pages that are
not notebooks, keep the rule by language and `tojupyter_lang_synonyms`
(tests/base covers RST).
"""
import json
import subprocess
import sys

import nbformat
import pytest

pytest.importorskip("myst_nb")

CONF = '''
project = "code-cells"
master_doc = "index"
extensions = ["myst_nb", "sphinx_tojupyter"]
nb_execution_mode = "off"
exclude_patterns = ["_build"]
'''
HEADER = """---
jupytext:
  text_representation:
    extension: .md
    format_name: myst
kernelspec:
  display_name: {display}
  language: {language}
  name: {name}
---
"""
INDEX = "# Code cells\n\n```{toctree}\n:hidden:\n\npage\n```\n"


def build(tmp_path, page_name, page, conf_extra=""):
    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text(CONF + conf_extra)
    (src / "index.md").write_text(INDEX)
    if isinstance(page, str):
        (src / page_name).write_text(page)
    else:
        nbformat.write(page, str(src / page_name))
    out = tmp_path / "out"
    cmd = [sys.executable, "-m", "sphinx", "-b", "jupyter", "-q", "-W", str(src), str(out)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    nb = json.loads((out / "page.ipynb").read_text())
    code = ["".join(c["source"]).strip() for c in nb["cells"] if c["cell_type"] == "code"]
    markdown = "".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "markdown")
    return code, markdown


def test_text_notebook_code_cells_whatever_their_language(tmp_path):
    # a Julia notebook in a project whose default language is python3: under the
    # rule by language, its code would be markdown
    page = HEADER.format(display="Julia", language="julia", name="julia-1.10") + """
# Page

```{code-cell} julia
x = 1 + 1
```

```{code-block} julia
y = 2
```

```julia
z = 3
```
"""
    code, markdown = build(tmp_path, "page.md", page)
    assert code == ["x = 1 + 1"]
    assert "```julia\ny = 2\n```" in markdown
    assert "```julia\nz = 3\n```" in markdown


def test_text_notebook_code_blocks_are_markdown_whatever_the_synonyms(tmp_path):
    page = HEADER.format(display="Python 3", language="python", name="python3") + """
# Page

```{code-cell} ipython3
a = 1
```

```{code-block} ipython
b = 2
```

```python
c = 3
```
"""
    code, markdown = build(tmp_path, "page.md", page, 'tojupyter_lang_synonyms = ["ipython", "python"]\n')
    assert code == ["a = 1"]
    assert "```ipython\nb = 2\n```" in markdown
    assert "```python\nc = 3\n```" in markdown


def test_ipynb_code_cells_only(tmp_path):
    nb = nbformat.v4.new_notebook()
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb.cells = [
        nbformat.v4.new_markdown_cell("# Page\n\nA fenced block:\n\n```python\nshown = True\n```"),
        nbformat.v4.new_code_cell("run = True"),
    ]
    code, markdown = build(tmp_path, "page.ipynb", nb)
    assert code == ["run = True"]
    assert "```python\nshown = True\n```" in markdown


def test_myst_page_that_is_not_a_notebook_keeps_the_rule_by_language(tmp_path):
    # no jupytext header: the default language's blocks, and its synonyms',
    # become code cells, the fenced ones too; other languages are markdown
    page = """# Page

```{code-block} python
a = 1
```

```python
b = 2
```

```julia
c = 3
```
"""
    code, markdown = build(tmp_path, "page.md", page, 'tojupyter_lang_synonyms = ["python"]\n')
    assert code == ["a = 1", "b = 2"]
    assert "```julia\nc = 3\n```" in markdown
