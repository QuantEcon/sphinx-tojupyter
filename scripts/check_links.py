"""Check a lecture series' notebooks against its HTML build.

    python scripts/check_links.py NOTEBOOKS HTML --urlpath URL [--sources DIR] [--json FILE]

NOTEBOOKS is the folder the jupyter builder wrote (for a jupyter-book series,
``_build/jupyter``), HTML the folder of the series' HTML build
(``_build/html``) and URL the series' ``tojupyter_urlpath``. It runs the anchor
check in tests/anchor_check.py (the one tests/test_myst_lecture.py runs on its
fixtures), which reports:

- a link that starts with URL but isn't ``<URL><page path>.html#id`` for a page
  and id the HTML build has, or a file of the build (``_static/...``);
- a ``](#id)`` link with no target in its notebook;
- a relative link to a notebook or file that doesn't exist, or to an id the
  notebook has no anchor for;
- a notebook that fails ``nbformat.validate``;
- with ``--sources``, the folder of the MyST sources, a ``{code-cell}`` block
  that isn't a code cell.

It prints one line per problem and a count, writes the problems as JSON with
``--json``, and exits with status 1 if there are any. Links to other sites are
not checked.
"""
import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tests"))

import anchor_check  # noqa: E402


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("notebooks", type=Path, help="the folder the jupyter builder wrote")
    parser.add_argument("html", type=Path, help="the folder of the series' HTML build")
    parser.add_argument("--urlpath", required=True, help="the series' tojupyter_urlpath")
    parser.add_argument("--sources", type=Path,
                        help="the folder of the MyST sources, to check {code-cell} blocks")
    parser.add_argument("--json", type=Path, help="write the problems to this file as JSON")
    args = parser.parse_args(argv)

    for folder in (args.notebooks, args.html):
        if not folder.is_dir():
            parser.error("{} is not a folder".format(folder))
    notebooks = anchor_check.read_notebooks(args.notebooks)
    problems = anchor_check.check(args.notebooks, urlpath=args.urlpath, html=args.html,
                                  sources=args.sources)
    links = sum(len(anchor_check.links(nb)) for nb in notebooks.values())

    for problem in problems:
        print(problem)
    print("{} notebooks, {} links, {} problems".format(len(notebooks), links, len(problems)))
    if args.json:
        args.json.write_text(json.dumps([asdict(p) for p in problems], indent=1) + "\n",
                             encoding="utf-8")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
