Usage
=====

Installation
------------

.. code-block:: bash

   pip install obamify-0.1.0-py3-none-any.whl

Python
------

.. code-block:: python

   from obamify import obamify

   result = obamify("photo.jpg", init="random", frames=60, seed=0)
   result.save("photo_obama.png")      # final picture
   result.save_gif("photo_obama.gif")  # animation of the evolution
   print(result.history[-1])           # final RMS colour error

Use any other picture as the target:

.. code-block:: python

   obamify("photo.jpg", target="my_cat.jpg").save("photo_as_cat.png")

Command line
------------

.. code-block:: bash

   obamify photo.jpg --gif photo_obama.gif --init random
   obamify photo.jpg -t my_cat.jpg -o photo_as_cat.png --size 192
