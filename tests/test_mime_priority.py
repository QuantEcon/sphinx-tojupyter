"""`nb_mime_priority_overrides` (#84 S5, #70).

sphinx-tojupyter adds its entries for the jupyter builder ahead of a project's
own, so a project's entries survive and win where they cover the same builder
and mime type. It does so whichever of `myst_nb` and `sphinx_tojupyter` a
project lists first (#117).
"""
import io

import pytest

pytest.importorskip("myst_nb")
from myst_nb.core.render import get_mime_priority  # noqa: E402
from sphinx.application import Sphinx  # noqa: E402

from sphinx_tojupyter import NB_RENDER_PRIORITY  # noqa: E402


MYST_NB_FIRST = ["myst_nb", "sphinx_tojupyter"]
ORDERS = [MYST_NB_FIRST, ["sphinx_tojupyter", "myst_nb"]]


def config(tmp_path, conf_extra="", extensions=MYST_NB_FIRST):
    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text('project = "mime"\nextensions = %r\n' % extensions + conf_extra)
    (src / "index.md").write_text("# Mime\n")
    app = Sphinx(str(src), str(src), str(tmp_path / "out"), str(tmp_path / "doctrees"), "jupyter",
                 status=io.StringIO(), warning=io.StringIO(), freshenv=True)
    return list(app.config.nb_mime_priority_overrides)


JUPYTER_ORDER = [mime for _, mime, _ in sorted(NB_RENDER_PRIORITY, key=lambda entry: entry[2])]


def jupyter_order(overrides):
    # MyST-NB's renderer plugins may add mime types of their own
    return [mime for mime in get_mime_priority("jupyter", overrides) if mime in JUPYTER_ORDER]


@pytest.mark.parametrize("extensions", ORDERS, ids="-".join)
def test_without_project_overrides(tmp_path, extensions):
    overrides = config(tmp_path, extensions=extensions)
    assert overrides == NB_RENDER_PRIORITY
    assert jupyter_order(overrides) == JUPYTER_ORDER


@pytest.mark.parametrize("extensions", ORDERS, ids="-".join)
def test_project_override_for_another_builder_survives(tmp_path, extensions):
    # #70: a text/plain-first override for html had no effect
    overrides = config(tmp_path, 'nb_mime_priority_overrides = [("html", "text/plain", 0)]\n', extensions)
    assert ("html", "text/plain", 0) in overrides
    assert get_mime_priority("html", overrides)[0] == "text/plain"
    assert jupyter_order(overrides) == JUPYTER_ORDER


def test_project_override_for_jupyter_wins(tmp_path):
    overrides = config(tmp_path, 'nb_mime_priority_overrides = [("jupyter", "text/plain", 5)]\n')
    assert jupyter_order(overrides)[0] == "text/plain"


@pytest.mark.parametrize("extensions", ORDERS, ids="-".join)
def test_jupyter_build_in_either_extension_order(tmp_path, extensions):
    """#117's repro: with sphinx_tojupyter first, Sphinx stopped loading MyST-NB."""
    import subprocess
    import sys

    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text(
        'project = "mime"\nmaster_doc = "index"\nextensions = %r\n' % extensions)
    (src / "index.md").write_text("# Title\n\nText.\n")
    out = tmp_path / "out"
    cmd = [sys.executable, "-m", "sphinx", "-b", "jupyter", "-q", "-W", str(src), str(out)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert (out / "index.ipynb").exists()


def test_html_build_honours_project_override(tmp_path):
    """#70's repro: a text/plain-first override for html takes effect."""
    import base64
    import subprocess
    import sys

    import nbformat

    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text(
        'project = "mime"\nmaster_doc = "index"\nextensions = ["myst_nb", "sphinx_tojupyter"]\n'
        'nb_execution_mode = "off"\nnb_mime_priority_overrides = [("html", "text/plain", 0)]\n')
    nb = nbformat.v4.new_notebook()
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    png = base64.b64encode(b"\x89PNG\r\n\x1a\n" + b"\0" * 16).decode()
    output = nbformat.v4.new_output("display_data", data={"image/png": png, "text/plain": "PLAIN-TEXT-OUTPUT"})
    nb.cells = [nbformat.v4.new_markdown_cell("# Mime"), nbformat.v4.new_code_cell("f", outputs=[output])]
    nbformat.write(nb, str(src / "index.ipynb"))
    out = tmp_path / "html"
    cmd = [sys.executable, "-m", "sphinx", "-b", "html", "-q", str(src), str(out)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    page = (out / "index.html").read_text()
    assert "PLAIN-TEXT-OUTPUT" in page
