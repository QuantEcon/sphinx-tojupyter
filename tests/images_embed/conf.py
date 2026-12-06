# Test project for `tojupyter_images_embed` (tests/test_images_embed.py).
# The tests set the option with `-D tojupyter_images_embed=<mode>`
# ("data-uri" or "attachment"); unset, it is off.

project = "images-embed"
master_doc = "index"
extensions = ["sphinx_tojupyter"]
exclude_patterns = ["_build", "ipynb"]

tojupyter_static_file_path = ["_static"]
tojupyter_image_urlpath = "https://example.org/_static/"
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
