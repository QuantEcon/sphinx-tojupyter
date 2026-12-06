import yaml

try:
    yaml.warnings({'YAMLLoadWarning': False})  # not all versions of YAML support this
except AttributeError:
    pass

from .builder import JupyterBuilder
from .directive import jupyter_node
from .directive import Jupyter as JupyterDirective
from .directive import JupyterDependency

try:
    from importlib.metadata import version as get_version
except ImportError:
    from importlib_metadata import version as get_version

try:
    VERSION = get_version('sphinx-tojupyter')
except Exception:
    VERSION = 'unknown'

from typing import Any

from sphinx.util import logging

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
NO_PDF = ("sphinx-tojupyter no longer writes PDFs. Convert notebooks with "
          "nbconvert, or build a PDF with Jupyter Book")
ONE_NOTEBOOK_SET = ("sphinx-tojupyter writes one set of notebooks. Set its links and "
                    "images with tojupyter_urlpath and tojupyter_image_urlpath")

# Options that are still registered, so that setting one draws this
# package's warning rather than Sphinx's "unknown config value", but no
# longer do anything: {name: what replaces it}
REMOVED_OPTIONS = {
    "tojupyter_execute_notebooks": NO_EXECUTION,
    "tojupyter_download_nb_execute": NO_EXECUTION,
    "tojupyter_execute_nb": NO_EXECUTION,
    "tojupyter_dependency_lists": NO_EXECUTION,
    "tojupyter_threads_per_worker": NO_EXECUTION,
    "tojupyter_number_workers": NO_EXECUTION,
    "tojupyter_make_site": NO_WEBSITE,
    "tojupyter_generate_html": NO_WEBSITE,
    "tojupyter_html_template": NO_WEBSITE,
    "tojupyter_theme": NO_WEBSITE,
    "tojupyter_theme_path": NO_WEBSITE,
    "tojupyter_nextprev_ignore": NO_WEBSITE,
    "tojupyter_download_nb": ONE_NOTEBOOK_SET,
    "tojupyter_download_nb_urlpath": "use tojupyter_urlpath",
    "tojupyter_download_nb_image_urlpath": "use tojupyter_image_urlpath",
    "tojupyter_target_pdf": NO_PDF,
    "tojupyter_template_path": NO_PDF,
    "tojupyter_latex_template": NO_PDF,
    "tojupyter_latex_template_book": NO_PDF,
    "tojupyter_bib_file": NO_PDF,
    "tojupyter_pdf_logo": NO_PDF,
    "tojupyter_pdf_author": NO_PDF,
    "tojupyter_pdf_showcontentdepth": NO_PDF,
    "tojupyter_pdf_urlpath": NO_PDF,
    "tojupyter_pdf_excludepatterns": NO_PDF,
    "tojupyter_pdf_book": NO_PDF,
    "tojupyter_pdf_book_index": NO_PDF,
    "tojupyter_pdf_book_title": NO_PDF,
    "tojupyter_pdf_book_name": NO_PDF,
}


# Old names that still work, each setting its new option unless the project
# sets the new one too: {old name: new name}
DEPRECATED_OPTIONS = {
    "tojuyter_drop_html_raw": "tojupyter_drop_raw_html",
}


def _as_bool(value):
    """A bool option's value, reading a -D string as Sphinx does."""
    if isinstance(value, str):
        return value not in {"0", ""}
    return bool(value)


def _drop_raw_html_default(config):
    """tojupyter_drop_raw_html when unset: its old name's value, else True."""
    old = config["tojuyter_drop_html_raw"]
    return True if old is REMOVED else _as_bool(old)


def _warn_removed_options(app, config):
    """Warn once for each removed or renamed option a project sets, in conf.py or with -D."""
    for name, instead in REMOVED_OPTIONS.items():
        if config[name] is not REMOVED:
            logger.warning(
                "[sphinx-tojupyter] %s has been removed and has no effect: %s",
                name, instead, type="tojupyter", subtype="removed_option")
    for old, new in DEPRECATED_OPTIONS.items():
        if config[old] is not REMOVED:
            logger.warning(
                "[sphinx-tojupyter] %s is deprecated: use %s, which it sets",
                old, new, type="tojupyter", subtype="deprecated_option")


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

def _add_mime_priority_overrides(app, config):
    """Put this extension's entries ahead of the project's own.

    MyST-NB applies the entries in order and a later one wins, so a project's
    entry for a builder and mime type wins over this extension's.
    """
    if "nb_mime_priority_overrides" not in config:
        return  # MyST-NB isn't loaded, so nothing reads the option
    project = list(config["nb_mime_priority_overrides"] or [])
    if project == NB_RENDER_PRIORITY:
        return
    config["nb_mime_priority_overrides"] = list(NB_RENDER_PRIORITY) + project


def setup(app):
    # Jupyter Builder and Options
    app.add_builder(JupyterBuilder)
    app.add_config_value("tojupyter_kernels", JUPYTER_KERNELS, "jupyter")
    app.add_config_value("tojupyter_conversion_mode", "all", "jupyter")
    app.add_config_value("tojupyter_static_file_path", [], "jupyter")
    app.add_config_value("tojupyter_default_lang", "python3", "jupyter")
    app.add_config_value("tojupyter_lang_synonyms", [], "jupyter")
    app.add_config_value("tojupyter_drop_solutions", True, "jupyter")
    app.add_config_value("tojupyter_drop_tests", True, "jupyter")
    app.add_config_value("tojupyter_dependencies", None, "jupyter")
    app.add_config_value("tojupyter_target_html", False, "jupyter")
    app.add_config_value("tojupyter_images_markdown", True, "jupyter")
    app.add_config_value("tojupyter_urlpath", None, "jupyter")
    app.add_config_value("tojupyter_image_urlpath", None, "jupyter")
    app.add_config_value("tojupyter_glue_urlpath", None, "jupyter")
    app.add_config_value("tojupyter_glue_images_urlpath", None, "jupyter")  # Alternative name for clarity
    app.add_config_value("tojupyter_images_embed", None, "env")  # "data-uri" or "attachment": carry image files in the notebooks
    app.add_config_value("tojupyter_latex_macros", None, "jupyter")  # LaTeX macros for MathJax
    app.add_config_value("tojupyter_drop_raw_html", _drop_raw_html_default, "jupyter", types=bool)

    for name in list(REMOVED_OPTIONS) + list(DEPRECATED_OPTIONS):
        app.add_config_value(name, REMOVED, "", types=Any)

    # Jupyter Directives
    app.add_node(jupyter_node, html=(_noop, _noop), latex=(_noop, _noop))
    app.add_directive("jupyter", JupyterDirective)
    app.add_directive("jupyter-dependency", JupyterDependency)

    app.connect("config-inited", _check_images_embed)
    app.connect("config-inited", _warn_removed_options)

    # MyST-NB's output priorities for the jupyter builder, added to a
    # project's own nb_mime_priority_overrides once conf.py is read. The option
    # is MyST-NB's, which registers it in its setup() and reads it at
    # builder-inited, after this handler runs, so a project can list the two
    # extensions in either order. Registering it here as well stopped the build
    # when this extension came first (#117)
    app.connect("config-inited", _add_mime_priority_overrides)

    return {
        "version": VERSION,
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
