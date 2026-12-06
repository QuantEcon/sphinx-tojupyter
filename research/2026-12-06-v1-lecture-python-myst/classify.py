"""Sort each difference between two folders of notebooks into a kind.

    python classify.py OLD NEW

OLD is the notebooks built with 0.8.0, NEW those built with the 1.0
candidate. For each pair of notebooks it compares the top-level fields, the
metadata, the cell ids, and every field of every cell, and sorts each
difference into one of the kinds below, which CHANGELOG.md's 1.0.0 entry
describes. A kind is given only when the new text is exactly the old text
rewritten as that kind says, so changed prose, ids or link targets are left
unsorted. It prints a count and an example for each kind, and every
difference it can't sort, in full.

This is research/2026-12-06-v1-lecture-builds/classify.py with the kinds
lecture-python.myst needs added: a titled admonition, whose heading started a
cell in 0.8.0; MyST's hard line break; and the random id myst-parser gives a
numbered amsmath equation. A run of differing lines may also let go of blank
lines at its end where a blank line follows.
"""
import difflib
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import nbformat

# 0.8.0's footnote reference and footnote, and what 1.0 writes for each
FOOTNOTE_REF = (re.compile(r"<sup><a href=#([\w-]+) id=([\w-]+)>\[(\d+)\]</a></sup>"),
                r"<sup><a id='\2'></a>[[\3]](#\1)</sup>")
FOOTNOTE = (re.compile(r"^<p><a id=([\w-]+) href=#([\w-]+)><strong>\[(\d+)\]</strong></a>"),
            "<a id='\\1'></a>\n**[[\\3]](#\\2)**")
LABEL = re.compile(r"^>\*\*([^*]+)\*\*$")
HEADING = re.compile(r"^#{1,6} (.+)$")
# myst-parser labels each numbered amsmath environment with a random uuid4,
# so its anchor differs between any two builds, of any version
RANDOM_ANCHOR = re.compile(r"^<a id='equation-[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[0-9a-f]{4}-[0-9a-f]{12}'></a>$")
# 0.8.0's hard line break (MyST's raw LaTeX for it, then a paragraph break),
# and 1.0's
HARD_BREAK = ("\\\\\n\n\n", "<br />")
# the fields of a cell that the kinds below are about
SORTED_FIELDS = ("id", "cell_type", "source")


def expected_ids(nb):
    seen, out = {}, []
    for cell in nb.cells:
        base = hashlib.sha256(cell.source.encode("utf-8")).hexdigest()[:8]
        seen[base] = seen.get(base, 0) + 1
        out.append(base if seen[base] == 1 else "{}-{}".format(base, seen[base]))
    return out


def as_footnotes(lines):
    """The lines as 1.0 writes their footnotes and footnote references."""
    text = "\n".join(lines)
    text = FOOTNOTE_REF[0].sub(FOOTNOTE_REF[1], text)
    text = "\n".join(FOOTNOTE[0].sub(FOOTNOTE[1], line) for line in text.split("\n"))
    return text.split("\n") if lines else []


def quoted(lines):
    return [">" + line if line else ">" for line in lines]


def chunk_kind(olds, news, after):
    """The kind of one run of differing lines, or None. after: the next new line.

    Blank lines at the end of the old run may go where a blank line or the end
    of the cell follows, as at the end of a blockquote: they change nothing a
    reader sees.
    """
    kind = exact_chunk_kind(olds, news, after)
    if kind is None and olds and olds[-1] == "" and (after is None or after == ""):
        return exact_chunk_kind(olds[:-1], news, after) or chunk_kind(olds[:-1], news, after)
    return kind


def exact_chunk_kind(olds, news, after):
    """chunk_kind with no blank line let go."""
    if olds and len(olds) == len(news) and all(
            a == b or (RANDOM_ANCHOR.match(a) and RANDOM_ANCHOR.match(b)) for a, b in zip(olds, news)):
        return "equation anchor: a random id from myst-parser, new on every build"
    if olds and news == quoted(olds):
        return "admonition: later paragraphs inside the blockquote"
    if not olds and news and all(not l for l in news) and after is not None and LABEL.match(after):
        return "admonition: blank line between its anchor and the blockquote"
    if olds and as_footnotes(olds) == news and olds != news:
        return "footnote: markdown link and label"
    label = LABEL.match(news[0]) if news else None
    if olds and label and news[1:] == [">"] + quoted(olds):
        return "admonition: bold label >**{}**".format(label.group(1))
    return None


def cell_kind(old, new):
    """The kind of difference between the sources of two cells at the same place, or None."""
    if old.cell_type != new.cell_type:
        if old.cell_type == "code" and new.cell_type == "markdown":
            fence = re.match(r"^```(\S*)\n(.*)\n```\n?$", new.source, re.S)
            if fence and fence.group(2) == old.source:
                return "code cell -> markdown fenced code ({})".format(fence.group(1))
        return None
    kinds = set()
    source = old.source.replace(*HARD_BREAK)
    if source != old.source:
        kinds.add("hard line break: \\\\ and a new paragraph -> <br />")
    a, b = source.splitlines(), new.source.splitlines()
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        kind = chunk_kind(a[i1:i2], b[j1:j2], b[j2] if j2 < len(b) else None)
        if kind is None:
            return None
        kinds.add(kind)
    return " + ".join(sorted(kinds)) if kinds else None


def titled_tokens(cells, titles, quoted_side):
    """The cells as tokens, to compare a titled admonition before and after.

    In 0.8.0 a titled admonition's title is a heading, which starts a new
    cell; in 1.0 it is a bold label >**Title** that leads a blockquote, in the
    cell before. A heading (old side) or label (new side) whose text is in
    titles becomes ("label", text), and on the new side the blockquote that
    follows a label is unquoted. A code cell is one token, with its other
    fields. A run of blank lines is one ("blank",) token, and a cell break or
    blank line just before a label is dropped, as is a cell's trailing blank.
    Every other line and cell break must match.
    """
    out = []
    for cell in cells:
        if cell.cell_type != "markdown":
            extras = {k: v for k, v in cell.items() if k not in ("id", "source")}
            out.append(("code", cell.source, json.dumps(extras, sort_keys=True)))
            continue
        out.append(("cell", json.dumps({k: v for k, v in cell.items() if k not in SORTED_FIELDS},
                                       sort_keys=True)))
        in_quote = False
        for line in cell.source.split("\n"):
            heading, label = HEADING.match(line), LABEL.match(line)
            if not quoted_side and heading and heading.group(1) in titles:
                out.append(("label", heading.group(1)))
                continue
            if quoted_side and label and label.group(1) in titles:
                out.append(("label", label.group(1)))
                in_quote = True
                continue
            if in_quote and line.startswith(">"):
                line = line[1:]
            else:
                in_quote = False
            out.append(("line", line) if line else ("blank",))
    tokens = []
    for token in out:
        if token == ("blank",) and (not tokens or tokens[-1][0] in ("blank", "cell")):
            continue
        if token[0] in ("label", "cell", "code"):
            while tokens and tokens[-1] == ("blank",):
                tokens.pop()
        if token[0] == "label" and tokens and tokens[-1][0] == "cell":
            tokens.pop()
        tokens.append(token)
    while tokens and tokens[-1] == ("blank",):
        tokens.pop()
    return tokens


def titled_admonition_kind(olds, news):
    """The kind of a run of cells that differs only by titled admonitions, or None."""
    headings = {m.group(1) for c in olds for l in c.source.split("\n") for m in [HEADING.match(l)] if m}
    labels = {m.group(1) for c in news for l in c.source.split("\n") for m in [LABEL.match(l)] if m}
    titles = headings & labels
    if not titles:
        return None
    a, b = titled_tokens(olds, titles, False), titled_tokens(news, titles, True)
    kinds = {"admonition: titled, its heading a bold label >**Title** leading a blockquote"
             + ("" if len(olds) == len(news) else ", in the cell before")}
    # other differences in the same cells, each of a kind above
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        if any(t[0] not in ("line", "blank") for t in a[i1:i2] + b[j1:j2]):
            return None
        lines = [[t[1] if t[0] == "line" else "" for t in run] for run in (a[i1:i2], b[j1:j2])]
        after = b[j2] if j2 < len(b) else None
        after = None if after is None else (after[1] if after[0] == "line" else "")
        kind = chunk_kind(lines[0], lines[1], after)
        if kind is None:
            return None
        kinds.add(kind)
    return " + ".join(sorted(kinds))


def other_fields(old, new):
    """The fields besides id, type and source that differ, as (field, old, new).

    A code cell that became markdown loses its outputs and execution count,
    which is expected only when it had none, as here with execution off.
    """
    a = {k: v for k, v in old.items() if k not in SORTED_FIELDS}
    b = {k: v for k, v in new.items() if k not in SORTED_FIELDS}
    if old.cell_type == "code" and new.cell_type == "markdown":
        if a.get("outputs") == [] and "execution_count" in a and a["execution_count"] is None:
            del a["outputs"], a["execution_count"]
    return [(k, a.get(k), b.get(k)) for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]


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
        for k in sorted((set(a) | set(b)) - {"cells", "metadata"}):
            if a.get(k) != b.get(k):
                unsorted.append("{}: top-level {}: {} -> {}".format(name, k, a.get(k), b.get(k)))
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
            pairs = list(zip(a.cells[i1:i2], b.cells[j1:j2])) if i2 - i1 == j2 - j1 else []
            kinds = [None if tag == "equal" else cell_kind(x, y) for x, y in pairs]
            if tag != "equal" and not (pairs and all(kinds)):
                kind = titled_admonition_kind(a.cells[i1:i2], b.cells[j1:j2])
                if kind:
                    note(kind, "{} cells {}-{}".format(name, j1, j2 - 1))
                    continue
                lines = ["{}: {} old[{}:{}] new[{}:{}]".format(name, tag, i1, i2, j1, j2)]
                lines += ["  - [{}] {}".format(c.cell_type, l) for c in a.cells[i1:i2] for l in c.source.splitlines()]
                lines += ["  + [{}] {}".format(c.cell_type, l) for c in b.cells[j1:j2] for l in c.source.splitlines()]
                unsorted.append("\n".join(lines))
                continue
            for i, ((x, y), kind) in enumerate(zip(pairs, kinds)):
                where = "{} cell {}".format(name, j1 + i)
                if kind:
                    note(kind, where)
                for field, va, vb in other_fields(x, y):
                    unsorted.append("{}: {}: {} -> {}".format(where, field, json.dumps(va), json.dumps(vb)))
    print("{} notebooks in both".format(len(olds & news)))
    for kind in sorted(counts):
        print("{:5d}  {}   e.g. {}".format(counts[kind], kind, examples[kind]))
    print("unsorted: {}".format(len(unsorted)))
    for item in unsorted:
        print(item)


if __name__ == "__main__":
    main(*sys.argv[1:3])
