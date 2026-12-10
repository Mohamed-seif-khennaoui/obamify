"""obamify -- turn any picture into Obama by rearranging its pixels.

Quick start::

    from obamify import obamify
    obamify("my_photo.jpg", frames=40).save_gif("my_photo_obama.gif")
"""

from .core import ObamifyResult, default_target, obamify

__all__ = ["obamify", "ObamifyResult", "default_target"]
__version__ = "0.1.0"
