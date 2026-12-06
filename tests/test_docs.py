"""The documentation names only options that sphinx-tojupyter has (#83 S1).

Every ``tojupyter_*`` name in ``docs/`` and ``README.md`` is an option that
``setup()`` registers. A removed option, which #81 still registers so that
setting it warns, is named on the migration page only, and that page's table
of removed options lists each one. No page names an option by the
``jupyter_*`` spelling of sphinxcontrib-jupyter, which sphinx-tojupyter never
read. Beside the removed and deprecated options, ``setup()`` registers exactly
the options #81 lists.
"""
import re
from pathlib import Path

import pytest

import sphinx_tojupyter

ROOT = Path(__file__).resolve().parent.parent
MIGRATION = ROOT / "docs" / "migration.md"
PAGES = sorted(path for path in (ROOT / "docs").rglob("*.md")
               if "_build" not in path.relative_to(ROOT).parts) + [ROOT / "README.md"]
OPTION = re.compile(r"\btojupyter_[a-z0-9_]*[a-z0-9]")
OLD_SPELLING = re.compile(r"(?<![a-z0-9_])jupyter_([a-z0-9_]*[a-z0-9])")
REMOVED = set(sphinx_tojupyter.REMOVED_OPTIONS)
# the options a project can set, as #81's done-when lists them
SUPPORTED = {
    "tojupyter_kernels", "tojupyter_conversion_mode", "tojupyter_static_file_path",
    "tojupyter_default_lang", "tojupyter_lang_synonyms", "tojupyter_drop_solutions",
    "tojupyter_drop_tests", "tojupyter_dependencies", "tojupyter_target_html",
    "tojupyter_images_markdown", "tojupyter_urlpath", "tojupyter_image_urlpath",
    "tojupyter_glue_urlpath", "tojupyter_glue_images_urlpath", "tojupyter_images_embed",
    "tojupyter_latex_macros", "tojupyter_drop_raw_html",
}


class RecordingApp:
    """Records the config values setup() adds; every other call does nothing."""

    def __init__(self):
        self.config = set()
        self.options = set()

    def add_config_value(self, name, *args, **kwargs):
        self.options.add(name)

    def __getattr__(self, name):
        return lambda *args, **kwargs: None


def registered():
    app = RecordingApp()
    sphinx_tojupyter.setup(app)
    return app.options


def page_id(path):
    return path.relative_to(ROOT).as_posix()


def test_pages_found():
    names = [page_id(path) for path in PAGES]
    assert "docs/migration.md" in names
    assert "docs/config-extension-notebooks.md" in names
    assert "README.md" in names


def test_removed_options_are_registered():
    # the check below relies on them: #81 registers them so that they warn
    options = registered()
    assert REMOVED <= options
    assert set(sphinx_tojupyter.DEPRECATED_OPTIONS) <= options


def test_registers_exactly_the_supported_options():
    # #81 S5 removed SPHINX_VERSION, which nothing read. nb_mime_priority_overrides
    # is myst-nb's option, registered here only when myst-nb hasn't (as here)
    options = registered() - REMOVED - set(sphinx_tojupyter.DEPRECATED_OPTIONS)
    assert len(SUPPORTED) == 17
    assert options == SUPPORTED | {"nb_mime_priority_overrides"}


@pytest.mark.parametrize("path", PAGES, ids=page_id)
def test_every_option_named_is_registered(path):
    names = set(OPTION.findall(path.read_text(encoding="utf-8")))
    assert names - registered() == set()


@pytest.mark.parametrize("path", [p for p in PAGES if p != MIGRATION], ids=page_id)
def test_removed_options_only_on_the_migration_page(path):
    names = set(OPTION.findall(path.read_text(encoding="utf-8")))
    assert names & REMOVED == set()


def test_the_migration_page_lists_each_removed_option():
    text = MIGRATION.read_text(encoding="utf-8")
    section = text.split("## Options that are removed", 1)[1].split("\n## ", 1)[0]
    listed = set(re.findall(r"^\| `(tojupyter_[a-z0-9_]+)` \|", section, re.M))
    assert listed - REMOVED == set(), "listed as removed, but #81 doesn't warn about them"
    assert REMOVED - listed == set(), "removed, but not listed"


@pytest.mark.parametrize("path", PAGES, ids=page_id)
def test_no_option_by_its_old_spelling(path):
    options = registered()
    old = {"jupyter_" + name for name in OLD_SPELLING.findall(path.read_text(encoding="utf-8"))
           if "tojupyter_" + name in options}
    assert old == set()
