import yaml

try:
    yaml.warnings({'YAMLLoadWarning': False})  # not all versions of YAML support this
except AttributeError:
    pass

from .builders.jupyter import JupyterBuilder
from .builders.jupyterpdf import JupyterPDFBuilder
from .directive.jupyter import jupyter_node
from .directive.jupyter import Jupyter as JupyterDirective
from .directive.jupyter import JupyterDependency

try:
    from importlib.metadata import version as get_version
except ImportError:
    from importlib_metadata import version as get_version

try:
    VERSION = get_version('sphinx-tojupyter')
except Exception:
    VERSION = 'unknown'

from typing import Any

import sphinx
from sphinx.util import logging
SPHINX_VERSION = sphinx.version_info

logger = logging.getLogger(__name__)

# Values of tojupyter_images_embed; unset (None) keeps images as URLs.
IMAGES_EMBED_MODES = ("data-uri", "attachment")

JUPYTER_KERNELS = {
    "python3": {
        "kernelspec": {
            "display_name": "Python",
            "language": "python3",
            "name": "python3"
            },
        "file_extension": ".py",
    },
}

NB_RENDER_PRIORITY = [
  ["jupyter", "application/vnd.jupyter.widget-view+json", 10],
  ["jupyter", "application/javascript", 20],
  ["jupyter", "text/html", 30],
  ["jupyter", "image/svg+xml", 40],
  ["jupyter", "image/png", 50],
  ["jupyter", "image/jpeg", 60],
  ["jupyter", "text/markdown", 70],
  ["jupyter", "text/latex", 80],
  ["jupyter", "text/plain", 90],
  ["jupyterpdf", "application/pdf", 10],
  ["jupyterpdf", "image/png", 20],  
  ["jupyterpdf", "image/jpeg", 30],  
  ["jupyterpdf", "text/latex", 40],  
  ["jupyterpdf", "text/markdown", 50],  
  ["jupyterpdf", "text/plain", 60],  
]

def _noop(*args, **kwargs):
    pass


class _Removed:
    """The default of a removed option, so that a project which still sets it can be told.

    Sphinx calls a callable default to get an unset option's value, which is
    this object again, and passes a -D override through as given, where it
    would refuse one for an option whose default is of an unknown type.
    """

    def __call__(self, config):
        return self

    def __bool__(self):
        return False

    def __repr__(self):
        return "<removed>"


REMOVED = _Removed()

NO_EXECUTION = ("sphinx-tojupyter no longer executes notebooks. Execute them with "
                "myst-nb (nb_execution_mode), nbconvert or Jupyter Book")

NO_WEBSITE = ("sphinx-tojupyter no longer builds websites. Build them with "
              "Jupyter Book or Sphinx's html builder")
ONE_NOTEBOOK_SET = ("sphinx-tojupyter writes one set of notebooks. Set its links and "
                    "images with tojupyter_urlpath and tojupyter_image_urlpath")

# Options that are still registered, so that setting one draws this
# package's warning rather than Sphinx's "unknown config value", but no
# longer do anything: {name: what replaces it}
REMOVED_OPTIONS = {
    "tojupyter_execute_notebooks": NO_EXECUTION,
    "tojupyter_download_nb_execute": NO_EXECUTION,
    "tojupyter_make_site": NO_WEBSITE,
    "tojupyter_generate_html": NO_WEBSITE,
    "tojupyter_html_template": NO_WEBSITE,
    "tojupyter_theme": NO_WEBSITE,
    "tojupyter_theme_path": NO_WEBSITE,
    "tojupyter_nextprev_ignore": NO_WEBSITE,
    "tojupyter_download_nb": ONE_NOTEBOOK_SET,
    "tojupyter_download_nb_urlpath": "use tojupyter_urlpath",
    "tojupyter_download_nb_image_urlpath": "use tojupyter_image_urlpath",
}


def _warn_removed_options(app, config):
    """Warn once for each removed option a project sets, in conf.py or with -D."""
    for name, instead in REMOVED_OPTIONS.items():
        if config[name] is not REMOVED:
            logger.warning(
                "[sphinx-tojupyter] %s has been removed and has no effect: %s",
                name, instead, type="tojupyter", subtype="removed_option")


def _check_images_embed(app, config):
    """Normalise tojupyter_images_embed: None (off), "data-uri" or "attachment"."""
    value = config.tojupyter_images_embed
    if value in (None, False, ""):
        config.tojupyter_images_embed = None
    elif value not in IMAGES_EMBED_MODES:
        logger.warning(
            "[sphinx-tojupyter] tojupyter_images_embed must be %s, not %r; "
            "images keep their URLs",
            " or ".join(repr(m) for m in IMAGES_EMBED_MODES), value,
            type="tojupyter", subtype="config")
        config.tojupyter_images_embed = None

def setup(app):
    execute_nb_obj = {
        "no-text": True,
        "timeout": 600,
        "text_reports": True,
    }

    #Add Sphinx Version to ENV Configuration
    app.add_config_value('SPHINX_VERSION', SPHINX_VERSION, 'env')

    # Jupyter Builder and Options
    app.add_builder(JupyterPDFBuilder)
    app.add_builder(JupyterBuilder)
    app.add_config_value("tojupyter_kernels", JUPYTER_KERNELS, "jupyter")
    app.add_config_value("tojupyter_conversion_mode", "all", "jupyter")
    app.add_config_value("tojupyter_static_file_path", [], "jupyter")
    app.add_config_value("tojupyter_default_lang", "python3", "jupyter")
    app.add_config_value("tojupyter_lang_synonyms", [], "jupyter")
    app.add_config_value("tojupyter_drop_solutions", True, "jupyter")
    app.add_config_value("tojupyter_drop_tests", True, "jupyter")
    app.add_config_value("tojupyter_execute_nb", execute_nb_obj, "jupyter")
    app.add_config_value("tojupyter_dependency_lists", {}, "jupyter")
    app.add_config_value("tojupyter_threads_per_worker", 1, "jupyter")
    app.add_config_value("tojupyter_number_workers", 1, "jupyter")
    app.add_config_value("tojupyter_target_pdf", False, "jupyter")
    app.add_config_value("tojupyter_template_path", "templates", "jupyter")
    app.add_config_value("tojupyter_dependencies", None, "jupyter")
    app.add_config_value("tojupyter_target_html", False, "jupyter")
    app.add_config_value("tojupyter_images_markdown", True, "jupyter")
    app.add_config_value("tojupyter_urlpath", None, "jupyter")
    app.add_config_value("tojupyter_image_urlpath", None, "jupyter")
    app.add_config_value("tojupyter_glue_urlpath", None, "jupyter")
    app.add_config_value("tojupyter_glue_images_urlpath", None, "jupyter")  # Alternative name for clarity
    app.add_config_value("tojupyter_images_embed", None, "env")  # "data-uri" or "attachment": carry image files in the notebooks
    app.add_config_value("tojupyter_latex_macros", None, "jupyter")  # LaTeX macros for MathJax
    app.add_config_value("tojuyter_drop_html_raw", True, "jupyter")

    for name in REMOVED_OPTIONS:
        app.add_config_value(name, REMOVED, "", types=Any)

    # Jupyter pdf options
    app.add_config_value("tojupyter_latex_template", None, "jupyter")
    app.add_config_value("tojupyter_latex_template_book", None, "jupyter")
    app.add_config_value("tojupyter_pdf_logo", None, "jupyter")
    app.add_config_value("tojupyter_bib_file", None, "jupyter")
    app.add_config_value("tojupyter_pdf_author", None, "jupyter")
    app.add_config_value("tojupyter_pdf_showcontentdepth", 2, "jupyter")
    app.add_config_value("tojupyter_pdf_urlpath", None, "jupyter")
    app.add_config_value("tojupyter_pdf_excludepatterns", [], "jupyter")
    app.add_config_value("tojupyter_pdf_book", False, "jupyter")
    app.add_config_value("tojupyter_pdf_book_index", None, "jupyter")
    app.add_config_value("tojupyter_pdf_book_title", None, "jupyter")
    app.add_config_value("tojupyter_pdf_book_name", None, "jupyter")

    # Jupyter Directives
    app.add_node(jupyter_node, html=(_noop, _noop), latex=(_noop, _noop))
    app.add_directive("jupyter", JupyterDirective)
    app.add_directive("jupyter-dependency", JupyterDependency)

    app.connect("config-inited", _check_images_embed)
    app.connect("config-inited", _warn_removed_options)

    #Add config to support myst_nb
    if "nb_mime_priority_overrides" in app.config:
        app.config["nb_mime_priority_overrides"] = NB_RENDER_PRIORITY
    else:
        app.add_config_value("nb_mime_priority_overrides", NB_RENDER_PRIORITY, "env")

    return {
        "version": VERSION,
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
