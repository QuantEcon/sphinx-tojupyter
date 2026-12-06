---
jupytext:
  text_representation:
    format_name: myst
kernelspec:
  display_name: Python 3
  name: python3
---

# Cross-Document Glue Test

This notebook tests MyST-NB cross-document glue references.

## Referencing Values from Another Document

We can reference values glued in `data_source.md`:

The shared value is: {glue:text}`data_source.md::shared_value:s`

The shared number is: {glue:text}`data_source.md::shared_number:.2f`

## Referencing Figures from Another Document

Here's the shared plot from the data source document:

```{glue} shared_plot
:doc: data_source.md
```

This figure was glued in data_source.md and referenced here.

## Summary

This test demonstrates cross-document glue references, which allow:

- Referencing glued text values from other documents
- Referencing glued figures from other documents
- Using format specifications with cross-document references
