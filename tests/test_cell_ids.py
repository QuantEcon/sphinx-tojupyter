"""Cell ids derived from the cell's source (#84 S2)."""
import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

from sphinx_tojupyter.builders.jupyter import stable_cell_ids


def notebook(*sources):
    nb = new_notebook()
    nb.cells = [new_markdown_cell(source) if source.startswith("#") else new_code_cell(source)
                for source in sources]
    return stable_cell_ids(nb)


def ids(nb):
    return [cell.id for cell in nb.cells]


def test_same_sources_give_same_ids():
    assert ids(notebook("# Title", "x = 1", "y = 2")) == ids(notebook("# Title", "x = 1", "y = 2"))


def test_ids_are_short_hex_and_valid():
    nb = notebook("# Title", "x = 1")
    assert all(len(i) == 8 and int(i, 16) >= 0 for i in ids(nb))
    nbformat.validate(nb)


def test_a_repeated_source_gets_a_counter():
    nb = notebook("x = 1", "# Between", "x = 1", "x = 1")
    first = ids(nb)[0]
    assert ids(nb)[2:] == [first + "-2", first + "-3"]
    assert len(set(ids(nb))) == 4
    nbformat.validate(nb)


def test_an_unchanged_cell_keeps_its_id():
    before = ids(notebook("# Title", "x = 1", "y = 2", "z = 3"))
    after = ids(notebook("# Title", "x = 10", "y = 2", "z = 3", "w = 4"))
    assert after[0] == before[0]
    assert after[1] != before[1]
    assert after[2:4] == before[2:4]


def test_markdown_and_code_cells_with_one_source_differ():
    nb = new_notebook()
    nb.cells = [new_markdown_cell("x = 1"), new_code_cell("x = 1")]
    stable_cell_ids(nb)
    assert ids(nb)[1] == ids(nb)[0] + "-2"
