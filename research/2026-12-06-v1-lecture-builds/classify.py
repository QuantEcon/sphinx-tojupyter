"""Sort each difference between two folders of notebooks into a kind.

    python classify.py OLD NEW

OLD is the notebooks built with 0.8.0, NEW those built with the 1.0
candidate. For each pair of notebooks it compares the metadata, the cell ids
and the cells, and sorts each difference into one of the kinds below, which
CHANGELOG.md's 1.0.0 entry describes. It prints a count and an example for
each kind, and every difference it can't sort, in full.
"""
import difflib
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import nbformat

FOOTNOTE = re.compile(r"<sup>|<a id='[^']*'></a>$|^\*\*\[\[|<p><a id=")


def expected_ids(nb):
    seen, out = {}, []
    for cell in nb.cells:
        base = hashlib.sha256(cell.source.encode("utf-8")).hexdigest()[:8]
        seen[base] = seen.get(base, 0) + 1
        out.append(base if seen[base] == 1 else "{}-{}".format(base, seen[base]))
    return out


def cell_kind(old, new):
    """The kind of difference between two cells at the same place, or None."""
    if old.cell_type != new.cell_type:
        if old.cell_type == "code" and new.cell_type == "markdown":
            fence = re.match(r"^```(\S*)\n(.*)\n```\n?$", new.source, re.S)
            if fence and fence.group(2) == old.source:
                return "code cell -> markdown fenced code ({})".format(fence.group(1))
        return None
    a, b = old.source.splitlines(), new.source.splitlines()
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    kinds = set()
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        olds, news = a[i1:i2], b[j1:j2]
        text = [l for l in olds + news if l.strip()]
        if len(olds) == len(news) and all(n == ">" + o or (o == "" and n == ">")
                                          for o, n in zip(olds, news)):
            kinds.add("admonition: later paragraphs inside the blockquote")
        elif not olds and not text and j2 < len(b) and b[j2].startswith(">**"):
            kinds.add("admonition: blank line between its anchor and the blockquote")
        elif text and all(FOOTNOTE.search(l) for l in text):
            kinds.add("footnote: markdown link and label")
        elif any(l.startswith(">**") for l in news) and not any(l.startswith(">**") for l in olds):
            kinds.add("admonition: bold label")
        else:
            return None
    return " + ".join(sorted(kinds)) if kinds else None


def main(old_dir, new_dir):
    old_dir, new_dir = Path(old_dir), Path(new_dir)
    counts, examples, unsorted = defaultdict(int), {}, []

    def note(kind, where):
        counts[kind] += 1
        examples.setdefault(kind, where)

    olds = {p.relative_to(old_dir).as_posix() for p in old_dir.rglob("*.ipynb")}
    news = {p.relative_to(new_dir).as_posix() for p in new_dir.rglob("*.ipynb")}
    for name in sorted(olds ^ news):
        unsorted.append("only in {}: {}".format("old" if name in olds else "new", name))
    for name in sorted(olds & news):
        pa, pb = old_dir / name, new_dir / name
        if pa.read_bytes() == pb.read_bytes():
            note("identical bytes (a notebook copied unchanged)", name)
            continue
        a, b = nbformat.read(pa, 4), nbformat.read(pb, 4)
        for k in sorted(set(a.metadata) | set(b.metadata)):
            va, vb = a.metadata.get(k), b.metadata.get(k)
            if va != vb:
                note("metadata {}: {} -> {}".format(k, json.dumps(va) if k != "date" else "<time>",
                                                     json.dumps(vb)), name)
        if [c.get("id") for c in b.cells] == expected_ids(b):
            note("cell ids: sha256 of the source", name)
        else:
            unsorted.append("{}: cell ids not by the rule".format(name))
        sm = difflib.SequenceMatcher(a=[(c.cell_type, c.source) for c in a.cells],
                                     b=[(c.cell_type, c.source) for c in b.cells], autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                continue
            pairs = list(zip(a.cells[i1:i2], b.cells[j1:j2])) if i2 - i1 == j2 - j1 else []
            kinds = [cell_kind(x, y) for x, y in pairs]
            if pairs and all(kinds):
                for i, kind in enumerate(kinds):
                    note(kind, "{} cell {}".format(name, j1 + i))
            else:
                lines = ["{}: {} old[{}:{}] new[{}:{}]".format(name, tag, i1, i2, j1, j2)]
                lines += ["  - [{}] {}".format(c.cell_type, l) for c in a.cells[i1:i2] for l in c.source.splitlines()]
                lines += ["  + [{}] {}".format(c.cell_type, l) for c in b.cells[j1:j2] for l in c.source.splitlines()]
                unsorted.append("\n".join(lines))
    print("{} notebooks in both".format(len(olds & news)))
    for kind in sorted(counts):
        print("{:5d}  {}   e.g. {}".format(counts[kind], kind, examples[kind]))
    print("unsorted: {}".format(len(unsorted)))
    for item in unsorted:
        print(item)


if __name__ == "__main__":
    main(*sys.argv[1:3])
