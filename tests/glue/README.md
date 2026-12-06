# MyST-NB Glue Test Suite

Tests for MyST-NB glue functionality support in sphinx-tojupyter.

## Quick Start

```bash
# Install dependencies
pip install myst-nb matplotlib

# Run tests (base64 image embedding - default)
make jupyter

# Run tests (URL path with image copying)
make jupyter-urlpath

# Clean
make clean
```

## Test Files

- **test_glue_basic.md** - Text/number glue with formatting
- **test_glue_figures.md** - Matplotlib figure glue
- **test_glue_cross_doc.md** - Cross-document references
- **data_source.md** - Source data for cross-doc tests
- **index.md** - Test suite entry point

## Expected Results

✅ **Working:**
- Text glue: `{glue:text}\`my_var\``
- Formatted numbers: `{glue:text}\`pi:.2f\``
- Figure glue: `{glue:figure}my_plot`
- Inline references within paragraphs

⚠️ **Known Limitation:**
- A figure glued from another document (`{glue}` with `:doc:`) is written as a link to a PNG file that the build neither copies nor embeds, so the notebook does not show it. Text glued from another document works.

## Verification

`ipynb/` holds the reference notebooks that `tests/test_references.py` compares a
build with; `nox -s update-references -- glue` rewrites them.

### Base64 Embedding (Default)
```bash
make jupyter
grep "Hello World" _build/jupyter/test_glue_basic.ipynb  # Should find glued text
grep "data:image/png;base64" _build/jupyter/test_glue_figures.ipynb  # Should find base64 images
```

### URL Path with Image Copying
```bash
make jupyter-urlpath
ls _build/jupyter_urltest/glue/*.png  # Should see copied images
grep "https://example.com/glue/" _build/jupyter_urltest/test_glue_figures.ipynb  # Should find URLs
```

## Implementation

See `sphinx_tojupyter/writers/translate_all.py`:
- `visit_inline()` / `depart_inline()` - Handle glued text
- `visit_PendingGlueReference()` / `depart_PendingGlueReference()` - Handle cross-doc refs

## See Also

- [MyST-NB Glue Docs](https://myst-nb.readthedocs.io/en/latest/render/glue.html)
- [Project CHANGELOG](../../CHANGELOG.md)
- [Main README](../../README.md)
