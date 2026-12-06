"""scripts/check_links.py, run on tests/myst_lecture's notebooks and HTML build."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("sphinx_proof")
pytest.importorskip("sphinx_exercise")
pytest.importorskip("sphinxcontrib.bibtex")

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "tests" / "myst_lecture"
URLPATH = "https://example.org/lectures/"


def sphinx(builder, out):
    cmd = [sys.executable, "-m", "sphinx", "-q", "-W", "-b", builder, str(FIXTURE), str(out)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


def check_links(notebooks, html, *extra):
    cmd = [sys.executable, str(ROOT / "scripts" / "check_links.py"), str(notebooks), str(html),
           "--urlpath", URLPATH, *extra]
    return subprocess.run(cmd, capture_output=True, text=True)


def test_check_links_passes_and_reports_a_broken_link(tmp_path):
    notebooks, html = tmp_path / "jupyter", tmp_path / "html"
    sphinx("jupyter", notebooks)
    sphinx("html", html)

    result = check_links(notebooks, html, "--sources", str(FIXTURE))
    assert result.returncode == 0, result.stdout
    assert result.stdout.strip().endswith(" 0 problems")

    # a website link to an id the HTML build doesn't have
    page = notebooks / "sub" / "ergodicity.ipynb"
    text = page.read_text(encoding="utf-8")
    assert "intro.html#intro-thm" in text
    page.write_text(text.replace("intro.html#intro-thm", "intro.html#no-such-id"), encoding="utf-8")
    report = tmp_path / "problems.json"
    result = check_links(notebooks, html, "--json", str(report))
    assert result.returncode == 1
    problems = json.loads(report.read_text(encoding="utf-8"))
    assert problems == [{
        "notebook": "sub/ergodicity.ipynb",
        "text": "ergodicity to root theorem",
        "target": URLPATH + "intro.html#no-such-id",
        "reason": "website link: intro.html has no id no-such-id",
    }]
