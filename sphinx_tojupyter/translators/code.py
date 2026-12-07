import docutils.nodes
import json
import re
import nbformat.v4
import os.path
import datetime
from ..utils import LanguageTranslator, JupyterOutputCellGenerators, get_source_file_name

class JupyterCodeTranslator(docutils.nodes.GenericNodeVisitor):

    URI_SPACE_REPLACE_FROM = re.compile(r"\s")
    URI_SPACE_REPLACE_TO = "-"

    def __init__(self, builder, document):
        docutils.nodes.NodeVisitor.__init__(self, document)

        self.lang = None
        self.nodelang = None
        self.visit_first_title = True
        self.title = None

        self.langTranslator = LanguageTranslator(builder.config["templates_path"])

        # Reporter
        self.warn = self.document.reporter.warning
        self.error = self.document.reporter.error

        # Settings
        self.settings = document.settings
        self.builder = builder
        self.source_file_name = get_source_file_name(
            self.settings._source,
            self.settings.env.srcdir)
        self.default_lang = builder.config["tojupyter_default_lang"]

        # Create output notebook
        self.output = nbformat.v4.new_notebook()

        # Variables defined in conf.py
        self.tojupyter_drop_raw_html = builder.config["tojupyter_drop_raw_html"]
        self.tojupyter_static_file_path = builder.config["tojupyter_static_file_path"]
        self.tojupyter_kernels = builder.config["tojupyter_kernels"]
        self.tojupyter_drop_solutions = builder.config["tojupyter_drop_solutions"]
        self.tojupyter_drop_tests = builder.config["tojupyter_drop_tests"]
        self.tojupyter_lang_synonyms = builder.config["tojupyter_lang_synonyms"]
        self.notebook_source = self.is_notebook_source(builder, document)
        self.tojupyter_target_html = builder.config["tojupyter_target_html"]
        self.tojupyter_image_urlpath = builder.tojupyter_image_urlpath
        self.tojupyter_images_markdown = builder.config["tojupyter_images_markdown"]
        self.tojupyter_images_embed = builder.config["tojupyter_images_embed"]

        # set the value of the cell metadata["slideshow"] to slide as the default option
        self.slide = "slide" 
        self.metadata_slide = False  #value by default for all the notebooks, we change it for those we want

        # Variables used in visit/depart
        self.in_code_block = False  # if False, it means in markdown_cell
        self.output_cell_type = None
        self.code_lines = []

    # generic visit and depart methods
    # --------------------------------
    simple_nodes = (
        docutils.nodes.TextElement,
        docutils.nodes.image,
        docutils.nodes.colspec,
        docutils.nodes.transition)  # empty elements

    def default_visit(self, node):
        pass

    def default_departure(self, node):
        pass

    # specific visit and depart methods
    # ---------------------------------

    # =========
    # Sections
    # =========
    def visit_document(self, node):
        """at start
        """
        # we need to give the translator a default language!
        # the translator needs to know what language the document is written in
        # before depart_document is called.
        self.lang = self.default_lang

    def depart_document(self, node):
        """at end
        """
        if not self.lang:
            self.warn(
                "Highlighting language is not given in .rst file. "
                "Set kernel as default(python3)")
            self.lang = self.default_lang

        # metadata for slides, this activates the option where each cell can be a slide
        if self.metadata_slide:
            self.output.metadata.celltoolbar = "Slideshow"


        # Update metadata
        kernelspec = None
        if self.tojupyter_kernels is not None:
            self.output.metadata["filename"] = self.source_file_name.split("/")[-1]
            # a page with no title, such as one that is only a paragraph, has
            # none in its notebook either
            if self.title is not None:
                self.output.metadata["title"] = self.title
            kernelspec = self.tojupyter_kernels.get(self.lang, {}).get("kernelspec")
            if kernelspec is None:
                self.warn(
                    "tojupyter_kernels has no kernelspec for the language {!r}"
                    .format(self.lang))
        # A kernelspec in the page's own metadata, such as a MyST notebook's
        # front matter, wins over tojupyter_kernels
        kernelspec = self.page_kernelspec() or kernelspec
        if kernelspec:
            kernelspec = dict(kernelspec)
            language = self.kernel_language(kernelspec)
            if language:
                kernelspec["language"] = language
                self.output.metadata.language_info = {"name": language}
            self.output.metadata.kernelspec = kernelspec
        
        # Add LaTeX macros as a markdown cell at the beginning
        # This is the standard way to define LaTeX macros in Jupyter notebooks
        
        # Priority 1: Use mathjax3_config (standard Sphinx/Jupyter Book config)
        mathjax3_config = getattr(self.builder.config, 'mathjax3_config', None)
        macro_content = None
        
        if mathjax3_config and isinstance(mathjax3_config, dict):
            # Extract macros from mathjax3_config.tex.macros
            tex_config = mathjax3_config.get('tex', {})
            macros_dict = tex_config.get('macros', {})
            
            if macros_dict:
                # Convert dict format to LaTeX \newcommand format
                macro_lines = []
                for name, definition in macros_dict.items():
                    # Handle both simple strings and array format [definition, n_args]
                    if isinstance(definition, list):
                        defn = definition[0]
                        n_args = definition[1] if len(definition) > 1 else 0
                        if n_args > 0:
                            macro_lines.append(f"\\newcommand{{\\{name}}}[{n_args}]{{{defn}}}")
                        else:
                            macro_lines.append(f"\\newcommand{{\\{name}}}{{{defn}}}")
                    else:
                        macro_lines.append(f"\\newcommand{{\\{name}}}{{{definition}}}")
                
                if macro_lines:
                    macro_content = "$$\n" + "\n".join(macro_lines) + "\n$$"
        
        # Priority 2: Fallback to tojupyter_latex_macros (raw LaTeX format)
        if not macro_content:
            latex_macros = getattr(self.builder.config, 'tojupyter_latex_macros', None)
            if latex_macros:
                macro_content = "$$\n" + latex_macros + "\n$$"
        
        # Insert macro cell if we have content
        if macro_content:
            from nbformat.v4 import new_markdown_cell
            macro_cell = new_markdown_cell(macro_content)
            self.output.cells.insert(0, macro_cell)

    def visit_highlightlang(self, node):
        lang = node.attributes["lang"].strip()
        if lang in self.tojupyter_kernels:
            self.lang = lang
        else:
            self.warn(
                "Highlighting language({}) is not defined "
                "in tojupyter_kernels in conf.py. "
                "Set kernel as default({})"
                .format(lang, self.default_lang))
            self.lang = self.default_lang

    # =================
    # Inline elements
    # =================
    def visit_Text(self, node):
        text = node.astext()
        if self.in_code_block:
            self.code_lines.append(text)

    def depart_Text(self, node):
        pass

    def visit_title(self, node):
        #TODO: add support for docutils .. title::
        if self.visit_first_title:
            self.title = node.astext()
        self.visit_first_title = False

    # ================
    #  code blocks
    # ================

    def visit_literal_block(self, node):
        _parse_class = JupyterOutputCellGenerators.GetGeneratorFromClasses(self, node)
        self.output_cell_type = _parse_class["type"]
        self.solution = _parse_class["solution"]
        self.test = _parse_class["test"]

        try:
            self.nodelang = node.attributes["language"].strip()
        except KeyError:
            self.nodelang = self.lang
        if self.nodelang == 'default':
            self.nodelang = self.lang

        # Translate the language name across from the Sphinx to the Jupyter namespace
        self.nodelang = self.langTranslator.translate(self.nodelang)

        self.in_code_block = True
        self.code_lines = []

        # If the cell being processed contains code written in a language other than the one that
        # was specified as the default language, do not create a code block for it - turn it into
        # markup instead.
        if self.notebook_source:
            # A notebook read by MyST-NB says which blocks are code: its
            # {code-cell} blocks, whatever their language. A {code-block} or
            # fenced block in it is text, whatever tojupyter_lang_synonyms says.
            if self.is_nb_code_cell_source(node):
                self.output_cell_type = JupyterOutputCellGenerators.CODE
            else:
                self.output_cell_type = JupyterOutputCellGenerators.MARKDOWN
        elif self.nodelang != self.langTranslator.translate(self.lang):
            if self.nodelang in self.tojupyter_lang_synonyms:
                pass
            else:
                self.output_cell_type = JupyterOutputCellGenerators.MARKDOWN

    def depart_literal_block(self, node):            
        if self.solution and self.tojupyter_drop_solutions:    
            pass # Skip solutions if we say to. 
        elif self.test and self.tojupyter_drop_tests:
            pass # Skip tests if we say to.
        else: # Don't skip otherwise. 
            line_text = "".join(self.code_lines)
            formatted_line_text = self.strip_blank_lines_in_end_of_block(line_text)
            new_code_cell = self.output_cell_type.Generate(formatted_line_text, self)
        
            # add slide metadata on each cell, value by default: slide
            if self.metadata_slide:   #value by default for all the notebooks, we change it for those we want
                new_code_cell.metadata["slideshow"] = { 'slide_type': self.slide}
                self.slide = "slide"
            #Save Collapse Cell Option for HTML Parser
            if "collapse" in node["classes"]:
                new_code_cell["metadata"]["html-class"] = 'collapse'
            #Save hide-output cell option for HTML Parser
            if "hide-output" in node["classes"]:
                new_code_cell["metadata"]["hide-output"] = True
            else:
                new_code_cell["metadata"]["hide-output"] = False
            #Code Output
            if self.output_cell_type is JupyterOutputCellGenerators.CODE_OUTPUT:
                # Output blocks must  be added to code cells to make any sense.
                # This script assumes that any output blocks will immediately follow a code
                # cell; a warning is raised if the cell immediately preceding this output
                # block is not a code cell.
                #
                # It is assumed that code cells may only have one output block - any more than
                # one will raise a warning and be ignored.
                mostRecentCell = self.output["cells"][-1]
                if mostRecentCell.cell_type != "code":
                    self.warn("Warning: Class: output block found after a " +
                            mostRecentCell.cell_type + " cell. Outputs may only come after code cells.")
                elif mostRecentCell.outputs:
                    self.warn(
                        "Warning: Multiple class: output blocks found after a code cell. Each code cell may only be followed by either zero or one output blocks.")
                else:
                    mostRecentCell.outputs.append(new_code_cell)
            else:
                self.output["cells"].append(new_code_cell)

        self.in_code_block = False

    def visit_CellOutputNode(self, node):
        raise docutils.nodes.SkipChildren

    def depart_CellOutputNode(self, node):
        pass

    # Handle Containers

    def visit_container(self, node):
        # TODO: Support output nodes for pre-executed notebooks
        # Currently this will skip any cell_output containers
        if 'cell_output' in node.attributes['classes']:
            raise docutils.nodes.SkipNode
        

    # ===================
    #  general methods
    # ===================
    @staticmethod
    def is_notebook_source(builder, document):
        """Whether MyST-NB read this document as a notebook.

        That is a .ipynb file, a MyST text notebook (MyST-NB records a
        `source_map` for each one it reads), or any document with a MyST-NB
        code cell. A MyST page that is not a notebook has none of these.
        """
        docname = getattr(builder, "docname", None)
        if docname is not None:
            if "source_map" in builder.env.metadata.get(docname, {}):
                return True
            if str(builder.env.doc2path(docname)).endswith(".ipynb"):
                return True
        return any(node.get("nb_element") == "cell_code"
                   for node in document.findall(docutils.nodes.container))

    def page_kernelspec(self):
        """The kernelspec MyST-NB recorded for this page, if any.

        MyST-NB records it from a MyST notebook's front matter and from a
        .ipynb file's metadata.
        """
        docname = getattr(self.builder, "docname", None)
        if docname is None:
            return None
        kernelspec = self.builder.env.metadata.get(docname, {}).get("kernelspec")
        if isinstance(kernelspec, str):
            try:
                kernelspec = json.loads(kernelspec)
            except ValueError:
                return None
        return kernelspec if isinstance(kernelspec, dict) else None

    PYTHON_KERNEL = re.compile(r"python\d*", re.IGNORECASE)

    @classmethod
    def kernel_language(cls, kernelspec):
        """The language a kernelspec should name.

        That is `python` for a Python kernel, whose kernelspec may say
        `python3` or name no language, and otherwise the language it names.
        """
        language = kernelspec.get("language")
        if isinstance(language, str) and language.strip():
            if cls.PYTHON_KERNEL.fullmatch(language.strip()):
                return "python"
            return language
        name = kernelspec.get("name")
        if isinstance(name, str) and cls.PYTHON_KERNEL.fullmatch(name.strip()):
            return "python"
        return None

    @staticmethod
    def is_nb_code_cell_source(node):
        """Whether a literal block is the source of a MyST-NB code cell."""
        parent = node.parent
        return (isinstance(parent, docutils.nodes.container)
                and (parent.get("nb_element") == "cell_code_source"
                     or "cell_input" in parent["classes"]))

    @staticmethod
    def strip_blank_lines_in_end_of_block(line_text):
        lines = line_text.split("\n")

        for line in range(len(lines)):
            if len(lines[-1].strip()) == 0:
                lines = lines[:-1]
            else:
                break

        return "\n".join(lines)

