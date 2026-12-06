---
jupytext:
  text_representation:
    extension: .md
    format_name: myst
kernelspec:
  display_name: Python 3
  language: python
  name: python3
---

(migration)=
# Upgrading to 1.0

sphinx-tojupyter 1.0 builds Jupyter notebooks from a Sphinx project, and
nothing else. The `jupyter` builder writes one notebook for each document,
without executing it. It no longer executes notebooks, builds websites or
writes PDFs: other tools do those.

| To | Use |
|:---|:---|
| execute notebooks | MyST-NB (`nb_execution_mode`), nbconvert or Jupyter Book |
| build a website | Jupyter Book, or Sphinx's `html` builder |
| write a PDF | nbconvert on the notebooks, or Jupyter Book |

This page is for projects on 0.6, 0.7 or 0.8. The
[changelog](https://github.com/QuantEcon/sphinx-tojupyter/blob/main/CHANGELOG.md)
has every change, 0.7.0's and 0.8.0's included.

## Options that are removed

A project that still sets one of these options, in `conf.py` or with `-D` (as
Jupyter Book passes a `_config.yml`), builds with one warning naming it, and
the option has no effect:

```text
WARNING: [sphinx-tojupyter] tojupyter_execute_notebooks has been removed and has no effect: sphinx-tojupyter no longer executes notebooks. Execute them with myst-nb (nb_execution_mode), nbconvert or Jupyter Book [tojupyter.removed_option]
```

Remove the option from your configuration, or silence the warnings with
`suppress_warnings = ["tojupyter.removed_option"]`.

| Option | What replaces it |
|:---|:---|
| `tojupyter_execute_notebooks` | MyST-NB, nbconvert or Jupyter Book execute notebooks |
| `tojupyter_download_nb_execute` | the same |
| `tojupyter_execute_nb` | the same |
| `tojupyter_dependency_lists` | the same |
| `tojupyter_threads_per_worker` | the same |
| `tojupyter_number_workers` | the same |
| `tojupyter_make_site` | Jupyter Book, or Sphinx's `html` builder, build websites |
| `tojupyter_generate_html` | the same |
| `tojupyter_html_template` | the same |
| `tojupyter_theme` | the same |
| `tojupyter_theme_path` | the same |
| `tojupyter_nextprev_ignore` | the same |
| `tojupyter_download_nb` | the one set of notebooks the builder writes |
| `tojupyter_download_nb_urlpath` | `tojupyter_urlpath` |
| `tojupyter_download_nb_image_urlpath` | `tojupyter_image_urlpath` |
| `tojupyter_target_pdf` | nbconvert, or Jupyter Book, write PDFs |
| `tojupyter_template_path` | the same |
| `tojupyter_latex_template` | the same |
| `tojupyter_latex_template_book` | the same |
| `tojupyter_bib_file` | the same |
| `tojupyter_pdf_logo` | the same |
| `tojupyter_pdf_author` | the same |
| `tojupyter_pdf_showcontentdepth` | the same |
| `tojupyter_pdf_urlpath` | the same |
| `tojupyter_pdf_excludepatterns` | the same |
| `tojupyter_pdf_book` | the same |
| `tojupyter_pdf_book_index` | the same |
| `tojupyter_pdf_book_title` | the same |
| `tojupyter_pdf_book_name` | the same |

The `jupyterpdf` builder is removed too, so `-b jupyterpdf` gets Sphinx's
error for a builder that doesn't exist. The `jupyter` builder no longer writes
the `executed/`, `reports/`, `html/` and `_downloads/` folders.

## Options that stay

Every other option keeps its name and meaning: see
{doc}`Constructing Jupyter Notebooks <config-extension-notebooks>`.
`tojupyter_target_html` among them still makes links to other documents point
to the website's pages, at `tojupyter_urlpath`, instead of to notebooks.

There is one rename. The misspelled `tojuyter_drop_html_raw` is now
`tojupyter_drop_raw_html`. The old name still works: it sets
`tojupyter_drop_raw_html`, unless that is set too, and warns once with type
`tojupyter.deprecated_option`.

There is no rename from `jupyter_*` to `tojupyter_*`. sphinx-tojupyter's
options have always been named `tojupyter_*`. The `jupyter_*` names that
earlier versions of this documentation showed are those of
sphinxcontrib-jupyter, the project sphinx-tojupyter came from, and
sphinx-tojupyter never read them. A `conf.py` that sets `jupyter_*` options
should set the `tojupyter_*` ones instead. Some options that page showed, such
as `jupyter_allow_html_only` and `jupyter_header_block`, have no counterpart in
any released version of sphinx-tojupyter.

## What changes in the notebooks

From 0.6 to 1.0, a project with the same sources gets notebooks that differ in
these ways. The changelog has the details.

- **Links and anchors** (0.8.0). Links between pages in different folders reach
  their page, and theorems, exercises, solutions, named admonitions, figures,
  tables and code blocks get anchors that `{ref}`, `{numref}` and `{prf:ref}`
  links land on.
- **Code cells** (1.0). In a MyST-NB notebook, a MyST page with a `jupytext`
  header or a `.ipynb` file, the code cells are its `{code-cell}` blocks,
  whatever their language. RST pages keep the rule by `tojupyter_default_lang`
  and `tojupyter_lang_synonyms`.
- **Reproducible notebooks** (1.0). Notebooks carry no build time, and a cell's
  id comes from its source, so two builds of the same sources write the same
  bytes and a notebook repository shows only real changes. A numbered amsmath
  environment gets no anchor, since myst-parser gives it a new random id on
  every build.
- **Kernel metadata** (1.0). A page's own kernelspec, from its front matter or
  `.ipynb` metadata, wins over `tojupyter_kernels`. A Python kernel's
  `language` is `python`, also where the kernelspec says `python3`, and
  `language_info.name` is set.
- **Admonitions and footnotes** (1.0). Each admonition is a blockquote led by
  its bold kind or title. Under `tojupyter_target_html`, footnotes are markdown,
  so the links and math in them render.
- **Raw LaTeX** (1.0), such as a `\newpage`, is left out. A MyST hard line
  break, a line that ends in two spaces or a backslash, is `<br />`, not `\\`
  and a new paragraph.

## For code that imports sphinx-tojupyter

The extension is still loaded as `sphinx_tojupyter`. Its modules moved in 1.0,
for code that imports them:

| 0.x | 1.0 |
|:---|:---|
| `sphinx_tojupyter.builders.jupyter` | `sphinx_tojupyter.builder` |
| `sphinx_tojupyter.writers.jupyter` | `sphinx_tojupyter.writer` |
| `sphinx_tojupyter.directive.jupyter` | `sphinx_tojupyter.directive` |
| `sphinx_tojupyter.writers.utils` | `sphinx_tojupyter.utils` |
| `sphinx_tojupyter.writers.translate_all` | `sphinx_tojupyter.translators.full` |
| `sphinx_tojupyter.writers.translate_code` | `sphinx_tojupyter.translators.code` |

sphinx-tojupyter 1.0 needs Python 3.11 or later and Sphinx 7 or later.
