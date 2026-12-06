"""Raw blocks in notebooks (#84 S4).

A raw block for LaTeX alone is left out. One for HTML follows
`tojupyter_drop_raw_html`, and one for both HTML and LaTeX is treated as HTML.
"""
import json
import subprocess
import sys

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
