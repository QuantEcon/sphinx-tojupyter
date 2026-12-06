"""Sort each difference between notebooks built with 0.6.0 and 0.8.0 into a kind.

    python classify060.py OLD NEW URLPATH

OLD is the notebooks built with 0.6.0, NEW those built with 0.8.0, and URLPATH
the series' tojupyter_urlpath. The kinds are those of CHANGELOG.md's 0.7.0
and 0.8.0 entries: 0.8.0 adds anchors, turns some plain text into links,
moves spaces at the ends of a link's text outside it, and changes link
targets. Cells are matched by their source with those changes undone, so a
cell whose text changed in any other way is left unsorted, as is a removed
anchor or link. A link target change is sorted by its shape, with the
urlpath, page and id replaced by <urlpath>, <page> and <id>. It prints a count
and an example for each kind, and every difference it can't sort, in full.
"""
import difflib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import nbformat

# an anchor line; one in a list item is indented
ANCHOR = re.compile(r"^ *<a id='([^']+)'></a>$")
# myst-parser labels each numbered amsmath environment with a random uuid4,
# so its anchor differs between any two builds, of any version
RANDOM_ID = re.compile(r"^equation-[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[0-9a-f]{4}-[0-9a-f]{12}$")
LINK = re.compile(r"(?<!!)\[((?:[^\[\]]|\[[^\[\]]*\])*)\]\(([^()\s]*(?:\([^()\s]*\)[^()\s]*)*)\)")
# 0.6.0's title for an exercise with a subtitle, and 0.8.0's
EXERCISE = (re.compile(r"^(#+)  \((.*)\)(Exercise [\d.]+)$", re.M), r"\1 \3 (\2)")


def anchor_targets(nb):
    """What each anchor in the notebook marks, by its id: the next line that is
    neither blank nor an anchor, in its cell or a later one."""
    lines = []
    for cell in nb.cells:
        lines += ["<code cell>"] if cell.cell_type == "code" else cell.source.split("\n")
    targets = {}
    for k, line in enumerate(lines):
        anchor = ANCHOR.match(line)
        if not anchor:
            continue
        after = next((l for l in lines[k + 1:] if l.strip() and not ANCHOR.match(l)), "")
        if re.match(r"^#+ Exercise", after):
            what = "an exercise"
        elif re.match(r"^#+ Solution", after):
            what = "a solution"
        elif re.match(r"^\*\*[A-Z][a-z]+ [\d.]+\*\*", after):
            what = "a sphinx-proof block"
        elif after.strip() == "$$":
            what = "an equation" + (" in a list" if line.startswith(" ") else "")
        elif after.startswith(">"):
            what = "an admonition"
        elif after == "<code cell>" or after.startswith(("![", "<img", "|", "```")):
            what = "a figure, table or code block"
        else:
            what = "something else: " + after[:40]
        targets[anchor.group(1)] = what
    return targets


def without_anchors(source):
    """The source without anchor lines, with each run of blank lines as one.

    0.6.0 ended a list item's line with two spaces where 0.8.0 puts an
    equation's anchor on the next line, so those spaces come back.
    """
    lines = []
    for line in source.split("\n"):
        if ANCHOR.match(line):
            if line.startswith(" ") and lines and not lines[-1].endswith("  "):
                lines[-1] += "  "
            continue
        if line == "" and lines and lines[-1] == "":
            continue
        lines.append(line)
    return "\n".join(lines).strip("\n")


def unwrapped(text):
    """The text with each link as its text, and the (start, end, text, target) of each."""
    out, links, last = [], [], 0
    for match in LINK.finditer(text):
        out.append(text[last:match.start()])
        start = sum(len(part) for part in out)
        out.append(match.group(1))
        links.append((start, start + len(match.group(1)), match.group(1), match.group(2)))
        last = match.end()
    out.append(text[last:])
    return "".join(out), links


def plain(cell, old):
    """The cell's source with 0.8.0's changes undone, to match cells by."""
    source = without_anchors(cell.source)
    if old:
        source = EXERCISE[0].sub(EXERCISE[1], source)
    return cell.cell_type, unwrapped(source)[0]


def shape(target, urlpath):
    target = target.replace(urlpath, "<urlpath>", 1) if target.startswith(urlpath) else target
    page, hash_, ident = target.partition("#")
    page = re.sub(r"^(<urlpath>(?:\.\./)*)[^#]+?(\.html|\.ipynb)$", r"\1<page>\2", page)
    return page + (hash_ and "#<id>")


def pair_kinds(old, new, urlpath, targets):
    """The kinds of difference between two cells with the same plain(), or None."""
    kinds = set()
    old_anchors = [ANCHOR.match(l).group(1) for l in old.source.split("\n") if ANCHOR.match(l)]
    new_anchors = [ANCHOR.match(l).group(1) for l in new.source.split("\n") if ANCHOR.match(l)]
    removed = set(old_anchors) - set(new_anchors)
    added = set(new_anchors) - set(old_anchors)
    random_added = {a for a in added if RANDOM_ID.match(a)}
    if removed:
        if not all(RANDOM_ID.match(a) for a in removed) or len(random_added) != len(removed):
            return None
        kinds.add("equation anchor: a random id from myst-parser, new on every build")
        added -= random_added
    for line in new.source.split("\n"):
        anchor = ANCHOR.match(line)
        if anchor and anchor.group(1) in added:
            kinds.add("anchor added for " + targets[anchor.group(1)])
    old_source = without_anchors(old.source)
    fixed = EXERCISE[0].sub(EXERCISE[1], old_source)
    if fixed != old_source:
        kinds.add("exercise title: number before subtitle")
    _, old_links = unwrapped(fixed)
    _, new_links = unwrapped(without_anchors(new.source))
    matched = set()
    for start, end, text, target in new_links:
        overlap = [l for l in old_links if l[0] < end and start < l[1]]
        if not overlap:
            kinds.add("link: plain text -> link to {}".format(shape(target, urlpath)))
            continue
        if len(overlap) > 1 or overlap[0][2].strip() != text.strip():
            return None
        matched.add(overlap[0])
        if overlap[0][2] != text:
            kinds.add("link: spaces at the ends of its text go outside it")
        if overlap[0][3] != target:
            kinds.add("link target: {} -> {}".format(shape(overlap[0][3], urlpath), shape(target, urlpath)))
    if set(old_links) - matched:
        return None
    if not kinds and without_anchors(old.source) != without_anchors(new.source):
        kinds.add("blank lines only")
    return kinds


def other_fields(old, new):
    a = {k: v for k, v in old.items() if k not in ("id", "source")}
    b = {k: v for k, v in new.items() if k not in ("id", "source")}
    return [(k, a.get(k), b.get(k)) for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]


def main(old_dir, new_dir, urlpath):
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
        for k in sorted((set(a) | set(b)) - {"cells", "metadata"}):
            if a.get(k) != b.get(k):
                unsorted.append("{}: top-level {}: {} -> {}".format(name, k, a.get(k), b.get(k)))
        for k in sorted(set(a.metadata) | set(b.metadata)):
            va, vb = a.metadata.get(k), b.metadata.get(k)
            if va != vb:
                if k == "date":
                    note("metadata date: build time in both", name)
                else:
                    unsorted.append("{}: metadata {}: {} -> {}".format(name, k, json.dumps(va), json.dumps(vb)))
        note("cell ids: random in both", name)
        targets = anchor_targets(b)
        sm = difflib.SequenceMatcher(a=[plain(c, True) for c in a.cells],
                                     b=[plain(c, False) for c in b.cells], autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "insert" and all(plain(c, False) == ("markdown", "") for c in b.cells[j1:j2]):
                for j in range(j1, j2):
                    for line in b.cells[j].source.split("\n"):
                        if ANCHOR.match(line):
                            note("anchor added for {}, in a cell of its own".format(
                                targets[ANCHOR.match(line).group(1)]), "{} cell {}".format(name, j))
                continue
            if tag != "equal":
                lines = ["{}: {} old[{}:{}] new[{}:{}]".format(name, tag, i1, i2, j1, j2)]
                lines += ["  - [{}] {}".format(c.cell_type, l) for c in a.cells[i1:i2] for l in c.source.splitlines()]
                lines += ["  + [{}] {}".format(c.cell_type, l) for c in b.cells[j1:j2] for l in c.source.splitlines()]
                unsorted.append("\n".join(lines))
                continue
            for i, (x, y) in enumerate(zip(a.cells[i1:i2], b.cells[j1:j2])):
                where = "{} cell {}".format(name, j1 + i)
                for field, va, vb in other_fields(x, y):
                    unsorted.append("{}: {}: {} -> {}".format(where, field, json.dumps(va), json.dumps(vb)))
                if x.source == y.source:
                    continue
                kinds = pair_kinds(x, y, urlpath, targets)
                if kinds is None:
                    unsorted.append("{}: cell differs\n  - {}\n  + {}".format(
                        where, x.source.replace("\n", "\n  - "), y.source.replace("\n", "\n  + ")))
                for kind in kinds or ():
                    note(kind, where)
    print("{} notebooks in both".format(len(olds & news)))
    for kind in sorted(counts):
        print("{:5d}  {}   e.g. {}".format(counts[kind], kind, examples[kind]))
    print("unsorted: {}".format(len(unsorted)))
    for item in unsorted:
        print(item)


if __name__ == "__main__":
    main(*sys.argv[1:4])
