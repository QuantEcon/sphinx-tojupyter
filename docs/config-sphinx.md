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

(sphinx_setup)=
# Sphinx Setup

To initially setup a Sphinx project, please refer [here](https://www.sphinx-doc.org/en/master/usage/quickstart.html).

You can use the sphinx quickstart and update the project `conf.py` file to
include the jupyter extension and add the desired configuration settings
(see {doc}`Extension Configuration <config-extension>` section for details):

```python
extensions = ["sphinx_tojupyter"]
```

once the extension is installed you can then run:

```{code-block} bash
make jupyter
```

or `sphinx-build -b jupyter <source> <output>`, to write a notebook for each
document.

The {doc}`Extension Configuration <config-extension>` section includes details
on how to configure the extension in your `conf.py`.

