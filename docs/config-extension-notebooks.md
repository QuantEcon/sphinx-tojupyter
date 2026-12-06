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

(config_extension_notebooks)=
# Constructing Jupyter Notebooks

These options, set in `conf.py` or in a Jupyter Book `_config.yml` under
`sphinx: config:`, decide what goes into the notebooks the `jupyter` builder
writes. {doc}`migration` lists the options that are removed in 1.0.

```{contents} Options
---
depth: 1
local:
---
```

## tojupyter_conversion_mode

Which writer builds the notebooks.

|Value|Notebooks|
|:----|:----|
|`"all"` (**default**)|markdown cells for the text and code cells for the code|
|`"code"`|the code cells only|

`conf.py` usage:

```python
tojupyter_conversion_mode = "all"
```

## tojupyter_kernels

The kernel each notebook names in its metadata, by the language of its page.

`conf.py` usage:

```python
tojupyter_kernels = {
    "python3": {
        "kernelspec": {
            "display_name": "Python",
            "language": "python3",
            "name": "python3"
            },
        "file_extension": ".py",
    },
}
```

This is the default, so a Python project need not set it.

The notebook's `kernelspec` is the page's own, where it has one: a MyST
notebook's front matter or a `.ipynb` file's metadata. Otherwise it is this
option's entry for the page's language. Its `language` is the kernel's
language, `python` for a Python kernel even where the kernelspec says
`python3`, and the notebook's `language_info.name` is set from it.

## tojupyter_default_lang

The language of the pages, a key of `tojupyter_kernels`. The default is
`"python3"`.

`conf.py` usage:

```python
tojupyter_default_lang = "python3"
```

## tojupyter_lang_synonyms

Other languages whose blocks are code for the default language's kernel. For
example, `python` and `ipython` are highlighted differently, but run on the
same kernel. The default is `[]`.

This option, and `tojupyter_default_lang`, decide which blocks are code cells
in RST pages and in MyST pages that are not notebooks: a block is a code cell
when its language is one of these, and markdown code otherwise. In a notebook
that MyST-NB reads, the code cells are its `{code-cell}` blocks, whatever
their language: see [MyST-NB Integration](myst-nb.md).

`conf.py` usage:

```python
tojupyter_lang_synonyms = ["pycon", "ipython"]
```

## tojupyter_target_html

Make links to other documents point to the website's pages instead of to
notebooks. The default is `False`.

- With `tojupyter_urlpath` set, a link from any page reaches
  `<tojupyter_urlpath><page path>.html#id`.
- Without it, links are relative `.html` links.
- With the option off, links are relative `.ipynb` links to the other
  notebooks.

A link to a target on the same page is `#id` either way. With the option on, a
footnote's label also links back to where it is cited.

`conf.py` usage:

```python
tojupyter_target_html = True
tojupyter_urlpath = "https://python-programming.quantecon.org/"
```

## tojupyter_urlpath

The address of the website that `tojupyter_target_html` links to, such as
`"https://python-programming.quantecon.org/"`. A trailing slash is added if it
is missing. The default is `None`.

## tojupyter_static_file_path

Folders, relative to the folder of `conf.py`, whose files are copied to
`_static/` in the output. The default is `[]`.

`conf.py` usage:

```python
tojupyter_static_file_path = ["source/_static", "_static"]
```

## tojupyter_image_urlpath

The address images are fetched from. An image whose path is in one of the
`tojupyter_static_file_path` folders gets that folder replaced by this
address. The default is `None`, for relative paths.

`conf.py` usage:

```python
tojupyter_image_urlpath = "https://python-programming.quantecon.org/_static/"
```

## tojupyter_images_markdown

Write images as markdown, `![path](path)`, rather than as HTML `<img>` tags.
The default is `True`.

```{note}
In markdown, an image's `:scale:`, `:height:` and `:width:` are not kept.
```

`conf.py` usage:

```python
tojupyter_images_markdown = False
```

## tojupyter_images_embed

Carry each local `image` and `figure` file in the notebook itself, so that
a downloaded notebook shows its images without fetching them from the site.

|Values|
|:--------------------------------------------------------------------------------------------------:|
|None (|**|default|**|): images keep their URLs|
|"data-uri"|
|"attachment"|

- `"data-uri"` embeds each image inline, as `![alt](data:image/png;base64,...)`
  (or `<img src="data:...">` when `tojupyter_images_markdown` is off). Every
  notebook viewer shows these, Google Colab included. Glued figures (MyST-NB)
  stay data URIs, as they are by default.
- `"attachment"` makes PNG, JPEG, GIF, WebP and BMP images attachments of the
  markdown cell that shows them (nbformat's `attachments` field), referenced as
  `![alt](attachment:<name>)`, and glued figures the same. SVG images stay
  inline as data URIs, because JupyterLab doesn't render SVG attachments.
  JupyterLab, Notebook 7, nbconvert and VS Code show attachments; **Google
  Colab doesn't** (googlecolab/colabtools#3836), so use `"data-uri"` for
  notebooks that open in Colab. An attachment is named after the image's file;
  two different files with the same name in one cell become `plot.png` and
  `plot_1.png`, and a file repeated in a cell is attached once. This follows
  the naming of QuantEcon's mystmd fork with `images: attachment`, though not
  byte for byte: the fork attaches a repeat again under a new name and keeps
  characters outside `A-Z a-z 0-9 . _ -` that this replaces with `_`.

In both modes:

- The alt text of an embedded image is its `:alt:`, else the caption of the
  figure it's in, else its file name, on one line, in the markdown and the
  `<img>` form alike. A glued figure without a caption uses its figure's
  `:name:`, else "figure", rather than its hashed file name.
- An image written as `name.*` embeds the file Sphinx found for it,
  preferring PNG, then JPEG, GIF, WebP, BMP and SVG.
- Remote images (any URI with `://`, as Sphinx decides it) keep their URL, and
  so do glued figures when `tojupyter_glue_urlpath` (or its other name,
  `tojupyter_glue_images_urlpath`) is set.
- If an image file can't be found or read, or isn't one of the types above
  (a TIFF or a PDF, say, or a `name.*` image whose files are all of other
  types), the builder warns and keeps the image's URL as it would with the
  option off. The warning's type is
  `tojupyter.images_embed`, so it can be silenced with
  `suppress_warnings = ["tojupyter.images_embed"]`. (A missing file also
  gets Sphinx's own `image.not_readable` warning, except a missing `name.*`
  image, about which Sphinx says nothing under the jupyter builder.)
- `tojupyter_image_urlpath` no longer applies to embedded images.

Unset, `None`, `False` and `""` (and `false`, `no`, `off` or `null` in a Jupyter
Book `_config.yml`) all mean off. Any other value, `True` included, warns (type
`tojupyter.config`) and leaves images as URLs. Changing the setting re-reads
every document on the next build, so an incremental build doesn't keep
notebooks in the old form. Set it in `conf.py` or `_config.yml`, where every
builder sees it: given with `-D` to the notebook build alone, it makes each
switch between HTML and notebook builds that share a doctree folder re-read
every document.

`conf.py` usage:

```python
tojupyter_images_embed = "data-uri"
```

or, in a Jupyter Book `_config.yml`:

```yaml
sphinx:
  config:
    tojupyter_images_embed: data-uri
```

## tojupyter_drop_raw_html

Leave out `raw` blocks whose format is `html`, such as `.. raw:: html` in
reStructuredText or a `{raw} html` directive in MyST. A MyST hard line break,
a line that ends in two spaces or a backslash, is kept as `<br />` either way:
MyST passes it on as raw HTML, but it is markdown in the source.

|Values|
|:----:|
|True (**default**)|
|False|

`conf.py` usage:

```python
tojupyter_drop_raw_html = False
```

Its old, misspelled name `tojuyter_drop_html_raw` still works: it sets
`tojupyter_drop_raw_html`, unless that is set too, and warns once. The
warning's type is `tojupyter.deprecated_option`.

## tojupyter_drop_solutions

Leave out code blocks with `:class: solution`. The default is `True`.

`conf.py` usage:

```python
tojupyter_drop_solutions = False
```

## tojupyter_drop_tests

Leave out code blocks with `:class: test`. The default is `True`.

`conf.py` usage:

```python
tojupyter_drop_tests = False
```

## tojupyter_dependencies

Files to copy next to the notebooks, for a folder or for one document.

`conf.py` usage:

```python
tojupyter_dependencies = {
    "<dir>": ["file1", "file2"],
    "<dir>/<file.rst>": ["file1"],
}
```

A data file that a document reads, for example, is copied to the document's
folder in the output.

## tojupyter_glue_urlpath

Where glued figures are fetched from, instead of being carried in the notebook
as data URIs. Its other name is `tojupyter_glue_images_urlpath`. See
[MyST-NB Integration](myst-nb.md).

## tojupyter_latex_macros

LaTeX macros to define in each notebook, for MathJax. See
[LaTeX Macros Support](latex-macros.md).
