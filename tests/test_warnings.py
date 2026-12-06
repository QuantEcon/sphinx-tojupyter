"""Warnings go through Sphinx's logger (#84 S6).

So `-W` fails a build that hits one, and `-q` keeps the progress messages
quiet. Before, they were print() calls, or calls to methods Sphinx no longer
has, which stopped the build with a traceback.
"""
import ast
import subprocess
import sys
from pathlib import Path

import pytest

PACKAGE = Path(__file__).resolve().parent.parent / "sphinx_tojupyter"


def build(tmp_path, conf_extra, *flags):
    src = tmp_path / "src"
    src.mkdir(parents=True)
    (src / "conf.py").write_text('project = "w"\nmaster_doc = "index"\nextensions = ["sphinx_tojupyter"]\n' + conf_extra)
    (src / "index.rst").write_text("Page\n====\n\nText.\n")
    cmd = [sys.executable, "-m", "sphinx", "-b", "jupyter", "-q", *flags, str(src), str(tmp_path / "out")]
    return subprocess.run(cmd, capture_output=True, text=True)


@pytest.mark.parametrize("value, message", [
    ('"foo"', "Invalid tojupyter_conversion_mode is given(foo)"),
    ("None", "tojupyter_conversion_mode is not given in conf.py"),
])
def test_conversion_mode_warns(tmp_path, value, message):
    result = build(tmp_path / "plain", "tojupyter_conversion_mode = {}\n".format(value))
    assert result.returncode == 0, result.stderr
    # with None, Sphinx also warns that the value isn't a string
    ours = [line for line in result.stderr.splitlines() if "WARNING: [sphinx-tojupyter]" in line]
    assert len(ours) == 1 and message in ours[0], result.stderr
    assert (tmp_path / "plain" / "out" / "index.ipynb").exists()


@pytest.mark.parametrize("value", ['"foo"', "None"])
def test_W_fails_on_conversion_mode_warning(tmp_path, value):
    result = build(tmp_path, "tojupyter_conversion_mode = {}\n".format(value), "-W")
    assert result.returncode != 0
    assert "tojupyter_conversion_mode" in result.stderr
    assert "Traceback" not in result.stderr


def calls(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            yield node


def test_no_print_and_no_removed_sphinx_methods():
    found = []
    for path in sorted(PACKAGE.rglob("*.py")):
        for node in calls(path):
            func = node.func
            where = "{}:{}".format(path.relative_to(PACKAGE), node.lineno)
            if isinstance(func, ast.Name) and func.id == "print":
                found.append(where + " print()")
            # Sphinx's builders and app no longer have warn() or info()
            if isinstance(func, ast.Attribute) and func.attr in ("warn", "info"):
                owner = ast.unparse(func.value)
                if "builder" in owner or owner in ("app", "self.app"):
                    found.append(where + " " + ast.unparse(func))
            # a builder isn't callable
            if ast.unparse(func) in ("self.builder", "builder"):
                found.append(where + " " + ast.unparse(func) + "()")
    assert found == []
