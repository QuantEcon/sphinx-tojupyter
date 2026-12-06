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

(directives)=
# Directives

The following directives are provided by this extension. Builders other than
`jupyter` ignore them.

```{contents}
---
depth: 1
local:
---
```

## jupyter

Controls how the text around it is split into cells.

```{code-block} rst
.. jupyter::
    :cell-break:
```

|Option|Effect|
|:----|:----|
|`:cell-break:`|start a new markdown cell here|
|`:slide: enable`|give the notebook's cells slideshow metadata, from here on|
|`:slide-type: TYPE`|the slide type of the cells that follow: `slide`, `subslide`, `fragment`, `skip` or `notes`. A `fragment` starts a new cell|

See the [examples](examples.md) for the jupyter directive and slides.

## jupyter-dependency

Copies a file into the output folder, such as a data file that the
document's notebook reads. The path is relative to the source folder.

```{code-block} rst
.. jupyter-dependency:: data/table.csv
```

The file is copied to the top of the output folder, under its own name, so
`data/table.csv` becomes `table.csv` there. The
`tojupyter_dependencies` option copies files for a whole folder: see
{doc}`Constructing Jupyter Notebooks <config-extension-notebooks>`.
