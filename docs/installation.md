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

(installation)=
# Installation

To install the extension:

```{code-block} bash
pip install sphinx-tojupyter
```

to upgrade your current installation to the latest version:

```{code-block} bash
pip install --upgrade sphinx-tojupyter
```

```{todo}
# Todo

Add installation to distribute via conda-forge.
See Issue [#160](https://github.com/QuantEcon/sphinx-tojupyter/issues/160).

```

You can refer to the [release notes](https://github.com/QuantEcon/sphinx-tojupyter/releases)
for information on each release.

## Alternative

Another way to get the **latest** version is to install it from a copy of the
[repository](https://github.com/QuantEcon/sphinx-tojupyter):

```{code-block} bash
git clone https://github.com/QuantEcon/sphinx-tojupyter
cd sphinx-tojupyter
pip install .
```

sphinx-tojupyter needs Python 3.11 or later and Sphinx 7 or later.

## Developers

For developers it can be useful to install in editable mode, with the test
tools:

```{code-block} bash
pip install -e ".[dev]"
```

The code in your copy of the repository is then the code that runs. The
tests run with `nox`: see `TESTING.md` in the repository.
