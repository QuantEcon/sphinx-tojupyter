"""The jupyter builder's exit status (#69).

The builder used to call exit() at the end of finish(), which ended the
process with 0 before Sphinx could apply -W --keep-going to the build's
warnings. Each test writes a one-page project to a temporary folder and
builds it with the jupyter builder.
"""
import subprocess
import sys

CONF = '''
project = "exit-status"
master_doc = "index"
extensions = ["sphinx_tojupyter"]
tojupyter_kernels = {
    "python3": {
        "kernelspec": {"display_name": "Python", "language": "python3", "name": "python3"},
        "file_extension": ".py",
    },
}
tojupyter_default_lang = "python3"
'''

CLEAN = "Exit status\n===========\n\nNothing to warn about.\n"
WARNS = "Exit status\n===========\n\nA reference to :ref:`no-such-label`.\n"

# a stand-in for a failed notebook execution (execute_nb.py sets the same flag)
EXECUTION_FAILED = '''

def _execution_failed(app):
    app.builder.execution_status_code = 1

def setup(app):
    app.connect("builder-inited", _execution_failed)
'''


def build(tmp_path, page, *flags, conf_extra=""):
    src = tmp_path / "src"
    src.mkdir()
    (src / "conf.py").write_text(CONF + conf_extra)
    (src / "index.rst").write_text(page)
    cmd = [sys.executable, "-m", "sphinx", "-b", "jupyter", "-q", *flags,
           str(src), str(tmp_path / "out")]
    return subprocess.run(cmd, capture_output=True, text=True)


def test_clean_build_exits_0(tmp_path):
    result = build(tmp_path, CLEAN, "-W", "--keep-going")
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "out" / "index.ipynb").exists()


def test_warning_without_W_exits_0(tmp_path):
    result = build(tmp_path, WARNS)
    assert result.returncode == 0, result.stderr
    assert "no-such-label" in result.stderr


def test_warning_with_W_keep_going_exits_1(tmp_path):
    result = build(tmp_path, WARNS, "-W", "--keep-going")
    assert "no-such-label" in result.stderr
    assert result.returncode == 1, result.stderr
    # --keep-going still writes the notebook
    assert (tmp_path / "out" / "index.ipynb").exists()


def test_failed_execution_exits_1(tmp_path):
    result = build(tmp_path, CLEAN, conf_extra=EXECUTION_FAILED)
    assert result.returncode == 1, result.stderr
