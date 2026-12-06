# Test project for `tojupyter_images_embed` with MyST-NB glued figures
# (tests/test_images_embed.py). fig.ipynb holds a stored glue output and
# execution is off, so no kernel is needed.

project = "images-embed-glue"
master_doc = "index"
extensions = ["myst_nb", "sphinx_tojupyter"]
exclude_patterns = ["_build", "ipynb"]
nb_execution_mode = "off"

tojupyter_images_markdown = True
tojupyter_kernels = {
    "python3": {
        "kernelspec": {
            "display_name": "Python",
            "language": "python3",
            "name": "python3",
        },
        "file_extension": ".py",
    },
}
tojupyter_default_lang = "python3"
