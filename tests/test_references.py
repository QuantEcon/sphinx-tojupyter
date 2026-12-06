"""Each fixture's notebooks match its reference notebooks.

Every folder of tests/ that keeps reference notebooks in ``ipynb/`` is built
once with the jupyter builder, with warnings as errors, and each notebook it
writes is compared with the reference at the same path (see references.py for
what is compared). A change to what goes into a notebook fails here; when the
change is meant, ``nox -s update-references`` rewrites the references, and the
pull request says why each one changed.
"""
import pytest

import references

FIXTURES = references.fixtures()
NOTEBOOKS = [(fixture, name)
             for fixture in FIXTURES
             for name in references.reference_notebooks(fixture)]


@pytest.fixture(scope="session")
def built(tmp_path_factory):
    """Build a fixture once per test run; returns the build result and its output folder."""
    builds = {}

    def get(fixture):
        if fixture not in builds:
            out = tmp_path_factory.mktemp(fixture) / "jupyter"
            builds[fixture] = (references.build(fixture, out), out)
        return builds[fixture]

    return get


def test_fixtures_found():
    assert "base" in FIXTURES


@pytest.mark.parametrize("fixture", FIXTURES)
def test_builds_without_warnings(fixture, built):
    result, _ = built(fixture)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("fixture", FIXTURES)
def test_every_notebook_has_a_reference(fixture, built):
    _, out = built(fixture)
    generated = set(references.notebooks(out))
    expected = set(references.reference_notebooks(fixture))
    assert generated - expected == set(), "notebooks with no reference in ipynb/"
    assert expected - generated == set(), "references to notebooks the build no longer writes"


@pytest.mark.parametrize("fixture, name", NOTEBOOKS,
                         ids=["{}/{}".format(*case) for case in NOTEBOOKS])
def test_notebook_matches_reference(fixture, name, built):
    _, out = built(fixture)
    generated = out / name
    assert generated.exists(), "the build no longer writes {}".format(name)
    reference = references.reference_notebooks(fixture)[name]
    changes = references.diff(generated, reference)
    if changes:
        pytest.fail("{} differs from its reference:\n{}".format(name, changes), pytrace=False)
