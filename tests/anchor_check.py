"""Check the links, anchors and code cells of a folder of built notebooks.

``check(notebooks, urlpath=None, html=None, sources=None)`` returns every
problem it finds, as `Problem` records. It checks that:

- every in-notebook link ``](#id)`` has a target in the same notebook: an
  ``<a id='id'>`` anchor or, for a link from a ``{contents}`` block (whose id is
  its own text with spaces as hyphens), a heading whose text with spaces as
  hyphens is ``id``, which is the anchor Jupyter gives a heading;
- every relative link names a notebook that exists, or another file in the
  folder, and a link ``page.ipynb#id`` names a notebook with an ``<a id='id'>``
  anchor (a heading's anchor counts only for a heading-style id, as above);
  with `html`, a relative ``page.html#id`` link names a page and id of that
  HTML build, as ``tojupyter_target_html`` writes with no ``tojupyter_urlpath``;
- every link that starts with `urlpath` is ``<urlpath><page path>.html`` or
  ``<urlpath><page path>.html#id`` for a page, and an id in it, that the HTML
  build in `html` produces, or names a file of that build (``_static/...``);
- every notebook passes ``nbformat.validate``;
- with `sources`, the folder of the MyST sources, the code of every
  ``{code-cell}`` block is the source of a code cell in its page's notebook.

A link inside math (``$...$`` or ``$$...$$``) is not a link, as Jupyter
renders math first, so it is not checked.

Links to other sites are not checked. tests/test_myst_lecture.py runs the
check on tests/myst_lecture and tests/sphinx_proof; scripts that check a real
lecture series against its website can import it too.
"""
import posixpath
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote

import nbformat


@dataclass(frozen=True)
class Problem:
    notebook: str   # the notebook's path in the folder, with '/'
    text: str       # the link's text, or "" for a problem that is not a link
    target: str     # the link's target, or what is missing
    reason: str

    def __str__(self):
        if self.text or self.target:
            return "{}: [{}]({}): {}".format(self.notebook, self.text, self.target, self.reason)
        return "{}: {}".format(self.notebook, self.reason)


# [text](target), not ![alt](image); the text may hold one level of brackets
# and the target one level of parentheses
LINK = re.compile(r"(?<!!)\[((?:[^\[\]]|\[[^\[\]]*\])*)\]\(([^()\s]*(?:\([^()\s]*\)[^()\s]*)*)\)")
ANCHOR = re.compile(r"""<a\s+(?:id|name)\s*=\s*['"]([^'"]+)['"]""")
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$", re.MULTILINE)
HTML_ID = re.compile(r"""\bid\s*=\s*["']([^"']+)["']""")
CODE_CELL = re.compile(r"^(`{3,}|~{3,})\s*\{code-cell\}")
# math as Jupyter finds it: $...$ or $$...$$, where \$ is a dollar sign, not
# a delimiter, and a blank line ends the search for the closing delimiter
MATH = re.compile(r"(?<!\\)(\$\$?)(?:\\.|(?!\n[ \t]*\n)[^\\$])+?\1", re.S)
OPTION = re.compile(r"^:?(\w[\w-]*):\s*(.*)$")


def read_notebooks(folder):
    """The notebooks under `folder`, by their path relative to it, written with '/'."""
    folder = Path(folder)
    return {path.relative_to(folder).as_posix(): nbformat.read(str(path), as_version=4)
            for path in sorted(folder.rglob("*.ipynb"))
            if ".doctrees" not in path.parts and "executed" not in path.parts}


def markdown(nb):
    return "\n".join(cell.source for cell in nb.cells if cell.cell_type == "markdown")


def links(nb):
    """The (text, target) of every markdown link in a notebook, in order.

    A link that starts inside math is left out; a link's text or target may
    hold math.
    """
    text = markdown(nb)
    spans = [match.span() for match in MATH.finditer(text)]
    return [match.groups() for match in LINK.finditer(text)
            if not any(start < match.start() < end for start, end in spans)]


def heading_id(text):
    """The anchor Jupyter gives a heading or a {contents} entry.

    Spaces become hyphens, and the backticks of inline code go, as Jupyter
    takes the id from the heading's rendered text.
    """
    return re.sub(r"\s+", "-", text.replace("`", "").strip())


def anchors(nb):
    """The ids of a notebook's ``<a id=...>`` anchors."""
    return set(ANCHOR.findall(markdown(nb)))


def heading_anchors(nb):
    return {heading_id(text) for text in HEADING.findall(markdown(nb))}


def html_pages(folder):
    """The pages of an HTML build, by path without '.html', with the ids in each."""
    folder = Path(folder)
    return {path.relative_to(folder).as_posix()[:-len(".html")]:
            set(HTML_ID.findall(path.read_text(encoding="utf-8")))
            for path in folder.rglob("*.html")}


def code_cell_blocks(text, folder=None):
    """The code of each ``{code-cell}`` block in a MyST source, without its options.

    A block with a ``load`` option holds the file it names, read from `folder`,
    the source's folder; without `folder` it is left out. A block with no code
    is left out, as there is nothing in it to lose.
    """
    blocks, lines, i = [], text.splitlines(), 0
    while i < len(lines):
        opening = CODE_CELL.match(lines[i])
        i += 1
        if not opening:
            continue
        fence, body = opening.group(1), []
        while i < len(lines) and not (lines[i].startswith(fence[0] * len(fence))
                                      and lines[i].strip(fence[0]) == ""):
            body.append(lines[i])
            i += 1
        i += 1
        # options: a `---` YAML block or `:key: value` lines at the top
        options = []
        if body and body[0].strip() == "---":
            end = next((k for k in range(1, len(body)) if body[k].strip() == "---"), 0)
            options, body = body[1:end], body[end + 1:]
        while body and re.match(r"^:\w[\w-]*:", body[0]):
            options.append(body.pop(0))
        load = [m.group(2).strip() for m in map(OPTION.match, options) if m and m.group(1) == "load"]
        if load and folder is None:
            continue
        code = (Path(folder) / load[0]).read_text(encoding="utf-8") if load else "\n".join(body)
        if code.strip():
            blocks.append(code.strip())
    return blocks


def _in_notebook(name, nb, text, ident):
    if ident in anchors(nb):
        return None
    if ident == heading_id(text):
        # a {contents} entry, which targets the heading with its text
        if ident in heading_anchors(nb):
            return None
        return "no heading with this text"
    return "no anchor with this id"


def _check_link(name, text, target, nbs, folder, urlpath, pages, html):
    target_unquoted = unquote(target)
    if target.startswith("#"):
        reason = _in_notebook(name, nbs[name], text, target_unquoted[1:])
        return reason and "in-notebook link: " + reason
    if urlpath and target.startswith(urlpath):
        if pages is None:
            return None
        path, _, ident = target_unquoted[len(urlpath):].partition("#")
        if not path.endswith(".html"):
            if html and path and (Path(html) / path).is_file():
                return None if not ident else "website link: a file has no anchors"
            return "website link: not <urlpath><page path>.html"
        page = path[:-len(".html")]
        if page not in pages:
            return "website link: the website has no page {}.html".format(page)
        if ident and ident not in pages[page]:
            return "website link: {}.html has no id {}".format(page, ident)
        return None
    if re.match(r"^[a-zA-Z][\w+.-]*:", target):
        return None  # another site, or mailto:
    path, _, ident = target_unquoted.partition("#")
    resolved = posixpath.normpath(posixpath.join(posixpath.dirname(name), path))
    if resolved in nbs:
        if not ident:
            return None
        reason = _in_notebook(resolved, nbs[resolved], text, ident)
        return reason and "relative link: {} has {}".format(resolved, reason)
    if path.endswith(".html") and pages is not None:
        # tojupyter_target_html with no urlpath: a relative link to a website page
        page = resolved[:-len(".html")]
        if page not in pages:
            return "relative link: the website has no page {}".format(resolved)
        if ident and ident not in pages[page]:
            return "relative link: {} has no id {}".format(resolved, ident)
        return None
    if not path.endswith(".ipynb") and (Path(folder) / resolved).is_file():
        return None if not ident else "relative link: a file has no anchors"
    if path.endswith(".ipynb"):
        return "relative link: no notebook {}".format(resolved)
    return "relative link: names no notebook or file"


def check(notebooks, urlpath=None, html=None, sources=None):
    """Every problem in the notebooks under the folder `notebooks` (see the module docstring)."""
    nbs = read_notebooks(notebooks)
    pages = html_pages(html) if html else None
    problems = []
    for name, nb in nbs.items():
        try:
            nbformat.validate(nb)
        except nbformat.ValidationError as error:
            problems.append(Problem(name, "", "", "invalid notebook: {}".format(error.message)))
        for text, target in links(nb):
            reason = _check_link(name, text, target, nbs, notebooks, urlpath, pages, html)
            if reason:
                problems.append(Problem(name, text, target, reason))
    if sources:
        for name, nb in nbs.items():
            source = Path(sources) / (name[:-len(".ipynb")] + ".md")
            if not source.exists():
                continue
            code = {cell.source.strip() for cell in nb.cells if cell.cell_type == "code"}
            for block in code_cell_blocks(source.read_text(encoding="utf-8"), source.parent):
                if block not in code:
                    problems.append(Problem(name, "", block.splitlines()[0] if block else "",
                                            "a {code-cell} block is not a code cell"))
    return problems
