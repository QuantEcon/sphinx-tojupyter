"""Raw blocks in notebooks (#84 S4).

A raw block for LaTeX alone is left out. One for HTML follows
`tojupyter_drop_raw_html`, and one for both HTML and LaTeX is treated as HTML.
"""
import json
import subprocess
import sys

import pytest

PAGE = """Raw
===

Before.

.. raw:: latex

   \\newpage

.. raw:: html

   <div class="html-only"></div>

.. raw:: html latex

   <div class="html-and-latex"></div>

After.
"""


def build(tmp_path, conf_extra=""):
    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text('project = "raw"\nmaster_doc = "index"\nextensions = ["sphinx_tojupyter"]\n' + conf_extra)
    (src / "index.rst").write_text(PAGE)
    out = tmp_path / "out"
    cmd = [sys.executable, "-m", "sphinx", "-b", "jupyter", "-q", "-W", str(src), str(out)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    cells = json.loads((out / "index.ipynb").read_text())["cells"]
    return "".join("".join(cell["source"]) for cell in cells)


def test_raw_latex_is_left_out_and_raw_html_dropped_by_default(tmp_path):
    text = build(tmp_path)
    assert "newpage" not in text
    assert "html-only" not in text
    assert 'class="html-and-latex"' in text
    assert "Before." in text and "After." in text


def test_raw_html_kept_when_asked(tmp_path):
    text = build(tmp_path, "tojupyter_drop_raw_html = False\n")
    assert "newpage" not in text
    assert 'class="html-only"' in text
    assert 'class="html-and-latex"' in text


HARD_BREAKS = """# Hard breaks

A line ending in two spaces  
is followed by a line break, as is one ending in a backslash\\
here.

- In a list item  
  too.

```{note}
In a note  
too.
```
"""


def build_myst(tmp_path, conf_extra=""):
    pytest.importorskip("myst_parser")
    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text('project = "raw"\nmaster_doc = "index"\n'
                                 'extensions = ["myst_parser", "sphinx_tojupyter"]\n' + conf_extra)
    (src / "index.md").write_text(HARD_BREAKS)
    out = tmp_path / "out"
    cmd = [sys.executable, "-m", "sphinx", "-b", "jupyter", "-q", "-W", str(src), str(out)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    cells = json.loads((out / "index.ipynb").read_text())["cells"]
    return "".join("".join(cell["source"]) for cell in cells)


@pytest.mark.parametrize("conf_extra", ["", "tojupyter_drop_raw_html = False\n"])
def test_myst_hard_break_is_br(tmp_path, conf_extra):
    # A MyST hard break is a raw <br /> for HTML and a raw \\ for LaTeX (#85 S3)
    text = build_myst(tmp_path, conf_extra)
    assert "two spaces<br />is followed" in text
    assert "backslash<br />here." in text
    assert "list item<br />too." in text
    assert ">In a note<br />too." in text
    assert "\\\\" not in text
