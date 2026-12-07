# Changelog

All notable changes to this project will be documented in this file.

## [1.0.1] - 2026-12-07

Two corrections to 1.0.0, with no option added or removed (#118): a page with no title no longer fails a `-W` build, and `myst_nb` can be listed after `sphinx_tojupyter`. Built with 1.0.1, `continuous_time_mcs` and `lecture-python-intro` write the same notebooks as with 1.0.0.

### Fixed
- **A page with no title builds without a warning** (#116). The `jupyter` builder reported its missing title as `Invalid jupyter kernels`, which failed a `-W` build. Its notebook has no `title` in its metadata, as before. A `tojupyter_kernels` entry with no `kernelspec` now warns `tojupyter_kernels has no kernelspec for the language '<name>'`, and its notebook still gets its `filename` and `title`
- **`myst_nb` can be listed after `sphinx_tojupyter`** (#117). With `sphinx_tojupyter` first in `extensions`, Sphinx stopped loading MyST-NB with `Config value 'nb_mime_priority_overrides' already present`, as sphinx-tojupyter registered MyST-NB's option when MyST-NB hadn't yet. It no longer registers it, and adds its entries for the `jupyter` builder to the project's whichever extension comes first

## [1.0.0] - 2026-12-06

sphinx-tojupyter builds Jupyter notebooks and nothing else (#86). The `jupyter` builder no longer executes notebooks, builds websites or writes PDFs, and a project that still sets an option for one of those gets a warning naming it, which says what to use instead. Two builds of the same sources write the same notebooks, and the notebooks' code cells, kernel metadata, admonitions and footnotes are fixed. A project upgrading from 0.6.0, as QuantEcon's lecture series pin, also gets 0.7.0's `tojupyter_images_embed` and 0.8.0's fixes to links and anchors. `docs/migration.md` says what to change.

### Changed
- **The modules moved** (#82), for code that imports them: `sphinx_tojupyter.builders.jupyter` is `sphinx_tojupyter.builder`, `writers.jupyter` is `writer`, `directive.jupyter` is `directive`, `writers.utils` is `utils`, and `writers.translate_all` and `writers.translate_code` are `translators.full` and `translators.code`. The extension is still loaded as `sphinx_tojupyter`
- **In a notebook that MyST-NB reads, the code cells are its `{code-cell}` blocks** (#84, #36, #22), whatever their language, and a `{code-block}` or fenced block is markdown code, whatever `tojupyter_lang_synonyms` says. That covers MyST text notebooks (pages with a `jupytext` header) and `.ipynb` files. Before, the language decided: a `{code-cell} ipython3` block was markdown unless `ipython3` was the default language or a synonym, and a fenced `python` block was a code cell when `python` was one. RST pages, and MyST pages without a `jupytext` header, keep that rule
- **Two builds of the same sources write the same bytes** (#84). Notebooks no longer record the build time in `metadata.date`, and each cell's id is the first 8 hex digits of the SHA-256 of its source, with `-2`, `-3`, … for repeats, in place of a random id. A cell keeps its id while its source stays the same. A numbered amsmath environment, such as `\begin{equation}` without `*`, gets no anchor (#85): myst-parser labels each one with a new random id on every build, which nothing can link to
- **Kernel metadata** (#84). A notebook's `kernelspec` is the one in its page's MyST front matter or `.ipynb` metadata, where there is one, and otherwise `tojupyter_kernels`' entry. Its `language` is the kernel's language: `python` for a Python kernel, also where the kernelspec says `python3`, as `tojupyter_kernels`' default does, or names no language. `language_info.name` is set from it
- **Every admonition is a blockquote led by its bold kind or title** (#84): `>**Warning**`, `>**See also**`, `>**Custom title**`. Only `note` was before, and only its first paragraph was in the blockquote; `warning`, `tip` and the other kinds lost their label, and a titled `admonition`'s title became a heading at the current section level. A code cell inside an admonition splits it into two blockquotes, the label in the first. sphinx-proof's `prf:proof` keeps its own rendering
- **PyPI metadata** (#85). The package is classed `Development Status :: 5 - Production/Stable`, and its description on PyPI is rendered as Markdown, so its links work

### Documentation
- **The documentation describes 1.0** (#83, #11). `docs/migration.md` lists each removed option and what replaces it, the one rename (`tojuyter_drop_html_raw` to `tojupyter_drop_raw_html`), and the notebook changes since 0.6. The options page names the options by their real `tojupyter_*` names, with their defaults. It showed sphinxcontrib-jupyter's `jupyter_*` names, which sphinx-tojupyter never read, and options it doesn't have. The coverage and exercise pages, for features sphinx-tojupyter doesn't have, are gone. `docs/config-example.md` is a worked configuration for a lecture series' download notebooks
- `setup.py` lists Python 3.11, 3.12 and 3.13
- `AGENTS.md` holds the instructions for agents and contributors, and `.github/copilot-instructions.md`, where GitHub Copilot reads instructions, points to it. `TESTING.md`, `TESTING_QUANTECON.md` and `tests/README.md` describe the current nox sessions and CI jobs, and how to build a QuantEcon lecture series and check its links (#83)

### Testing
- `tests/test_docs.py` checks that every `tojupyter_*` name in `docs/` and `README.md` is an option sphinx-tojupyter registers, that only the migration page names removed options, that it lists each one, and that no page names an option by its `jupyter_*` spelling. It also checks that, beside the removed and deprecated options, `setup()` registers exactly the seventeen options a project can set
- `nox -s docs` builds with `-W --keep-going`, so it reports every warning
- `tests/test_instructions.py` checks that `.github/copilot-instructions.md` is a one-line pointer to `AGENTS.md`, and that the repository paths, files and nox sessions that `AGENTS.md`, `TESTING.md`, `TESTING_QUANTECON.md` and `tests/README.md` name in backticks exist
- The reference comparison compares cell ids, except on a cell whose embedded data or hashed image name it already leaves out, and a second build of each fixture must write the same bytes (`tests/test_references.py`)
- `scripts/check_links.py` reads a notebook as Jupyter does (#85): it skips a link inside math, takes a heading's id without the backticks of its inline code, compares a `{code-cell}` block that has `:load:` with the file it names, and skips an empty block (`tests/test_anchor_check.py`). `research/2026-12-06-v1-lecture-builds/` and `research/2026-12-06-v1-lecture-python-myst/` have its results for three lecture series built with 1.0, and how their notebooks differ from 0.8.0's

### Removed
- **The `jupyter` builder no longer executes notebooks** (#81). Execute them with myst-nb (`nb_execution_mode`), nbconvert or Jupyter Book. `tojupyter_execute_notebooks` and `tojupyter_download_nb_execute` have no effect, and the `executed/` and `reports/` folders are no longer written. A project that still sets either option, in `conf.py` or with `-D` as jupyter-book passes a `_config.yml`, gets one warning naming it, which `suppress_warnings = ["tojupyter.removed_option"]` silences. `tojupyter_execute_nb`, `tojupyter_dependency_lists`, `tojupyter_threads_per_worker` and `tojupyter_number_workers` are removed too, and `dask` is no longer installed
- **The `jupyter` builder no longer builds websites** (#81, #1). Build them with Jupyter Book or Sphinx's `html` builder. `tojupyter_make_site`, `tojupyter_generate_html`, `tojupyter_html_template`, `tojupyter_theme`, `tojupyter_theme_path` and `tojupyter_nextprev_ignore` have no effect. The `html/` folder and the notebooks' `next_doc` and `prev_doc` metadata are no longer written
- **The `jupyter` builder writes one set of notebooks.** `tojupyter_download_nb`, which wrote a second set to `_downloads/`, has no effect. So do `tojupyter_download_nb_urlpath` and `tojupyter_download_nb_image_urlpath`: set the notebooks' links and images with `tojupyter_urlpath` and `tojupyter_image_urlpath`. Each of these options warns as removed, as above
- **PDF output goes** (#81, #2). The `jupyterpdf` builder is removed: convert notebooks with nbconvert, or build a PDF with Jupyter Book. `tojupyter_target_pdf`, `tojupyter_template_path`, `tojupyter_latex_template`, `tojupyter_latex_template_book`, `tojupyter_bib_file` and every `tojupyter_pdf_*` option warn as removed. `nbconvert` is no longer installed with the package
- **`SPHINX_VERSION` is no longer a config value** (#81). `setup()` registered it, but nothing read it. Sphinx ignores an unregistered name in `conf.py`, so a project that sets it builds as before

### Deprecated
- **`tojuyter_drop_html_raw` is now `tojupyter_drop_raw_html`** (#81). The old, misspelled name still works: it sets `tojupyter_drop_raw_html`, unless the project sets that too, and warns once with type `tojupyter.deprecated_option`

### Fixed
- **Raw LaTeX is left out** (#84). A `.. raw:: latex` or `{raw} latex` block, such as a `\newpage` for a PDF build, was written into the notebook as text. A raw block for both HTML and LaTeX is treated as HTML, which `tojupyter_drop_raw_html` decides
- **A MyST hard line break is `<br />`** (#85). MyST passes a line that ends in two spaces or a backslash on as raw HTML and raw LaTeX. The notebook got `\\`, LaTeX's line break, and a new paragraph; it now gets `<br />`, whatever `tojupyter_drop_raw_html` says
- **A project's own `nb_mime_priority_overrides` survives** (#84, #70). sphinx-tojupyter replaced it with its own entries for the `jupyter` builder, so with it loaded a project's overrides had no effect on any builder. It now puts its entries ahead of the project's, which MyST-NB applies later, so a project's entry for the `jupyter` builder wins too
- **Warnings go through Sphinx's logger** (#84), so `-W` fails a build that hits one and `-q` silences the progress messages. Failures to embed or copy a glued image were `print()`ed, and an unresolved glue reference and an invalid or unset `tojupyter_conversion_mode` stopped the build with a traceback, as they called methods Sphinx no longer has
- **Footnotes are markdown under `tojupyter_target_html`** (#84, #24). A footnote opened a raw `<p><a …>` HTML block there, so the markdown in it did not render: a link showed as `[text](url)`. It is now a markdown paragraph, an anchor and a bold label as without the option. Its label still links back to where the footnote is cited, and the reference in the text, `<sup>[[1]](#id)</sup>`, is a markdown link too. Citations were already markdown

## [0.8.0] - 2026-12-06

Fixes to notebook links and anchors for QuantEcon lecture series, with no option added or removed (#80).

### Fixed
- **Internal links are worked out from the target's page path** (#78, #31). The `jupyter` builder joins the current page's folder to the link and normalises it, instead of editing the URI as text:
  - With `tojupyter_target_html` and a `tojupyter_urlpath`, a link from a page in a subfolder reaches its page: from `sub/ergodicity`, `<urlpath>intro.html#intro-thm`, not `<urlpath>../intro.html#intro-thm`, and from `sub/kolmogorov.fwd`, `<urlpath>sub/ergodicity.html#stationary`, not `<urlpath>ergodicity.html#stationary`. Citations on another page too
  - A `tojupyter_urlpath` without a trailing slash gets one: `https://example.org/lectures` and `intro` give `https://example.org/lectures/intro.html`, where 0.7.0 gave `https://example.org/lecturesintro.html`
  - A page whose name holds a dot (`kolmogorov.fwd`) gets its `.html` or `.ipynb` suffix
  - A link to a target on the same page is `#id` in every configuration. With `tojupyter_target_html` it was `<urlpath>#id`
  - With relative links (`tojupyter_target_html = False`), a link to a section that no label anchors, such as a toctree entry, goes to its notebook: `[No Execute](code_blocks.ipynb)`, not `code_blocks.ipynb#no-execute`. Links to `genindex`, `py-modindex` and `search` become plain text, since no such notebooks exist. With `tojupyter_target_html` they stay links to the website's pages
  - `tojupyter_target_html` without a `tojupyter_urlpath` still gives relative `.html` links
- **Anchors for proof, exercise and admonition blocks** (#79, #32, #60). Each sphinx-proof directive, each sphinx-exercise exercise and solution, and each admonition with a `:name:` gets an `<a id='…'></a>` for each of its ids, at the end of the cell before it, so `{prf:ref}`, `{ref}` and `{numref}` links to it land. Unlabelled blocks get anchors for their automatic ids. `prf:proof` blocks have no ids and get none
- **Anchors for figures, tables and code blocks** given a `:name:`, glued figures included, so `{numref}` and `{ref}` links to them land (#79, #92). A figure named in a code cell's metadata (`mystnb: figure: name:`) gets its anchor before the cell, since download notebooks carry no outputs. An id gets one anchor per notebook, so a block labelled with `(label)=` has just its label's anchor
- A labelled equation inside a list keeps its anchor
- `{numref}` links, and sphinx-exercise's `{ref}` to an exercise without a title, are links. They were plain text
- Spaces at either end of a link's text go outside the link. A solution's title reads `Solution to [Exercise 1](#ex-a)`, not `Solution to[ Exercise 1](#ex-a)`, and an image link whose text ended in a blank line is no longer broken across lines
- An exercise on a page outside the toctree, which has no number, is titled `Exercise`. The build stopped with `UnboundLocalError`. An exercise's number now goes before its subtitle: `## Exercise 1 (Counting)`, not `##  (Counting)Exercise 1`

### Changed
- `nbdime` is no longer installed with the package. It moves to the `test` and `dev` extras; only the tests use it

### Testing
- CI compares each fixture's notebooks with reference notebooks in its `ipynb/` folder, ignoring cell ids, metadata, outputs and the bytes of embedded data (`tests/test_references.py`, #77). `nox -s update-references [-- fixture …]` rewrites the references whose content changed. It replaces `tests/check_diffs.py`, which nothing ran, and `tests/project` is gone
- Every fixture builds with `-W` on every matrix entry. Sphinx pins are `~=X.Y.0`, and Sphinx 9.2 joins the matrix on Python 3.13
- `tests/myst_lecture`, a lecture-like fixture with pages in a subfolder, and `tests/anchor_check.py`, which checks every link and anchor in a fixture's notebooks against its HTML build (`tests/test_myst_lecture.py`). A test with notebook execution on covers figures named in cell metadata and glued figures
- `scripts/check_links.py` runs that check on a lecture series' notebooks and HTML build (#80). It runs from a checkout of this repository and isn't part of the package. `research/2026-12-06-v0.8-lecture-build/` has its results for `continuous_time_mcs` and `lecture-python-intro`

## [0.7.0] - 2026-12-06

### Added
- **`tojupyter_images_embed`**: carry local `image` and `figure` files in the generated notebooks, so downloaded notebooks don't depend on the site's file layout (#71). Set `tojupyter_images_embed` to:
  - `"data-uri"`: every embedded image inline as a data URI; glued figures stay data URIs. Works in every notebook viewer, Google Colab included
  - `"attachment"`: PNG, JPEG, GIF, WebP and BMP images, and glued figures, as nbformat cell attachments referenced as `attachment:<name>`, in the style of the `images: attachment` form of QuantEcon's mystmd fork; SVG stays a data URI, since JupyterLab doesn't render SVG attachments. Google Colab doesn't render attachments
  - unset (`None`, the default; `False` and `""` too): images keep their URLs, as before. Any other value, `True` included, warns and is treated as unset. Changing the setting re-reads every document
  - In both modes: alt text is the image's `:alt:`, else its figure's caption, else its file name, on one line (a glued figure without a caption uses its figure's `:name:`, else "figure"); `name.*` images embed the file Sphinx found; remote images, and glued figures under `tojupyter_glue_urlpath`, keep their URLs; a file that can't be read, or of a type that can't be embedded, falls back to its URL with a `tojupyter.images_embed` warning; `jupyterpdf` is unaffected
  - Tests in `tests/test_images_embed.py` with the projects `tests/images_embed/` and `tests/images_embed_glue/`

### Changed
- The first build after upgrading from 0.6.0 re-reads every document once, for every builder of a project that loads the extension: the environment saved by 0.6.0 doesn't have the new `tojupyter_images_embed` setting, so Sphinx starts a fresh one
- The `tests` and `tests-full` nox sessions run the pytest tests (`tests/test_exit_status.py`, `tests/test_images_embed.py`), so CI runs them on Linux, macOS and Windows

### Fixed
- **Exit status of the `jupyter` builder** (#69): `finish()` no longer calls `exit()`, which ended the process with 0 before Sphinx could apply `-W --keep-going`, so a build that warned under those flags passed. A failed notebook execution now sets Sphinx's status code instead, and Sphinx reports the build's status as for any other builder. Builds that print warnings under `-W --keep-going`, or under `-W` alone on Sphinx 8.1 and later, now fail, as they were meant to
  - Tests in `tests/test_exit_status.py`

## [0.6.0] - 2025-11-18

### Added
- **sphinx-proof Support**: Full support for sphinx-proof directives in generated notebooks
  - All 15 directive types: theorem, axiom, lemma, definition, remark, conjecture, corollary, algorithm, criterion, example, property, observation, proposition, assumption, notation, proof
  - Automatic numbering from Sphinx's numfig system
  - Support for titled and untitled directives
  - Support for `:nonumber:` option
  - Clean markdown formatting with bold headers
  - Cross-reference handling
  - Added visitor/depart methods for all sphinx-proof node types
  - Helper methods: `_get_proof_node_number()`, `_format_proof_title()`, `_remove_title_node()`
  - Comprehensive test suite in `tests/sphinx_proof/`
  - Works with existing QuantEcon lecture repositories

### Changed
- **Testing Infrastructure**: Complete overhaul to use nox for automated testing
  - Matrix testing: Python 3.11, 3.12, 3.13 × Sphinx 7.4, 8.2
  - Full test suite with all optional dependencies
  - Specific test sessions for sphinx-proof and MyST-NB glue
  - Cross-platform testing (Ubuntu, macOS, Windows)
  - Added `noxfile.py` with 24 test sessions
  - Updated `.github/workflows/ci.yml` (formerly tests.yml) with consolidated CI/CD pipeline
  - Removed old conda-based workflow
  - Added comprehensive `TESTING.md` documentation
  
- **Python & Sphinx Requirements**: Updated minimum versions
  - Python: Now requires >=3.11 (dropped 3.9, 3.10)
  - Sphinx: Now requires >=7.0 (dropped 5.x, 6.x)
  - Updated `setup.py` with `python_requires` and `extras_require` for testing

- **Code Modernization**:
  - Replaced deprecated `distutils` with `shutil` equivalents
  - Updated to use `importlib.metadata` instead of `pkg_resources`
  - Removed Python 2 compatibility code
  - Fixed raw string literals for proper escaping

### Fixed
- **Documentation Build**: Fixed Sphinx 8.x compatibility issues
  - Set `language = 'en'` instead of None in `docs/conf.py`
  - Created missing `docs/_static/` directory
  - Fixed syntax errors and malformed links in documentation
  - Converted non-executable code blocks to plain code blocks
  - Fixed cross-reference warnings
  
- **Build Artifacts**: Cleaned up version control
  - Removed `docs/_build/` from git tracking (185 files)
  - Removed `tests/sphinx_proof/_build/` from git tracking (11 files)
  - Updated `.gitignore` to use `tests/**/_build/` pattern

- **Test Session Python Version**: Fixed `tests-full` nox session
  - Removed hardcoded Python 3.11 requirement
  - Now uses current Python from CI matrix

## [0.5.0] - 2025-11-18

### Added
- **LaTeX Macros Support**: Custom LaTeX commands now work in Jupyter notebooks
  - **Primary**: Uses standard `mathjax3_config` (single source of truth for HTML and notebooks)
  - **Fallback**: Supports `tojupyter_latex_macros` for raw LaTeX format
  - Automatically converts macro definitions to notebook format
  - Enables custom commands like `\ZZ`, `\RR`, `\NN` to render correctly
  - Supports macros with arguments (e.g., `\vec{x}`, `\norm{x}`)
  - Macros added as markdown cell at beginning of each notebook
  - Works seamlessly with existing Jupyter Book projects
  - Compatible with both dict format (`mathjax3_config`) and raw LaTeX (`tojupyter_latex_macros`)
  - Documentation in `docs/latex-macros.md`
  - Test suite in `tests/latex_macros/`
  - Fixes [Issue #58](https://github.com/QuantEcon/sphinx-tojupyter/issues/58)

## [0.4.0] - 2025-11-14

### Added
- **MyST-NB Glue Support**: Full support for MyST-NB's glue functionality
  - Text and number glue with format specifications (e.g., `{glue:text}`var:.2f``)
  - Figure glue for matplotlib plots (e.g., `{glue:figure}my_plot`)
  - **Base64 Image Embedding**: Glued figures are now embedded as base64 data URIs by default, creating truly standalone notebooks that are easy to distribute
  - **Configurable Image URLs**: Optional `tojupyter_glue_urlpath` and `tojupyter_glue_images_urlpath` settings to reference images from web URLs instead of embedding
  - **Automatic Image Copying**: When using URL paths, glued images are automatically copied to `_build/jupyter/glue/` for easy CDN deployment
  - Inline glue references within paragraphs
  - Graceful handling of cross-document glue references
  - Added `visit_inline()` and `depart_inline()` methods to `JupyterTranslator`
  - Added `visit_PendingGlueReference()` and `depart_PendingGlueReference()` methods
  - Added `_image_to_base64()` helper method for image embedding
  - Added `_copy_glued_image()` helper method for URL-based workflows
  - Comprehensive test suite in `tests/glue/`

### Changed
- None

### Fixed
- None

### Known Limitations
- Cross-document glue references (`{glue:text}`other_doc::key``) are not fully resolved by the jupyter builder (MyST-NB limitation)
