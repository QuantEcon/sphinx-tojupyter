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

(config_extension_pdf)=
# Converting Notebooks to PDF

```{contents} Options
---
depth: 1
local: 
---
```

## jupyter_latex_template

Provide path to latex nbconvert template file

`conf.py` usage:

```python
jupyter_latex_template = "theme/templates/latex.tpl"
```

## jupyter_pdf_logo

Add project logo to pdf document

`conf.py` usage:

```python
jupyter_pdf_logo = "theme/img/logo.png"
```

## jupyter_bib_file

Provide path to bibtex file for reference support

`conf.py` usage:

```python
jupyter_bib_file = "_static/references.bib"
```

## jupyter_pdf_author

Specify Author Field for PDF document

`conf.py` usage:

```python
jupyter_pdf_author = "QuantEcon Developers"
```

## jupyter_pdf_showcontentdepth

Specify which depth of the local contents directives to add to generated pdf files





|Values|
|:--------------------------------------------------------------------------------------------------:|
|2  (|**|Default|**|)|

```{note}
this shows second level contents by default as the pdf document adds the page
or document title to the top of the article format.
```

## jupyter_pdf_urlpath

Enable local links within the project to link a hosted located via a urlprefix and
link modification.

`conf.py` usage:

```python
jupyter_pdf_urlpath  = "https://lectures.quantecon.org/"
```

## jupyter_pdf_excludepatterns

Exclude certainly documents from getting compiled as pdf files.

`conf.py` usage:

```python
jupyter_pdf_excludepatterns = ["index", "404", "search"]
```

This can be useful for make site when pdf construction is part of
a broader project that supports html targets.

## jupyter_template_path

The folder, relative to the directory holding `conf.py`, that holds the LaTeX templates `jupyter_latex_template` and `jupyter_latex_template_book` name





|Value|
|:--------------------------------------------------------------------------------------------------:|
|"templates" (|**|default|**|)|

`conf.py` usage:

```python
jupyter_template_path = "templates"
```

## Executing notebooks for the PDF

The `jupyterpdf` builder executes the notebooks it converts. These options control that execution. The `jupyter` builder no longer executes notebooks: execute them with myst-nb (`nb_execution_mode`), nbconvert or Jupyter Book.

### jupyter_dependency_lists

Dependency of notebooks on other notebooks for execution can also
be added to the configuration file above in the form of a dictionary.
The key/value pairs will contain the names of the notebook files.

`conf.py` usage:

```python
# add your dependency lists here
jupyter_dependency_lists = {
   'python_advanced_features' : ['python_essentials','python_oop'],
   'discrete_dp' : ['dp_essentials'],
}
```

### jupyter_number_workers

Specify the number cores to use with dask





|Values|
|:--------------------------------------------------------------------------------------------------:|
|Integer (|**|default|**| = 1)|

`conf.py` usage:

> jupyter_number_workers = 4

### jupyter_threads_per_worker

Specify the number of threads per worker for dask





|Values|
|:--------------------------------------------------------------------------------------------------:|
|Integer (|**|default|**| = 1)|

`conf.py` usage:

> jupyter_threads_per_worker = 1
