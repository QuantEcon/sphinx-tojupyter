"""Compare two folders of notebooks: OLD (0.8.0) and NEW (the 1.0 candidate).

    python compare.py OLD NEW

Prints, for every notebook that isn't byte for byte the same in both:
- top-level fields and notebook metadata keys added, removed or changed;
- cells whose id doesn't follow the 1.0 rule (sha256 of the source, -2, -3 for repeats);
- each run of cells that differs in type or source, old and new side by side;
- for cells at the same place, any other field that differs (metadata,
  attachments, outputs, execution count), except the outputs and execution
  count a code cell loses when it becomes markdown, if it had none.
Old and new cell ids are not compared with each other, since 0.8.0's are random.
"""
import difflib
import hashlib
import json
import sys
from pathlib import Path

import nbformat


def expected_ids(nb):
    seen = {}
    out = []
    for cell in nb.cells:
        base = hashlib.sha256(cell.source.encode("utf-8")).hexdigest()[:8]
        seen[base] = seen.get(base, 0) + 1
        out.append(base if seen[base] == 1 else "{}-{}".format(base, seen[base]))
    return out


def key(cell):
    return (cell.cell_type, cell.source)


def other_fields(old, new):
    """The fields besides id, type and source that differ, as (field, old, new)."""
    a = {k: v for k, v in old.items() if k not in ("id", "cell_type", "source")}
    b = {k: v for k, v in new.items() if k not in ("id", "cell_type", "source")}
    if old.cell_type == "code" and new.cell_type == "markdown":
        if a.get("outputs") == [] and "execution_count" in a and a["execution_count"] is None:
            del a["outputs"], a["execution_count"]
    return [(k, a.get(k), b.get(k)) for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]


def show(cells):
    return ["  [{}] {}".format(c.cell_type, line) for c in cells for line in (c.source.splitlines() or [""])]


def main(old_dir, new_dir):
    old_dir, new_dir = Path(old_dir), Path(new_dir)
    olds = {p.relative_to(old_dir).as_posix() for p in old_dir.rglob("*.ipynb")}
    news = {p.relative_to(new_dir).as_posix() for p in new_dir.rglob("*.ipynb")}
    for name in sorted(olds - news):
        print("ONLY IN OLD", name)
    for name in sorted(news - olds):
        print("ONLY IN NEW", name)
    changed = identical = 0
    for name in sorted(olds & news):
        if (old_dir / name).read_bytes() == (new_dir / name).read_bytes():
            identical += 1
            continue
        a = nbformat.read(old_dir / name, 4)
        b = nbformat.read(new_dir / name, 4)
        lines = []
        for k in sorted((set(a) | set(b)) - {"cells", "metadata"}):
            if a.get(k) != b.get(k):
                lines.append("TOP {}: {} -> {}".format(k, json.dumps(a.get(k)), json.dumps(b.get(k))))
        for k in sorted(set(a.metadata) | set(b.metadata)):
            va, vb = a.metadata.get(k), b.metadata.get(k)
            if va != vb:
                lines.append("META {}: {} -> {}".format(k, json.dumps(va), json.dumps(vb)))
        bad_ids = [i for i, (c, e) in enumerate(zip(b.cells, expected_ids(b))) if c.get("id") != e]
        if bad_ids:
            lines.append("IDS not by the rule at cells {}".format(bad_ids))
        sm = difflib.SequenceMatcher(a=[key(c) for c in a.cells], b=[key(c) for c in b.cells], autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if i2 - i1 == j2 - j1:
                for i, (ca, cb) in enumerate(zip(a.cells[i1:i2], b.cells[j1:j2])):
                    for field, va, vb in other_fields(ca, cb):
                        lines.append("FIELD cell {} {}: {} -> {}".format(j1 + i, field, json.dumps(va), json.dumps(vb)))
            if tag == "equal":
                continue
            lines.append("CHUNK {} old[{}:{}] new[{}:{}]".format(tag, i1, i2, j1, j2))
            if tag == "replace" and i2 - i1 == j2 - j1:
                # cell by cell: a type change, or the lines that differ
                for ca, cb in zip(a.cells[i1:i2], b.cells[j1:j2]):
                    if ca.cell_type != cb.cell_type:
                        lines.append("  TYPE {} -> {}".format(ca.cell_type, cb.cell_type))
                    if ca.source != cb.source:
                        diff = difflib.unified_diff(ca.source.splitlines(), cb.source.splitlines(),
                                                    lineterm="", n=0)
                        lines.extend("  " + l for l in diff if not l.startswith(("---", "+++", "@@")))
            else:
                lines.extend("- " + l for l in show(a.cells[i1:i2]))
                lines.extend("+ " + l for l in show(b.cells[j1:j2]))
        if lines:
            changed += 1
            print("#####", name)
            print("\n".join(lines))
    print("notebooks: {} in both, {} identical, {} differ".format(len(olds & news), identical, changed))


if __name__ == "__main__":
    main(*sys.argv[1:3])
