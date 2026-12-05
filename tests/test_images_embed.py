"""Tests for `tojupyter_images_embed`: image files carried in the notebook.

Each test builds tests/images_embed (RST, needs only Sphinx) or
tests/images_embed_glue (a stored MyST-NB glue output, built with execution
off) with the jupyter builder, in a temporary copy, and reads the notebooks
it writes. The option is set with `-D tojupyter_images_embed=<mode>`.
"""
import base64
import re
import shutil
import subprocess
import sys
from pathlib import Path

import myst_nb  # noqa: F401 -- a dependency of sphinx-tojupyter; the glue tests need it
import nbformat
import pytest

FIXTURE = Path(__file__).parent / "images_embed"
GLUE_FIXTURE = Path(__file__).parent / "images_embed_glue"
URL = "https://example.org/_static/"
MODES = ["data-uri", "attachment"]


def build(tmp_path, *overrides, warnings_as_errors=False, extra_files=None, fixture=FIXTURE,
          conf_extra=""):
    src = tmp_path / "src"
    shutil.copytree(fixture, src, ignore=shutil.ignore_patterns("_build"))
    if conf_extra:
        with open(src / "conf.py", "a") as f:
            f.write("\n" + conf_extra + "\n")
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


def embed(mode):
    return "tojupyter_images_embed=" + mode


def assert_clean(result):
    # A clean build: exit 0 and no warning. With -W the builder fails a build
    # that warned (since #74); checking stderr too covers builds without -W.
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


def data_uri(mime, path):
    return "data:{};base64,{}".format(mime, b64(path))


# --- off -------------------------------------------------------------------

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


@pytest.mark.parametrize("setting", ["tojupyter_images_embed = False", "tojupyter_images_embed = None"])
def test_false_or_none_is_off(tmp_path, setting):
    result, _, out = build(tmp_path, warnings_as_errors=True, conf_extra=setting)
    assert_clean(result)
    nb = read(out, "figures.ipynb")
    assert URL + "figure.png" in markdown(nb)
    assert attachments(nb) == {}


@pytest.mark.parametrize("value", ["yes", "True"])
def test_unknown_value_warns_and_keeps_urls(tmp_path, value):
    result, _, out = build(tmp_path, embed(value))
    assert result.returncode == 0, result.stderr
    assert "tojupyter_images_embed must be 'data-uri' or 'attachment'" in result.stderr
    nb = read(out, "figures.ipynb")
    assert URL + "figure.png" in markdown(nb)
    assert attachments(nb) == {}


# --- data-uri ----------------------------------------------------------------

def test_data_uri_inlines_every_local_image(tmp_path):
    result, src, out = build(tmp_path, embed("data-uri"), warnings_as_errors=True)
    assert_clean(result)
    for name in ("figures.ipynb", "cells.ipynb", "wildcard.ipynb", "sub/page.ipynb"):
        nb = read(out, name)
        assert attachments(nb) == {}, name
        assert "attachment:" not in markdown(nb), name
        assert URL not in markdown(nb), name
    text = markdown(read(out, "figures.ipynb"))
    assert "![A caption]({})".format(data_uri("image/png", src / "_static/figure.png")) in text
    assert "![A photo]({})".format(data_uri("image/jpeg", src / "_static/photo.jpg")) in text
    assert "![diagram.svg]({})".format(data_uri("image/svg+xml", src / "_static/diagram.svg")) in text
    assert "![plot.png]({})".format(data_uri("image/png", src / "_static/b/plot.png")) in text
    # a remote image is left alone
    assert "(https://example.org/remote.png)" in text


def test_data_uri_html_images(tmp_path):
    result, src, out = build(tmp_path, embed("data-uri"), "tojupyter_images_markdown=0")
    assert result.returncode == 0, result.stderr
    text = markdown(read(out, "figures.ipynb"))
    assert '<img src="{}"'.format(data_uri("image/png", src / "_static/figure.png")) in text


# --- attachment ----------------------------------------------------------------

def test_attachment_attaches_raster_images(tmp_path):
    result, src, out = build(tmp_path, embed("attachment"), warnings_as_errors=True)
    assert_clean(result)
    nb = read(out, "figures.ipynb")
    text = markdown(nb)
    att = attachments(nb)

    assert "![A caption](attachment:figure.png)" in text
    assert "![A photo](attachment:photo.jpg)" in text
    assert att["figure.png"] == {"image/png": b64(src / "_static/figure.png")}
    assert att["photo.jpg"] == {"image/jpeg": b64(src / "_static/photo.jpg")}
    # no local image is left pointing at the site
    assert URL not in text
    # a remote image is left alone
    assert "(https://example.org/remote.png)" in text


def test_attachments_belong_to_the_cell_that_uses_them(tmp_path):
    # cells.rst spreads its images over several markdown cells
    result, src, out = build(tmp_path, embed("attachment"))
    assert result.returncode == 0, result.stderr
    for name in ("figures.ipynb", "cells.ipynb", "wildcard.ipynb", "sub/page.ipynb"):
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


def test_attachment_same_name_and_repeats(tmp_path):
    result, src, out = build(tmp_path, embed("attachment"))
    assert result.returncode == 0, result.stderr
    att = attachments(read(out, "figures.ipynb"))
    # two different files called plot.png get distinct names, the repeat reuses its first one
    assert att["plot.png"] == {"image/png": b64(src / "_static/a/plot.png")}
    assert att["plot_1.png"] == {"image/png": b64(src / "_static/b/plot.png")}
    assert "plot_2.png" not in att


def test_attachment_svg_inline(tmp_path):
    # JupyterLab doesn't render SVG attachments, so SVG goes inline as a data URI
    result, src, out = build(tmp_path, embed("attachment"))
    assert result.returncode == 0, result.stderr
    nb = read(out, "figures.ipynb")
    svg = data_uri("image/svg+xml", src / "_static/diagram.svg")
    assert "![diagram.svg]({})".format(svg) in markdown(nb)
    assert "diagram.svg" not in attachments(nb)


def test_attachment_from_subfolder_page(tmp_path):
    result, src, out = build(tmp_path, embed("attachment"))
    assert result.returncode == 0, result.stderr
    nb = read(out, "sub/page.ipynb")
    assert "![figure.png](attachment:figure.png)" in markdown(nb)
    assert attachments(nb)["figure.png"] == {"image/png": b64(src / "_static/figure.png")}


def test_attachment_html_images(tmp_path):
    result, _, out = build(tmp_path, embed("attachment"), "tojupyter_images_markdown=0")
    assert result.returncode == 0, result.stderr
    nb = read(out, "figures.ipynb")
    assert '<img src="attachment:figure.png"' in markdown(nb)
    assert "figure.png" in attachments(nb)


# --- both modes ------------------------------------------------------------------

@pytest.mark.parametrize("mode", MODES)
def test_alt_text_is_escaped(tmp_path, mode):
    # cells.rst gives photo.jpg the alt text `a [b] c\`
    result, _, out = build(tmp_path, embed(mode))
    assert result.returncode == 0, result.stderr
    assert "![a \\[b\\] c\\\\](" in markdown(read(out, "cells.ipynb"))


@pytest.mark.parametrize("mode", MODES)
def test_wildcard_image_uses_its_candidate(tmp_path, mode):
    # wildcard.rst has `_static/photo.*`; Sphinx finds photo.jpg
    result, src, out = build(tmp_path, embed(mode), warnings_as_errors=True)
    assert_clean(result)
    nb = read(out, "wildcard.ipynb")
    text = markdown(nb)
    if mode == "attachment":
        assert "![photo](attachment:photo.jpg)" in text
        assert attachments(nb) == {"photo.jpg": {"image/jpeg": b64(src / "_static/photo.jpg")}}
    else:
        assert "![photo]({})".format(data_uri("image/jpeg", src / "_static/photo.jpg")) in text
    # any URI with :// is remote, as Sphinx decides it
    assert "(ftp://example.org/remote-ftp.png)" in text


@pytest.mark.parametrize("mode", MODES)
def test_off_for_pdf_target(tmp_path, mode):
    # the jupyterpdf builder sets tojupyter_target_pdf; embedding leaves it alone
    result, _, out = build(tmp_path, embed(mode), "tojupyter_target_pdf=1")
    assert result.returncode == 0, result.stderr
    for name in ("figures.ipynb", "cells.ipynb"):
        nb = read(out, name)
        assert attachments(nb) == {}
        assert "attachment:" not in markdown(nb)
        assert "data:image" not in markdown(nb)


@pytest.mark.parametrize("mode", ["off"] + MODES)
def test_missing_file_falls_back_to_url(tmp_path, mode):
    page = "Missing\n=======\n\n.. image:: _static/missing.png\n"
    overrides = [] if mode == "off" else [embed(mode)]
    result, _, out = build(tmp_path, *overrides, extra_files={"missing.rst": page})
    assert result.returncode == 0, result.stderr
    nb = read(out, "missing.ipynb")
    assert "![{0}missing.png]({0}missing.png)".format(URL) in markdown(nb)
    assert attachments(nb) == {}
    ours = "could not embed image _static/missing.png"
    if mode == "off":
        assert ours not in result.stderr
    else:
        assert ours in result.stderr


def test_missing_file_warning_can_be_suppressed(tmp_path):
    page = "Missing\n=======\n\n.. image:: _static/missing.png\n"
    result, _, _ = build(tmp_path, embed("data-uri"),
                         "suppress_warnings=tojupyter.images_embed",
                         extra_files={"missing.rst": page})
    assert result.returncode == 0, result.stderr
    assert "could not embed image" not in result.stderr


# --- glued figures (MyST-NB) -------------------------------------------------------

@pytest.mark.parametrize("mode", ["off", "data-uri", "attachment", "attachment-glue-urlpath"])
def test_glued_figures(tmp_path, mode):
    overrides = []
    if mode != "off":
        overrides.append(embed(mode.replace("-glue-urlpath", "")))
    if mode.endswith("glue-urlpath"):
        overrides.append("tojupyter_glue_urlpath=https://example.org")
    result, _, out = build(tmp_path, *overrides, fixture=GLUE_FIXTURE)
    assert_clean(result)
    nb = read(out, "fig.ipynb")
    images = re.findall(r"!\[([^\]]*)\]\(([^)]*)\)", markdown(nb))
    # fig.ipynb shows the glued figure twice: with a caption, and named without one
    assert len(images) == 2
    (alt1, ref1), (alt2, ref2) = images
    if mode in ("off", "data-uri"):
        # off is 0.6.0's default for glued figures: inline data URIs
        assert ref1.startswith("data:image/png;base64,") and ref2 == ref1
        assert attachments(nb) == {}
    elif mode == "attachment":
        assert ref1.startswith("attachment:") and ref2 == ref1
        name = ref1[len("attachment:"):]
        assert list(attachments(nb)) == [name]
        assert list(attachments(nb)[name]) == ["image/png"]
    else:
        # a glue URL path still wins over embedding
        assert ref1.startswith("https://example.org/glue/")
        assert attachments(nb) == {}
    if mode in MODES:
        # embedded: the caption, else the figure's name, never myst-nb's hashed file name
        assert (alt1, alt2) == ("A glued caption", "glued-nocap")
