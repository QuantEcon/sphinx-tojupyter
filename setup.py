# -*- coding: utf-8 -*-

from setuptools import setup, find_packages

VERSION = 'v1.0.1'

LONG_DESCRIPTION = """
This package contains a [Sphinx](http://www.sphinx-doc.org/en/master/) extension 
for building Jupyter notebooks.

The default behavior of the `jupyter` builder is to provide notebooks that are readable
with an emphasis on supporting basic markdown into the notebooks.

This project is maintained and supported by [QuantEcon](http://quantecon.org/)
"""

setup(
    name='sphinx-tojupyter',
    version=VERSION,
    url='https://github.com/QuantEcon/sphinx-tojupyter',
    download_url='https://github.com/QuantEcon/sphinx-tojupyter/archive/{}.tar.gz'.format(VERSION),
    license='BSD',
    author='QuantEcon',
    author_email='contact@quantecon.org',
    description='Sphinx "Jupyter" extension to build Jupyter notebooks.',
    long_description=LONG_DESCRIPTION,
    long_description_content_type='text/markdown',
    zip_safe=False,
    classifiers=[
        'Development Status :: 5 - Production/Stable',
        'Environment :: Console',
        'Environment :: Web Environment',
        'Framework :: Sphinx',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: BSD License',
        'Operating System :: OS Independent',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Programming Language :: Python :: 3.13',
        'Framework :: Sphinx :: Extension',
        'Topic :: Documentation',
        'Topic :: Utilities',
    ],
    platforms='any',
    packages=find_packages(),
    include_package_data=True,
    python_requires='>=3.11',
    install_requires=[
        'sphinx>=7.0', 
        'myst-nb>=0.14',  #nb_mime_priority_overrides 
        'pyyaml', 
        'nbformat', 
    ],
    extras_require={
        'test': [
            'nox>=2024.3.2',
            'pytest>=7.0',
            'nbdime',
            'myst-parser>=4.0',
            'sphinx-exercise>=1.0',
            'sphinx-proof>=0.3',
        ],
        'dev': [
            'nox>=2024.3.2',
            'pytest>=7.0',
            'nbdime',
            'myst-parser>=4.0',
            'sphinx-exercise>=1.0',
            'sphinx-proof>=0.3',
            'flake8',
            'jupyterlab',
            'ipykernel',
        ],
    },
)
