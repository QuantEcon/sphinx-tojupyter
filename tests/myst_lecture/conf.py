"""A lecture-like MyST project, modelled on ergodicity.md in QuantEcon/continuous_time_mcs.

Two pages sit at the root and two in sub/, one of them with a dot in its
name, and they link to each other's sections, equations, theorems,
exercises and citations. tests/test_myst_lecture.py builds it with the
jupyter builder under these settings, which are continuous_time_mcs's
(links to the website), and with `-D tojupyter_target_html=0` (relative
links between notebooks). It also builds HTML, to learn which pages and
anchors the website has.
"""
project = "myst-lecture"
author = "QuantEcon"
master_doc = "index"

extensions = [
    "myst_nb",
    "sphinx_proof",
    "sphinx_exercise",
    "sphinxcontrib.bibtex",
    "sphinx_tojupyter",
]
exclude_patterns = ["_build", "ipynb", "README.md"]

# Download notebooks carry no outputs, so nothing is executed
nb_execution_mode = "off"
myst_enable_extensions = ["amsmath", "colon_fence", "deflist", "dollarmath"]
bibtex_bibfiles = ["references.bib"]
bibtex_reference_style = "author_year"
numfig = True
proof_minimal_theme = True
exercise_style = "solution_follow_exercise"

# sphinx-tojupyter, as continuous_time_mcs sets it
tojupyter_target_html = True
tojupyter_urlpath = "https://example.org/lectures/"
tojupyter_lang_synonyms = ["ipython", "ipython3", "python"]
tojupyter_kernels = {
    "python3": {
        "kernelspec": {"display_name": "Python", "language": "python3", "name": "python3"},
        "file_extension": ".py",
    },
}
tojupyter_images_markdown = True
