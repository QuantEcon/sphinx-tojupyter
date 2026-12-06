"""Kernel metadata in the notebooks (#84 S3).

`kernelspec.language` is the kernel's language, `python` for a `python3`
kernel, and `language_info.name` is set from it. A kernelspec in the page's own
metadata (a MyST notebook's front matter, a .ipynb file's metadata) wins over
`tojupyter_kernels`, whose default is a `python3` kernel.

A page with no title builds without a warning, and a language with no kernelspec
in `tojupyter_kernels` warns with its name (#116).
"""
import json
import subprocess
import sys

import nbformat
import pytest

JULIA = {"display_name": "Julia 1.10", "language": "julia", "name": "julia-1.10"}
PROJECT_PYTHON = '''
tojupyter_kernels = {
    "python3": {
        "kernelspec": {"display_name": "Project Python", "language": "python3", "name": "python3"},
        "file_extension": ".py",
    },
}
'''
RST = "Page\n====\n\n.. code-block:: python3\n\n   x = 1\n"
MYST_NOTEBOOK = """---
jupytext:
  text_representation:
    extension: .md
    format_name: myst
kernelspec:
  display_name: Julia 1.10
  language: julia
  name: julia-1.10
---

# Page

```{code-cell} julia
x = 1
```
"""
MYST_PAGE = "# Page\n\nNo front matter.\n"


def sphinx_build(tmp_path, page_name, page, conf_extra="", myst=False, flags=("-W",)):
    """Build a one-page project; return Sphinx's result and the output folder."""
    src = tmp_path / "src"
    src.mkdir()
    extensions = '["myst_nb", "sphinx_tojupyter"]' if myst else '["sphinx_tojupyter"]'
    conf = 'project = "kernels"\nmaster_doc = "{}"\nextensions = {}\nnb_execution_mode = "off"\n'.format(
        page_name.rsplit(".", 1)[0], extensions)
    (src / "conf.py").write_text(conf + conf_extra)
    if isinstance(page, str):
        (src / page_name).write_text(page)
    else:
        nbformat.write(page, str(src / page_name))
    out = tmp_path / "out"
    cmd = [sys.executable, "-m", "sphinx", "-b", "jupyter", "-q", *flags, str(src), str(out)]
    return subprocess.run(cmd, capture_output=True, text=True), out


def build(tmp_path, page_name, page, conf_extra="", myst=False):
    """Build a one-page project with -W; return its notebook's metadata."""
    result, out = sphinx_build(tmp_path, page_name, page, conf_extra, myst)
    assert result.returncode == 0, result.stderr
    name = page_name.rsplit(".", 1)[0] + ".ipynb"
    return json.loads((out / name).read_text())["metadata"]


def test_default_kernel_language_is_python(tmp_path):
    meta = build(tmp_path, "index.rst", RST)
    assert meta["kernelspec"] == {"display_name": "Python", "language": "python", "name": "python3"}
    assert meta["language_info"] == {"name": "python"}


def test_project_kernel_saying_python3_gives_python(tmp_path):
    meta = build(tmp_path, "index.rst", RST, PROJECT_PYTHON)
    assert meta["kernelspec"] == {"display_name": "Project Python", "language": "python", "name": "python3"}
    assert meta["language_info"] == {"name": "python"}


def test_other_kernels_keep_their_language(tmp_path):
    conf = 'tojupyter_default_lang = "julia"\ntojupyter_kernels = {"julia": {"kernelspec": %r}}\n' % JULIA
    meta = build(tmp_path, "index.rst", "Page\n====\n\nText.\n", conf)
    assert meta["kernelspec"] == JULIA
    assert meta["language_info"] == {"name": "julia"}


def test_a_page_without_a_title_builds_without_a_warning(tmp_path):
    # its missing title was reported as "Invalid jupyter kernels", which failed
    # a -W build; build() builds with -W
    meta = build(tmp_path, "index.rst", "Just a paragraph, no heading.\n")
    assert meta["kernelspec"]["name"] == "python3"
    assert meta["filename"] == "index.rst"
    assert "title" not in meta


def test_a_language_without_a_kernelspec_warns_with_its_name(tmp_path):
    # the builder already replaces a default language that tojupyter_kernels
    # lacks with python3, so this is how a page's language can have no kernelspec
    conf = 'tojupyter_kernels = {"python3": {"file_extension": ".py"}}\n'
    result, out = sphinx_build(tmp_path, "index.rst", "Page\n====\n\nText.\n", conf, flags=())
    assert result.returncode == 0, result.stderr
    assert "tojupyter_kernels has no kernelspec for the language 'python3'" in result.stderr
    meta = json.loads((out / "index.ipynb").read_text())["metadata"]
    assert "kernelspec" not in meta
    assert meta["title"] == "Page"


pytest.importorskip("myst_nb")


def test_front_matter_kernelspec_wins_over_tojupyter_kernels(tmp_path):
    meta = build(tmp_path, "index.md", MYST_NOTEBOOK, PROJECT_PYTHON, myst=True)
    assert meta["kernelspec"] == JULIA
    assert meta["language_info"] == {"name": "julia"}


def test_ipynb_kernelspec_wins_over_tojupyter_kernels(tmp_path):
    nb = nbformat.v4.new_notebook()
    nb.metadata["kernelspec"] = JULIA
    nb.cells = [nbformat.v4.new_markdown_cell("# Page"), nbformat.v4.new_code_cell("x = 1")]
    meta = build(tmp_path, "index.ipynb", nb, PROJECT_PYTHON, myst=True)
    assert meta["kernelspec"] == JULIA
    assert meta["language_info"] == {"name": "julia"}


def test_myst_page_without_front_matter_uses_tojupyter_kernels(tmp_path):
    meta = build(tmp_path, "index.md", MYST_PAGE, PROJECT_PYTHON, myst=True)
    assert meta["kernelspec"]["display_name"] == "Project Python"
    assert meta["language_info"] == {"name": "python"}


def test_a_python_kernel_without_a_language_gets_python(tmp_path):
    # as tests/glue/test_glue_cross_doc.md; with no language, MyST-NB warns
    # that it has no lexer for a code cell, so the page has none
    page = MYST_NOTEBOOK.split("# Page")[0].replace(
        "display_name: Julia 1.10\n  language: julia\n  name: julia-1.10",
        "display_name: Python 3\n  name: python3") + "# Page\n\nNo code.\n"
    meta = build(tmp_path, "index.md", page, myst=True)
    assert meta["kernelspec"] == {"display_name": "Python 3", "language": "python", "name": "python3"}
    assert meta["language_info"] == {"name": "python"}
