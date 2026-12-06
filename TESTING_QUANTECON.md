# Building a QuantEcon lecture series

The fixtures under `tests/` are small. To see what a version of this package
does to a real lecture series, build the series' notebooks with it and check
their links with `scripts/check_links.py`. The release tasks check
`continuous_time_mcs` and `lecture-python-intro`;
`research/2026-12-06-v0.8-lecture-build/` holds their results for 0.8.0 and the
exact packages used.

## Build the series as its CI does

A series builds with Jupyter Book, from its `lectures/` folder, as the series'
own CI workflow shows.

1. Clone the series, and note the commit.
2. Install the packages its `environment.yml` pins, then this checkout in place
   of its `sphinx-tojupyter` pin:

   ```bash
   pip install -e /path/to/sphinx-tojupyter
   ```

3. Copy the series' `lectures/` folder into an empty working folder and, in the
   copy's `_config.yml`, set `execute: execute_notebooks:` to `"off"`. Change
   nothing else.
4. From the working folder, build the notebooks and the HTML from the copy:

   ```bash
   jb build lectures --path-output ./ --builder=custom --custom-builder=jupyter
   jb build lectures --path-output ./ -n --keep-going
   ```

   The series' CI builds the HTML with `-nW`. Leave `-W` out here, because
   execution being off brings warnings of its own.

With execution off, the series' own code doesn't run. The notebooks would carry
no outputs either way, but execution decides which figures exist: a figure that
a code cell names in its metadata (`mystnb: figure: name:`) exists only once the
cell runs. Without it, a `{numref}` to such a figure is an undefined label,
written as text, and Sphinx warns about it. `tests/test_myst_lecture.py` checks
links to such figures with execution on.

## Check the links

```bash
python /path/to/sphinx-tojupyter/scripts/check_links.py _build/jupyter _build/html \
    --urlpath <the series' tojupyter_urlpath> --sources lectures
```

`--urlpath` is the `tojupyter_urlpath` that the series' `_config.yml` sets under
`sphinx: config:`, such as `https://intro.quantecon.org/`. The script reports:

- a link into the website that isn't `<urlpath><page path>.html`, with or
  without `#id`, for a page (and id) the HTML build has, or a file of the build;
- a `](#id)` link with no target in its notebook;
- a relative link to a notebook or file that doesn't exist, or to an id the
  notebook has no anchor for;
- a notebook that fails `nbformat.validate`;
- a `{code-cell}` block in the sources that isn't a code cell.

It prints one line for each problem and a count, and exits with status 1 if
there are any. Links to other sites aren't checked. `--json FILE` also writes
the problems as JSON.

To tell which problems a change brings, build again with a released version
(`pip install sphinx-tojupyter==0.8.0`) and the same HTML build, and compare.

## Keep the result

Results that a release or a task relies on go under
`research/YYYY-MM-DD-topic/`, or are attached to the pull request they support:
the script's output for each series, and the series' commit, the packages and
versions used, the commands, and the warnings the build gave.
