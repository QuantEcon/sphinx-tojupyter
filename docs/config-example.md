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

(config_example)=
# Example: download notebooks for a lecture series

This is the kind of configuration QuantEcon's lecture series use for the notebooks
that readers download from each lecture's page. The notebooks link to the
website's pages, and their images come from the website.

In `conf.py`:

```python
extensions = ["sphinx_tojupyter"]

tojupyter_static_file_path = ["source/_static", "_static"]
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
tojupyter_target_html = True
tojupyter_urlpath = "https://python-programming.quantecon.org/"
tojupyter_image_urlpath = "https://python-programming.quantecon.org/_static/"
tojupyter_lang_synonyms = ["ipython", "ipython3", "python"]
tojupyter_images_markdown = True
```

or, in a Jupyter Book `_config.yml`:

```yaml
sphinx:
  extra_extensions:
    - sphinx_tojupyter
  config:
    tojupyter_static_file_path: ["source/_static", "_static"]
    tojupyter_kernels:
      python3:
        kernelspec:
          display_name: "Python"
          language: python3
          name: python3
        file_extension: ".py"
    tojupyter_target_html: true
    tojupyter_urlpath: "https://python-programming.quantecon.org/"
    tojupyter_image_urlpath: "https://python-programming.quantecon.org/_static/"
    tojupyter_lang_synonyms: ["ipython", "ipython3", "python"]
    tojupyter_images_markdown: true
```

Then build the notebooks with the `jupyter` builder: `sphinx-build -b jupyter
source _build/jupyter`, or `jb build lectures --builder=custom
--custom-builder=jupyter` with Jupyter Book.

What each line does:

- `tojupyter_target_html` and `tojupyter_urlpath`: a link to another lecture
  goes to its page on the website, `https://python-programming.quantecon.org/<page>.html#<id>`,
  since a downloaded notebook has no other notebooks beside it.
- `tojupyter_static_file_path` and `tojupyter_image_urlpath`: an image in
  `_static/` is fetched from the website's `_static/`. Set
  `tojupyter_images_embed` instead to carry the images in the notebooks.
- `tojupyter_kernels`: the kernel the notebooks name. This is the default, and
  a page's own kernelspec, from its front matter, wins over it.
- `tojupyter_lang_synonyms`: in RST pages, `ipython`, `ipython3` and `python`
  blocks are code cells. In MyST notebooks, the `{code-cell}` blocks are.
- `tojupyter_images_markdown`: images as markdown, the default.

The options are described in
{doc}`Constructing Jupyter Notebooks <config-extension-notebooks>`.
