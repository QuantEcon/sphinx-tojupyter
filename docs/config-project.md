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

(config_project)=
# Managing Large Projects

A project may want notebooks in more than one form: notebooks that link to
each other, for working locally, and notebooks that link to the website, for
download from it. Each form can be its own build, with its options changed by
`-D` and its own output folder.

For example, with `tojupyter_target_html = True` and a `tojupyter_urlpath` in
`conf.py` for the download notebooks, a `Makefile` target can build the local
form:

```{code-block} make
BUILDLOCAL = _build/local

local:
	@$(SPHINXBUILD) -M jupyter "$(SOURCEDIR)" "$(BUILDLOCAL)" $(SPHINXOPTS) $(O) -D tojupyter_target_html=0
```

This keeps each build's own cache in its folder. See
{doc}`builders <builders>` for the builder.

sphinx-tojupyter doesn't execute notebooks or build websites. Build the
website with Sphinx's `html` builder or Jupyter Book, and execute notebooks
with MyST-NB, nbconvert or Jupyter Book: see {doc}`migration`.
