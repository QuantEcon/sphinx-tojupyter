"""The instructions for agents and contributors match the repository (#83 S2).

``AGENTS.md`` holds them, and ``copilot-instructions.md`` is a one-line pointer
to it. Every repository path that ``AGENTS.md`` and the testing documents name
exists, and so does every file they name by itself, at the root or beside the
document, and every ``nox -s`` session they name is one ``noxfile.py`` defines.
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


def sessions():
    """The names of the sessions noxfile.py defines, without their Python version."""
    names = set()
    for node in ast.parse((ROOT / "noxfile.py").read_text(encoding="utf-8")).body:
        if not isinstance(node, ast.FunctionDef):
            continue
        for decorator in node.decorator_list:
            if isinstance(decorator, ast.Call) and ast.unparse(decorator.func) == "nox.session":
                given = [k.value.value for k in decorator.keywords if k.arg == "name"]
                names.add(given[0] if given else node.name)
    return names


def test_agents_md_and_its_pointer():
    assert (ROOT / "AGENTS.md").is_file()
    pointer = (ROOT / "copilot-instructions.md").read_text(encoding="utf-8")
    assert len(pointer.strip().splitlines()) == 1
    assert "AGENTS.md" in pointer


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
    named = {re.sub(r"-3\.\d+$", "", name) for name in SESSION.findall(text)}
    assert named - sessions() == set()
