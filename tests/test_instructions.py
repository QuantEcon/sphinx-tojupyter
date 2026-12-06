"""The instructions for agents and contributors match the repository (#83 S2).

``AGENTS.md`` holds them, and ``copilot-instructions.md`` is a one-line pointer
to it. Every repository path that ``AGENTS.md`` and the testing documents name
exists, and every ``nox -s`` session they name is one ``noxfile.py`` defines.
"""
import ast
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DOCUMENTS = ["AGENTS.md", "TESTING.md", "TESTING_QUANTECON.md", "tests/README.md"]
# a path from the repository's root, in backticks; a build folder or a
# placeholder such as research/YYYY-MM-DD-topic/ is not one
PATH = re.compile(r"`((?:sphinx_tojupyter|tests|scripts|docs|research|\.github)/[\w./-]+"
                  r"|[\w-]+\.md)`")
NOT_A_PATH = re.compile(r"_build|YYYY")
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
    assert named
    missing = [path for path in named if not (ROOT / path).exists()]
    assert missing == []


@pytest.mark.parametrize("document", DOCUMENTS)
def test_named_sessions_exist(document):
    text = (ROOT / document).read_text(encoding="utf-8")
    named = {re.sub(r"-3\.\d+$", "", name) for name in SESSION.findall(text)}
    assert named - sessions() == set()
