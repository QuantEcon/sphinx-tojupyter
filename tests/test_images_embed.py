"""Tests for `tojupyter_images_embed`: static images carried in the notebook.

Each test builds the project in tests/images_embed with the jupyter builder,
in a temporary copy, and reads the notebooks it writes.
"""
import base64
import re
import shutil
import subprocess
import sys
from pathlib import Path

import nbformat
import pytest

FIXTURE = Path(__file__).parent / "images_embed"
GLUE_FIXTURE = Path(__file__).parent / "images_embed_glue"
URL = "https://example.org/_static/"


def build(tmp_path, *overrides, warnings_as_errors=False, extra_files=None, fixture=FIXTURE):
    src = tmp_path / "src"
    shutil.copytree(fixture, src, ignore=shutil.ignore_patterns("_build"))
    for name, text in (extra_files or {}).items():
        (src / name).write_text(text)
    out = tmp_path / "out"
    cmd = [sys.executable, "-m", "sphinx", "-b", "jupyter", "-E", "-q"]
    if warnings_as_errors:
        cmd.append("-W")
    for override in overrides:
        cmd += ["-D", override]
    cmd += [str(src), str(out)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result, src, out


def assert_clean(result):
    # The jupyter builder exits 0 from finish(), so with Sphinx 8 `-W` alone
    # doesn't fail the build on a warning: check stderr as well.
    assert result.returncode == 0, result.stderr
    assert "WARNING" not in result.stderr, result.stderr


def read(out, name):
    nb = nbformat.read(str(out / name), as_version=4)
    nbformat.validate(nb)
    return nb


def markdown(nb):
    return "\n".join(c.source for c in nb.cells if c.cell_type == "markdown")


def attachments(nb):
    found = {}
    for cell in nb.cells:
        for name, bundle in cell.get("attachments", {}).items():
            found[name] = bundle
    return found


def b64(path):
    return base64.b64encode(path.read_bytes()).decode("ascii")


def test_off_by_default_keeps_urls(tmp_path):
    result, _, out = build(tmp_path, warnings_as_errors=True)
    assert_clean(result)
    nb = read(out, "figures.ipynb")
    text = markdown(nb)
    assert URL + "figure.png" in text
    assert URL + "photo.jpg" in text
    assert URL + "diagram.svg" in text
    assert "attachment:" not in text
    assert "data:" not in text
    assert attachments(nb) == {}


def test_embed_attaches_raster_images(tmp_path):
    result, src, out = build(tmp_path, "tojupyter_images_embed=1", warnings_as_errors=True)
    assert_clean(result)
    nb = read(out, "figures.ipynb")
    text = markdown(nb)
    att = attachments(nb)

    assert "![figure.png](attachment:figure.png)" in text
    assert "![A photo](attachment:photo.jpg)" in text
    assert att["figure.png"] == {"image/png": b64(src / "_static/figure.png")}
    assert att["photo.jpg"] == {"image/jpeg": b64(src / "_static/photo.jpg")}
    # no local image is left pointing at the site
    assert URL not in text
    # a remote image is left alone
    assert "(https://example.org/remote.png)" in text


def test_embed_attachments_belong_to_the_cell_that_uses_them(tmp_path):
    # cells.rst spreads its images over several markdown cells
    result, src, out = build(tmp_path, "tojupyter_images_embed=1")
    assert result.returncode == 0, result.stderr
    for name in ("figures.ipynb", "cells.ipynb", "sub/page.ipynb"):
        for cell in read(out, name).cells:
            attached = set(cell.get("attachments", {}))
            referenced = set(re.findall(r"attachment:([^)\"\s]+)", cell.source))
            assert attached == referenced, (name, cell.source)

    md = [c for c in read(out, "cells.ipynb").cells if c.cell_type == "markdown"]
    with_images = [c for c in md if "attachment:" in c.source]
    assert len(with_images) == 3
    first, second, third = with_images
    # a new cell starts its names over: each plot.png is its own cell's plot.png
    assert first.attachments == {"plot.png": {"image/png": b64(src / "_static/a/plot.png")}}
    assert second.attachments == {"plot.png": {"image/png": b64(src / "_static/b/plot.png")}}
    assert set(third.attachments) == {"figure.png", "plot.png", "photo.jpg"}
    assert third.attachments["plot.png"] == {"image/png": b64(src / "_static/a/plot.png")}


def test_embed_escapes_alt_text(tmp_path):
    # cells.rst gives photo.jpg the alt text `a [b] c\`
    result, _, out = build(tmp_path, "tojupyter_images_embed=1")
    assert result.returncode == 0, result.stderr
    assert "![a \\[b\\] c\\\\](attachment:photo.jpg)" in markdown(read(out, "cells.ipynb"))


def test_embed_off_for_pdf_target(tmp_path):
    # the jupyterpdf builder sets tojupyter_target_pdf; embedding leaves it alone
    result, _, out = build(tmp_path, "tojupyter_images_embed=1", "tojupyter_target_pdf=1")
    assert result.returncode == 0, result.stderr
    for name in ("figures.ipynb", "cells.ipynb"):
        nb = read(out, name)
        assert attachments(nb) == {}
        assert "attachment:" not in markdown(nb)
        assert "data:image" not in markdown(nb)


def test_embed_same_name_and_repeats(tmp_path):
    result, src, out = build(tmp_path, "tojupyter_images_embed=1")
    assert result.returncode == 0, result.stderr
    att = attachments(read(out, "figures.ipynb"))
    # two different files called plot.png get distinct names, the repeat reuses its first one
    assert att["plot.png"] == {"image/png": b64(src / "_static/a/plot.png")}
    assert att["plot_1.png"] == {"image/png": b64(src / "_static/b/plot.png")}
    assert "plot_2.png" not in att


def test_embed_svg_inline(tmp_path):
    # JupyterLab doesn't render SVG attachments, so SVG goes inline as a data URI
    result, src, out = build(tmp_path, "tojupyter_images_embed=1")
    assert result.returncode == 0, result.stderr
    nb = read(out, "figures.ipynb")
    data_uri = "data:image/svg+xml;base64," + b64(src / "_static/diagram.svg")
    assert "![diagram.svg]({})".format(data_uri) in markdown(nb)
    assert "diagram.svg" not in attachments(nb)


def test_embed_from_subfolder_page(tmp_path):
    result, src, out = build(tmp_path, "tojupyter_images_embed=1")
    assert result.returncode == 0, result.stderr
    nb = read(out, "sub/page.ipynb")
    assert "![figure.png](attachment:figure.png)" in markdown(nb)
    assert attachments(nb)["figure.png"] == {"image/png": b64(src / "_static/figure.png")}


def test_embed_html_images(tmp_path):
    result, _, out = build(tmp_path, "tojupyter_images_embed=1", "tojupyter_images_markdown=0")
    assert result.returncode == 0, result.stderr
    nb = read(out, "figures.ipynb")
    assert '<img src="attachment:figure.png"' in markdown(nb)
    assert "figure.png" in attachments(nb)


@pytest.mark.parametrize("embed", ["0", "1"])
def test_missing_file_falls_back_to_url(tmp_path, embed):
    page = "Missing\n=======\n\n.. image:: _static/missing.png\n"
    result, _, out = build(tmp_path, "tojupyter_images_embed=" + embed,
                           extra_files={"missing.rst": page})
    assert result.returncode == 0, result.stderr
    nb = read(out, "missing.ipynb")
    assert "![{0}missing.png]({0}missing.png)".format(URL) in markdown(nb)
    assert attachments(nb) == {}
    ours = "could not embed image _static/missing.png"
    if embed == "1":
        assert ours in result.stderr
    else:
        assert ours not in result.stderr


def test_missing_file_warning_can_be_suppressed(tmp_path):
    page = "Missing\n=======\n\n.. image:: _static/missing.png\n"
    result, _, _ = build(tmp_path, "tojupyter_images_embed=1",
                         "suppress_warnings=tojupyter.images_embed",
                         extra_files={"missing.rst": page})
    assert result.returncode == 0, result.stderr
    assert "could not embed image" not in result.stderr


@pytest.mark.parametrize("mode", ["off", "on", "on-glue-urlpath"])
def test_glued_figures(tmp_path, mode):
    pytest.importorskip("myst_nb")
    overrides = ["tojupyter_images_embed=" + ("0" if mode == "off" else "1")]
    if mode == "on-glue-urlpath":
        overrides.append("tojupyter_glue_urlpath=https://example.org")
    result, _, out = build(tmp_path, *overrides, fixture=GLUE_FIXTURE)
    assert_clean(result)
    nb = read(out, "fig.ipynb")
    images = re.findall(r"!\[[^\]]*\]\(([^)]*)\)", markdown(nb))
    assert len(images) == 1
    if mode == "off":
        # today's default: glued figures inline as data URIs
        assert images[0].startswith("data:image/png;base64,")
        assert attachments(nb) == {}
    elif mode == "on":
        assert images[0].startswith("attachment:")
        name = images[0][len("attachment:"):]
        assert list(attachments(nb)) == [name]
        assert list(attachments(nb)[name]) == ["image/png"]
    else:
        # a glue URL path still wins over embedding
        assert images[0].startswith("https://example.org/glue/")
        assert attachments(nb) == {}
