"""Options renamed in #81 S4, whose old names still work.

The misspelled `tojuyter_drop_html_raw` is now `tojupyter_drop_raw_html`. The
old name sets the new option, unless the project sets the new one too, and
warns once with type "tojupyter" and subtype "deprecated_option".
"""
import json
import subprocess
import sys

import pytest

CONF = '''
project = "deprecated-options"
master_doc = "index"
extensions = ["sphinx_tojupyter"]
'''
PAGE = """Raw HTML
========

Before.

.. raw:: html

   <div class="kept">raw html</div>

After.
"""
OLD, NEW = "tojuyter_drop_html_raw", "tojupyter_drop_raw_html"


def build(tmp_path, conf_extra="", *flags):
    src = tmp_path / "src"
    src.mkdir(parents=True)
    (src / "conf.py").write_text(CONF + conf_extra)
    (src / "index.rst").write_text(PAGE)
    out = tmp_path / "out"
    cmd = [sys.executable, "-m", "sphinx", "-b", "jupyter", "-q", *flags, str(src), str(out)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result, out


def warnings(stderr):
    return [line for line in stderr.splitlines() if "WARNING" in line]


def cells(out):
    nb = json.loads((out / "index.ipynb").read_text())
    return [(cell["cell_type"], "".join(cell["source"])) for cell in nb["cells"]]


def keeps_raw_html(out):
    return any('<div class="kept">' in source for _, source in cells(out))


def test_new_name_unset_drops_raw_html(tmp_path):
    result, out = build(tmp_path, "", "-W")
    assert result.returncode == 0, result.stderr
    assert warnings(result.stderr) == []
    assert not keeps_raw_html(out)


@pytest.mark.parametrize("value", [True, False])
def test_new_name_in_conf_py(tmp_path, value):
    result, out = build(tmp_path, "{} = {}\n".format(NEW, value), "-W")
    assert result.returncode == 0, result.stderr
    assert keeps_raw_html(out) is not value


@pytest.mark.parametrize("value", ["0", "1"])
def test_new_name_with_D(tmp_path, value):
    result, out = build(tmp_path, "", "-W", "-D", "{}={}".format(NEW, value))
    assert result.returncode == 0, result.stderr
    assert keeps_raw_html(out) is (value == "0")


@pytest.mark.parametrize("value", [True, False])
def test_old_name_in_conf_py_warns_once_and_sets_new(tmp_path, value):
    result, out = build(tmp_path / "old", "{} = {}\n".format(OLD, value))
    assert result.returncode == 0, result.stderr
    found = warnings(result.stderr)
    assert len(found) == 1, result.stderr
    assert "{} is deprecated: use {}".format(OLD, NEW) in found[0]
    new_result, new_out = build(tmp_path / "new", "{} = {}\n".format(NEW, value))
    assert new_result.returncode == 0, new_result.stderr
    assert cells(out) == cells(new_out)
    assert keeps_raw_html(out) is not value


@pytest.mark.parametrize("value", ["0", "1"])
def test_old_name_with_D_warns_once_and_sets_new(tmp_path, value):
    result, out = build(tmp_path / "old", "", "-D", "{}={}".format(OLD, value))
    assert result.returncode == 0, result.stderr
    found = warnings(result.stderr)
    assert len(found) == 1, result.stderr
    assert "{} is deprecated".format(OLD) in found[0]
    new_result, new_out = build(tmp_path / "new", "", "-D", "{}={}".format(NEW, value))
    assert cells(out) == cells(new_out)
    assert keeps_raw_html(out) is (value == "0")


def test_new_name_wins_when_both_are_set(tmp_path):
    result, out = build(tmp_path, "{} = False\n{} = True\n".format(OLD, NEW))
    assert result.returncode == 0, result.stderr
    assert len(warnings(result.stderr)) == 1, result.stderr
    assert not keeps_raw_html(out)


def test_W_turns_it_into_an_error(tmp_path):
    result, _ = build(tmp_path, "{} = False\n".format(OLD), "-W")
    assert result.returncode != 0
    assert "{} is deprecated".format(OLD) in result.stderr


def test_suppress_warnings_silences_it(tmp_path):
    conf = '{} = False\nsuppress_warnings = ["tojupyter.deprecated_option"]\n'.format(OLD)
    result, out = build(tmp_path, conf, "-W")
    assert result.returncode == 0, result.stderr
    assert warnings(result.stderr) == []
    assert keeps_raw_html(out)
