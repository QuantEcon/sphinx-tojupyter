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

```{contents} Options
---
depth: 1
local: 
---
```

## jupyter_conversion_mode

Specifies which writer to use when constructing notebooks.













|Option|Description|
|:------------------------------------------------:|:------------------------------------------------:|
|"all" (|**|default|**|)|compile complete notebooks which include |`|markdown cells|`| and |`|code blocks|`|
|"code"|compile notebooks that only contain the |`|code blocks|`|.|

`conf.py` usage:

```python
jupyter_conversion_mode = "all"
```

## jupyter_static_file_path

Specify path to _static folder.

`conf.py` usage:

```python
jupyter_static_file_path = ["source/_static"]
```

## jupyter_header_block

Add a header block to every generated notebook by specifying an RST file

`conf.py` usage:

```python
jupyter_header_block = ["source/welcome.rst"]
```

## jupyter_default_lang

Specify default language for collection of RST files

`conf.py` usage:

```python
jupyter_default_lang = "python3"
```

## jupyter_lang_synonyms

Specify any language synonyms.

This will be used when parsing code blocks. For example, python and ipython
have slightly different highlighting directives but contain code that can both be executed on
the same kernel

This option, and `jupyter_default_lang`, decide which blocks are code cells
in RST pages and in MyST pages that are not notebooks. In a notebook that
MyST-NB reads, the code cells are its `{code-cell}` blocks, whatever their
language: see [MyST-NB Integration](myst-nb.md).

`conf.py` usage:

```python
jupyter_lang_synonyms = ["pycon", "ipython"]
```

## jupyter_kernels

Specify kernel information for the jupyter notebook metadata.

This is used by jupyter to connect the correct language kernel and is **required** in `conf.py`.

`conf.py` usage:

```python
jupyter_kernels = {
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

The notebook's `kernelspec` is the page's own, where it has one: a MyST
notebook's front matter or a `.ipynb` file's metadata. Otherwise it is this
option's entry for the page's language. Its `language` is the kernel's
language, `python` for a Python kernel even where the kernelspec says
`python3`, and the notebook's `language_info.name` is set from it.

```{todo}
## Todo

See Issue [196](https://github.com/QuantEcon/sphinx-tojupyter/issues/196%29)

```

## jupyter_write_metadata

write time and date information at the top of each notebook as notebook metadata

```{note}
This option is slated to be deprecated
```

## jupyter_options

An dict-type object that is used by dask to control execution

```{todo}
## Todo

This option needs to be reviewed

```

## jupyter_drop_solutions

Drop `code-blocks` that include `:class: solution`







|Values|
|:--------------------------------------------------------------------------------------------------:|
|False (|**|default|**|)|
|True|

```{todo}
## Todo

This option needs to be reviewed

```

## jupyter_drop_tests

Drop `code-blocks` that include ``:class: test`







|Values|
|:--------------------------------------------------------------------------------------------------:|
|False (|**|default|**|)|
|True|

```{todo}
## Todo

This option needs to be reviewed

```

## jupyter_ignore_no_execute:







|Values|
|:--------------------------------------------------------------------------------------------------:|
|False (|**|default|**|)|
|True|

When constructing notebooks this option can be enabled to ignore :class: no-execute
for code-blocks. This is useful for html writer for pages that are meant to fail
but shouldn't be included in coverage tests.

`conf.py` usage:

```python
jupyter_ignore_no_execute = True
```

## jupyter_ignore_skip_test

When constructing notebooks this option can be enabled to ignore :class: skip-test
for code-blocks.







|Values|
|:--------------------------------------------------------------------------------------------------:|
|False (|**|default|**|)|
|True|

`conf.py` usage:

```python
jupyter_ignore_skip_test = True
```

## jupyter_allow_html_only

Enable this option to allow `.. only:: html` pass through to the notebooks.







|Values|
|:--------------------------------------------------------------------------------------------------:|
|False (|**|default|**|)|
|True|

`conf.py` usage:

```python
jupyter_allow_html_only = True
```

## jupyter_target_html

Enable this option to generate notebooks that favour the inclusion of `html`
in notebooks to support more advanced features.







|Values|
|:--------------------------------------------------------------------------------------------------:|
|False (|**|default|**|)|
|True|

Supported Features:

1. html based table support
1. image inclusion as `html` figures
1. a link from each footnote back to where it is cited

`conf.py` usage:

```python
jupyter_target_html = True
```

## jupyter_images_markdown

Force the inclusion of images as native markdown







|Values|
|:--------------------------------------------------------------------------------------------------:|
|False (|**|default|**|)|
|True|

```{note}
when this option is enabled the :scale: option is not supported
in RST.
```

`conf.py` usage:

```python
jupyter_images_markdown = True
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
reStructuredText or a `{raw} html` directive in MyST.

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

## jupyter_dependencies

Specify file or directory level dependencies

`conf.py` usage:

```python
jupyter_dependencies = {
    <dir> : ['file1', 'file2'],
    {<dir>}/<file.rst> : ['file1']
}
```

this allows you to specify a companion data file for
a given `RST` document and it will get copied through sphinx
to the `_build` folder.

