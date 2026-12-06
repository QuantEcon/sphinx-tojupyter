"""Build the test fixtures and compare their notebooks with the references.

A fixture is a Sphinx project in a folder of tests/ that keeps reference
notebooks in an ``ipynb/`` folder beside its ``conf.py``. The references are
the notebooks the jupyter builder is expected to write for the fixture, at the
same paths.

Two notebooks match when they hold the same cells, with the same ids, types,
sources and attachments. The builder derives each cell's id from its source, so
two builds of the same sources give the same ids. Notebook and cell metadata,
and outputs, are not compared. Nor are the bytes of embedded data, a data URI
in a cell's source or an attachment, or the content hash that myst-nb puts in
the name of a glued image's file: the PNGs that matplotlib draws for tests/glue
differ between Linux, macOS and Windows even with one matplotlib version, and
with a local matplotlibrc. Nor, for that reason, is the id of a cell whose
source holds them. Where such data sits, and its mime type, are still compared;
tests/test_images_embed.py checks the bytes of embedded images exactly.

``tests/test_references.py`` runs the comparison under pytest. Run this file,
through ``nox -s update-references``, to rebuild every fixture and rewrite the
references on purpose after a change to what goes into a notebook:

    python tests/references.py [fixture ...]

Only references whose content changed are rewritten, so ``git diff`` shows
exactly the notebooks the change reaches.
"""
import copy
import io
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import nbformat
from nbdime.diffing.notebooks import diff_notebooks
from nbdime.prettyprint import PrettyPrintConfig, pretty_print_diff

TESTS = Path(__file__).resolve().parent
REFERENCES = "ipynb"


def projects():
    """The names of the folders of tests/ that hold a Sphinx project."""
    return sorted(path.parent.name for path in TESTS.glob("*/conf.py"))


def fixtures():
    """The names of the fixtures that keep reference notebooks."""
    return [name for name in projects() if (TESTS / name / REFERENCES).is_dir()]


def build(fixture, out):
    """Build a fixture with the jupyter builder into `out`; a warning fails the build."""
    cmd = [sys.executable, "-m", "sphinx", "-b", "jupyter", "-q", "-W", "--keep-going",
           str(TESTS / fixture), str(out)]
    return subprocess.run(cmd, capture_output=True, text=True)


def notebooks(folder):
    """The notebooks under `folder`, by their path relative to it, written with '/'."""
    folder = Path(folder)
    return {path.relative_to(folder).as_posix(): path
            for path in sorted(folder.rglob("*.ipynb"))
            if ".doctrees" not in path.parts}


def reference_notebooks(fixture):
    return notebooks(TESTS / fixture / REFERENCES)


# The payload of a data URI, and the content hash in the file name myst-nb gives
# a glued image (see the module docstring)
DATA_URI = re.compile(r"(data:[\w.+/-]+;base64,)[A-Za-z0-9+/=]+")
HASHED_NAME = re.compile(r"\b[0-9a-f]{64}(\.\w+)")


def _comparable(nb):
    # A copy without what is not compared (see the module docstring).
    nb = copy.deepcopy(nb)
    nb.metadata = {}
    for cell in nb.cells:
        cell["metadata"] = {}
        if "outputs" in cell:
            cell["outputs"] = []
        source = DATA_URI.sub(r"\1<data>", cell["source"])
        source = HASHED_NAME.sub(r"<sha256>\1", source)
        if source != cell["source"]:
            # the id is derived from the bytes just left out
            cell["id"] = "<data>"
        cell["source"] = source
        for bundle in cell.get("attachments", {}).values():
            for mime in bundle:
                bundle[mime] = "<data>"
    return nb


def diff(generated, reference):
    """How the notebook at `generated` differs from the one at `reference`, as text.

    The empty string means they match.
    """
    ref = _comparable(nbformat.read(str(reference), as_version=4))
    new = _comparable(nbformat.read(str(generated), as_version=4))
    changes = diff_notebooks(ref, new)
    if not changes:
        return ""
    out = io.StringIO()
    pretty_print_diff(ref, changes, "",
                      PrettyPrintConfig(out=out, use_git=False, use_diff=False, use_color=False))
    return out.getvalue()


def update(names=None):
    """Rebuild fixtures and rewrite their references where the content changed.

    `names` defaults to every fixture that keeps references; naming a project
    that has none yet creates its ``ipynb/`` folder. Returns the number of
    fixtures that failed to build cleanly, whose references are left as they are.
    """
    failed = 0
    for fixture in names or fixtures():
        refdir = TESTS / fixture / REFERENCES
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "jupyter"
            result = build(fixture, out)
            if result.returncode != 0:
                print("[{}] the build failed, so its references are unchanged:\n{}".format(
                    fixture, result.stderr))
                failed += 1
                continue
            generated = notebooks(out)
            existing = notebooks(refdir)
            changes = []
            for name in sorted(set(existing) - set(generated)):
                existing[name].unlink()
                changes.append("removed " + name)
            for name, path in generated.items():
                target = refdir / name
                if name not in existing:
                    changes.append("added   " + name)
                elif diff(path, target):
                    changes.append("changed " + name)
                else:
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target)
        for change in changes:
            print("[{}] {}".format(fixture, change))
        print("[{}] {} notebooks built, {} references added, changed or removed".format(
            fixture, len(generated), len(changes)))
    return failed


if __name__ == "__main__":
    unknown = [name for name in sys.argv[1:] if name not in projects()]
    if unknown:
        sys.exit("Not a Sphinx project in tests/: {}".format(", ".join(unknown)))
    sys.exit(update(sys.argv[1:]))
