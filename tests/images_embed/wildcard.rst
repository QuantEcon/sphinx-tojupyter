Wildcard and remote
===================

An image written as ``photo.*``

.. image:: _static/photo.*

A figure written as ``figure.*``, where Sphinx finds a PNG and an SVG

.. figure:: _static/figure.*

   A caption over
   two lines, for $5

A figure that links somewhere

.. figure:: _static/photo.jpg
   :target: https://example.org/

   A linked caption

A remote image that is not http

.. image:: ftp://example.org/remote-ftp.png
