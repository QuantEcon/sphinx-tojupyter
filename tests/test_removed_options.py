"""Options that sphinx-tojupyter no longer supports (#81).

A removed option stays registered, so that a project which still sets it, in
conf.py or with -D (which is how jupyter-book passes a _config.yml), gets one
warning that names it and says what replaces it, instead of Sphinx's
"unknown config value". The warning has type "tojupyter" and subtype
"removed_option", so suppress_warnings can silence it.
"""
import re
import subprocess
import sys

import pytest

from sphinx_tojupyter import REMOVED_OPTIONS

CONF = '''
project = "removed-options"
master_doc = "index"
extensions = ["sphinx_tojupyter"]
'''
PAGE = "Removed options\n===============\n\nNothing else to warn about.\n"


def build(tmp_path, conf_extra="", *flags):
    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text(CONF + conf_extra)
    (src / "index.rst").write_text(PAGE)
    cmd = [sys.executable, "-m", "sphinx", "-b", "jupyter", "-q", *flags,
           str(src), str(tmp_path / "out")]
    return subprocess.run(cmd, capture_output=True, text=True)


def warnings(stderr):
    return [line for line in stderr.splitlines() if "WARNING" in line]


def test_no_warning_when_unset(tmp_path):
    result = build(tmp_path, "", "-W")
    assert result.returncode == 0, result.stderr
    assert warnings(result.stderr) == []


@pytest.mark.parametrize("name", sorted(REMOVED_OPTIONS))
@pytest.mark.parametrize("value", ["True", "False"])
def test_set_in_conf_py_warns_once(tmp_path, name, value):
    result = build(tmp_path, "{} = {}\n".format(name, value))
    assert result.returncode == 0, result.stderr
    found = warnings(result.stderr)
    assert len(found) == 1, result.stderr
    assert re.search(r"\b{}\b has been removed".format(name), found[0])
    assert "has no effect: " + REMOVED_OPTIONS[name] in found[0]
    assert (tmp_path / "out" / "index.ipynb").exists()


@pytest.mark.parametrize("name", sorted(REMOVED_OPTIONS))
def test_set_with_D_warns_once(tmp_path, name):
    result = build(tmp_path, "", "-D", "{}=1".format(name))
    assert result.returncode == 0, result.stderr
    found = warnings(result.stderr)
    assert len(found) == 1, result.stderr
    assert re.search(r"\b{}\b has been removed".format(name), found[0])


def test_W_turns_it_into_an_error(tmp_path):
    result = build(tmp_path, "tojupyter_execute_notebooks = True\n", "-W")
    assert result.returncode != 0
    assert "tojupyter_execute_notebooks has been removed" in result.stderr


def test_suppress_warnings_silences_it(tmp_path):
    conf = 'tojupyter_execute_notebooks = True\nsuppress_warnings = ["tojupyter.removed_option"]\n'
    result = build(tmp_path, conf, "-W")
    assert result.returncode == 0, result.stderr
    assert warnings(result.stderr) == []
