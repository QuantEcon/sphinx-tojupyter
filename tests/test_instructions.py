"""The instructions for agents and contributors match the repository (#83).

``AGENTS.md`` holds them, and ``.github/copilot-instructions.md``, where GitHub
Copilot reads instructions, is a one-line pointer to it. In ``AGENTS.md`` and
the testing documents, every path in backticks that starts at one of the
repository's folders exists, and so does every file named by itself in
backticks, at the root or beside the document. Every session they name, after
``nox -s`` or in the first column of a table, is one ``noxfile.py`` defines.
"""
import ast
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DOCUMENTS = ["AGENTS.md", "TESTING.md", "TESTING_QUANTECON.md", "tests/README.md"]
# a path from the repository's root, in backticks; a build folder or a
# placeholder such as research/YYYY-MM-DD-topic/ is not one
PATH = re.compile(r"`((?:sphinx_tojupyter|tests|scripts|docs|research|\.github)/[\w./-]+)`")
NOT_A_PATH = re.compile(r"_build|YYYY")
# a file named by itself, in backticks: at the root, or beside the document
NAME = re.compile(r"`([\w-]+\.(?:md|py|yml))`")
# files of a fixture or a lecture series, not of this repository
NOT_OURS = {"conf.py", "_config.yml", "environment.yml"}
SESSION = re.compile(r"nox -s \"?([\w.-]+)")
# the names in backticks in the first column of a table row
TABLE_ROW = re.compile(r"^\| *(`[^|]*)\|", re.MULTILINE)
BACKTICKED = re.compile(r"`([\w.-]+)`")


def sessions():
    """The names of the sessions noxfile.py defines, without their Python version."""
    names = set()
    for node in ast.parse((ROOT / "noxfile.py").read_text(encoding="utf-8")).body:
        if not isinstance(node, ast.FunctionDef):
            continue
        for decorator in node.decorator_list:
            call = isinstance(decorator, ast.Call)
            if ast.unparse(decorator.func if call else decorator) == "nox.session":
                given = [k.value.value for k in decorator.keywords if k.arg == "name"] if call else []
                names.add(given[0] if given else node.name)
    return names


def test_agents_md_and_its_pointer():
    assert (ROOT / "AGENTS.md").is_file()
    pointer = (ROOT / ".github" / "copilot-instructions.md").read_text(encoding="utf-8")
    assert len(pointer.strip().splitlines()) == 1
    assert "AGENTS.md" in pointer
    # Copilot doesn't read a copy at the root (#83 S3)
    assert not (ROOT / "copilot-instructions.md").exists()


@pytest.mark.parametrize("document", DOCUMENTS)
def test_named_paths_exist(document):
    text = (ROOT / document).read_text(encoding="utf-8")
    named = [path for path in PATH.findall(text) if not NOT_A_PATH.search(path)]
    missing = [path for path in named if not (ROOT / path).exists()]
    folder = (ROOT / document).parent
    names = [name for name in NAME.findall(text) if name not in NOT_OURS]
    missing += [name for name in names
                if not (ROOT / name).exists() and not (folder / name).exists()]
    assert named + names
    assert missing == []


@pytest.mark.parametrize("document", DOCUMENTS)
def test_named_sessions_exist(document):
    text = (ROOT / document).read_text(encoding="utf-8")
    named = SESSION.findall(text)
    if document == "TESTING.md":
        # its table of sessions
        named += [name for cell in TABLE_ROW.findall(text) for name in BACKTICKED.findall(cell)]
    named = {re.sub(r"-3\.\d+$", "", name) for name in named}
    assert named - sessions() == set()
