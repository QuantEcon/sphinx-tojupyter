import codecs
import os.path
import docutils.io
import docutils

import nbformat
from sphinx.util.osutil import ensuredir, os_path
from ..writers.jupyter import JupyterWriter
from sphinx.builders import Builder
from sphinx.util.console import bold, darkgreen, brown
from sphinx.util.fileutil import copy_asset
from ..writers.make_site import MakeSiteWriter
from ..writers.convert import convertToHtmlWriter
from sphinx.util import logging
import time
from ..writers.utils import copy_dependencies

class JupyterBuilder(Builder):
    """
    Builds Jupyter Notebook
    """
    name = "jupyter"
    format = "ipynb"
    out_suffix = ".ipynb"
    allow_parallel = True

    _writer_class = JupyterWriter
    _make_site_class = MakeSiteWriter
    logger = logging.getLogger(__name__)

    def init(self):
        ### initializing required classes
        self._make_site_class = MakeSiteWriter(self)
        self.downloadsdir = str(self.outdir) + "/_downloads"

        # Check default language is defined in the jupyter kernels
        def_lng = self.config["tojupyter_default_lang"]
        if  def_lng not in self.config["tojupyter_kernels"]:
            self.logger.warning(
                "Default language defined in conf.py ({}) is not "
                "defined in the tojupyter_kernels in conf.py. "
                "Set default language to python3"
                .format(def_lng))
            self.config["tojupyter_default_lang"] = "python3"

    def get_outdated_docs(self):
        for docname in self.env.found_docs:
            if docname not in self.env.all_docs:
                yield docname
                continue
            targetname = os.path.join(self.outdir, docname)
            targetname += self.out_suffix
            try:
                targetmtime = os.path.getmtime(targetname)
            except OSError:
                targetmtime = 0
            try:
                srcmtime = os.path.getmtime(self.env.doc2path(docname))
                if srcmtime > targetmtime:
                    yield docname
            except EnvironmentError:
                pass

    def get_target_uri(self, docname, typ=None):
        return docname

    def prepare_writing(self, docnames):
        self.writer = self._writer_class(self)

        ## copies the dependencies to the notebook folder
        copy_dependencies(self)

    def write_doc(self, docname, doctree):
        # work around multiple string % tuple issues in docutils;
        # replace tuples in attribute values with lists
        self.docname = docname
        doctree = doctree.deepcopy()
        destination = docutils.io.StringOutput(encoding="utf-8")
        ### print an output for downloading notebooks as well with proper links if variable is set
        if "tojupyter_urlpath" in self.config:
            self.writer._set_ref_urlpath(self.config["tojupyter_urlpath"])
        else:
            self.writer._set_ref_urlpath(None)
        if "tojupyter_image_urlpath" in self.config:
            self.writer._set_tojupyter_image_urlpath((self.config["tojupyter_image_urlpath"]))
        else:
            self.writer._set_tojupyter_image_urlpath(None)
        if "tojupyter_download_nb" in self.config and self.config["tojupyter_download_nb"]:

            outfilename = os.path.join(self.downloadsdir, os_path(docname) + self.out_suffix)
            ensuredir(os.path.dirname(outfilename))
            self.writer._set_ref_urlpath(self.config["tojupyter_download_nb_urlpath"])
            self.writer._set_tojupyter_image_urlpath((self.config["tojupyter_download_nb_image_urlpath"]))
            self.writer.write(doctree, destination)

            # get a NotebookNode object from a string
            nb = nbformat.reads(self.writer.output, as_version=4)
            nb = self.update_Metadata(docname, nb)
            try:
                with codecs.open(outfilename, "w", "utf-8") as f:
                    self.writer.output = nbformat.writes(nb, version=4)
                    f.write(self.writer.output)
            except (IOError, OSError) as err:
                self.warn("error writing file %s: %s" % (outfilename, err))

        ### write the notebook
        self.writer.write(doctree, destination)

        # get a NotebookNode object from a string
        nb = nbformat.reads(self.writer.output, as_version=4)
        nb = self.update_Metadata(docname, nb)

        if (self.config['tojupyter_generate_html']):
            language_info = nb.metadata.kernelspec.language
            self._convert_class = convertToHtmlWriter(self)
            self._convert_class.convert(nb, docname, language_info, self.outdir)

        ### mkdir if the directory does not exist
        outfilename = os.path.join(self.outdir, os_path(docname) + self.out_suffix)
        ensuredir(os.path.dirname(outfilename))

        try:
            with codecs.open(outfilename, "w", "utf-8") as f:
                self.writer.output = nbformat.writes(nb, version=4)
                f.write(self.writer.output)
        except (IOError, OSError) as err:
            self.logger.warning("error writing file %s: %s" % (outfilename, err))

    def update_Metadata(self, docname, nb):
        """Update Metadata for Jupyter Notebook"""
        if "tojupyter_make_site" in self.config and self.config['tojupyter_make_site']:
            # Set Next and Previous
            relations = self.env.collect_relations()
            related = relations.get(docname)
            titles = self.env.titles
            if related and related[2]:
                try:
                    link = self.get_relative_uri(docname, related[2])
                    # link is document uri (i.e. docname) as specified in index
                    if link in self.config.tojupyter_nextprev_ignore:
                        pass
                    else:
                        title_relation = titles[related[2]]
                        # Filter out non-text elements like index entries
                        if len(title_relation.children) > 1:
                            text_nodes = [item for item in title_relation if isinstance(item, docutils.nodes.Text)]
                            title = "".join([item.astext() for item in text_nodes])
                        else:
                            title = title_relation.children[0].astext()
                        # Set next_doc metadata
                        next_doc = {
                            'link': link,
                            'title': title
                        }
                        nb.metadata.next_doc = next_doc
                except KeyError:
                    self.logger.warning(
                        "[NB Metadata] No next_doc relation is found for: {}"
                        .format(docname))
            if related and related[1]:
                try:
                    link = self.get_relative_uri(docname, related[1])
                    # link is document uri (i.e. docname) as specified in index
                    if link in self.config.tojupyter_nextprev_ignore:
                        pass
                    else:
                        title_relation = titles[related[1]]
                        # Filter out non-text elements like index entries
                        if len(title_relation.children) > 1:
                            text_nodes = [item for item in title_relation if isinstance(item, docutils.nodes.Text)]
                            title = "".join([item.astext() for item in text_nodes])
                        else:
                            title = title_relation.children[0].astext()
                        # Set prev_doc metadata
                        prev_doc = {
                            'link': link,
                            'title': title
                        }
                        nb.metadata.prev_doc = prev_doc
                except KeyError:
                    self.logger.warning(
                        "[NB Metadata] No prev_doc relation is found for: {}"
                        .format(docname))
        # Set Compile Datetime
        nb.metadata.date = time.time()
        return nb

    def copy_static_files(self):
        # copy all static files
        self.logger.info(bold("copying static files... "), nonl=True)
        ensuredir(os.path.join(self.outdir, '_static'))

        # excluded = Matcher(self.config.exclude_patterns + ["**/.*"])
        for static_path in self.config["tojupyter_static_file_path"]:
            entry = os.path.join(self.confdir, static_path)
            if not os.path.exists(entry):
                self.logger.warning(
                    "tojupyter_static_path entry {} does not exist"
                    .format(entry))
            else:
                copy_asset(entry, os.path.join(self.outdir, "_static"))
        self.logger.info("done")


    def finish(self):
        self.finish_tasks.add_task(self.copy_static_files)

        if "tojupyter_make_site" in self.config and self.config['tojupyter_make_site']:
            self._make_site_class.build_website(self)
