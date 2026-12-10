"""Core algorithm: rearrange the pixels of one picture so they form another.

The output image is made **only** of the pixels of the source picture -- no
colour is ever changed, pixels are just moved around. Finding the best
arrangement is a huge permutation problem, so it is solved with a simple
evolutionary (genetic-style) algorithm:

* **Individual** -- a permutation telling which source pixel sits at each
  position of the output image.
* **Fitness** -- the squared colour error between the arranged pixels and the
  target picture (lower is better).
* **Mutation** -- swapping two pixels.
* **Selection** -- a swap survives only if it lowers the error.

Every generation tries thousands of random swaps at once (vectorised with
NumPy), so even a 128x128 image converges in a couple of seconds.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path
from typing import List, Optional, Union

import numpy as np
from PIL import Image

#: Anything :func:`obamify` accepts as a picture.
ImageInput = Union[str, Path, Image.Image, np.ndarray]

_LUMA = np.array([0.299, 0.587, 0.114], dtype=np.float32)


@dataclass
class ObamifyResult:
    """Output of :func:`obamify`.

    Attributes
    ----------
    image : PIL.Image.Image
        The final rearranged picture.
    frames : list of PIL.Image.Image
        Snapshots taken during the evolution (empty unless ``frames > 0``
        was passed to :func:`obamify`). Use :meth:`save_gif` to animate them.
    history : list of float
        Root-mean-square colour error after every generation. It never
        increases, because only improving swaps are kept.
    """

    image: Image.Image
    frames: List[Image.Image] = field(default_factory=list)
    history: List[float] = field(default_factory=list)

    def save(self, path: Union[str, Path]) -> None:
        """Save the final image.

        Parameters
        ----------
        path : str or pathlib.Path
            Destination file; the format is taken from the extension.
        """
        self.image.save(path)

    def save_gif(
        self,
        path: Union[str, Path],
        duration: int = 60,
        upscale: int = 3,
        hold_last: int = 25,
    ) -> None:
        """Save the evolution as an animated GIF.

        Parameters
        ----------
        path : str or pathlib.Path
            Destination ``.gif`` file.
        duration : int, optional
            Milliseconds per frame. Default ``60``.
        upscale : int, optional
            Nearest-neighbour enlargement factor so the pixels stay crisp.
            Default ``3``.
        hold_last : int, optional
            How many times to repeat the final frame so the result stays on
            screen before the animation loops. Default ``25``.

        Raises
        ------
        ValueError
            If the result holds no frames.
        """
        if not self.frames:
            raise ValueError("No frames recorded: call obamify(..., frames=N) with N > 0.")
        big = [
            f.resize((f.width * upscale, f.height * upscale), Image.NEAREST)
            for f in self.frames + [self.frames[-1]] * hold_last
        ]
        big[0].save(path, save_all=True, append_images=big[1:], duration=duration, loop=0)


def default_target() -> Image.Image:
    """Return the bundled target portrait.

    It is the official 2012 White House portrait of Barack Obama (public
    domain, US government work), cropped to 256x256.

    Returns
    -------
    PIL.Image.Image
        An RGB image.
    """
    with resources.files("obamify").joinpath("data/obama.png").open("rb") as fh:
        img = Image.open(fh)
        img.load()
    return img.convert("RGB")


def _to_pixels(img: ImageInput, size: int) -> np.ndarray:
    """Load ``img``, centre-crop it to a square, resize, return (N, 3) floats."""
    if isinstance(img, np.ndarray):
        img = Image.fromarray(np.asarray(img, dtype=np.uint8))
    elif not isinstance(img, Image.Image):
        img = Image.open(img)
    img = img.convert("RGB")
    w, h = img.size
    s = min(w, h)
    left, top = (w - s) // 2, (h - s) // 2
    img = img.crop((left, top, left + s, top + s)).resize((size, size), Image.LANCZOS)
    return np.asarray(img, dtype=np.float32).reshape(-1, 3)


def _render(src: np.ndarray, perm: np.ndarray, size: int) -> Image.Image:
    return Image.fromarray(src[perm].reshape(size, size, 3).astype(np.uint8))


def obamify(
    source: ImageInput,
    target: Optional[ImageInput] = None,
    *,
    size: int = 128,
    generations: int = 2000,
    swaps_per_generation: Optional[int] = None,
    init: str = "sorted",
    frames: int = 0,
    seed: Optional[int] = None,
) -> ObamifyResult:
    """Turn any picture into Obama by rearranging its pixels.

    Parameters
    ----------
    source : str, pathlib.Path, PIL.Image.Image or numpy.ndarray
        The picture whose pixels are used. Non-square pictures are
        centre-cropped.
    target : same types as ``source``, optional
        The picture to imitate. Defaults to the bundled Obama portrait
        (see :func:`default_target`), but any picture works.
    size : int, optional
        Side length of the square output, in pixels. Default ``128``.
    generations : int, optional
        Number of evolution steps. Default ``2000``.
    swaps_per_generation : int, optional
        Candidate swaps tried per generation. Defaults to half the number
        of pixels (every pixel takes part in one swap per generation).
    init : {"sorted", "random"}, optional
        Starting arrangement. ``"sorted"`` matches pixels by brightness
        first (fast, good start); ``"random"`` shuffles them (slower, but
        makes a nicer animation). Default ``"sorted"``.
    frames : int, optional
        Number of snapshots to record for an animation. Default ``0``.
    seed : int, optional
        Random seed for reproducible results.

    Returns
    -------
    ObamifyResult
        The final image plus optional frames and the error history.

    Raises
    ------
    ValueError
        If ``init`` is not ``"sorted"`` or ``"random"``, or a numeric
        argument is out of range.

    Examples
    --------
    >>> from obamify import obamify
    >>> result = obamify("cat.jpg", generations=500, frames=40, seed=0)
    >>> result.save("cat_obama.png")
    >>> result.save_gif("cat_obama.gif")
    """
    if init not in ("sorted", "random"):
        raise ValueError(f"init must be 'sorted' or 'random', got {init!r}")
    if size < 2 or generations < 0 or frames < 0:
        raise ValueError("size must be >= 2, generations and frames must be >= 0")

    rng = np.random.default_rng(seed)
    src = _to_pixels(source, size)
    tgt = _to_pixels(default_target() if target is None else target, size)
    n = src.shape[0]
    k = min(swaps_per_generation or n // 2, n // 2)
    if k < 1:
        raise ValueError("swaps_per_generation must be >= 1")

    # perm[i] = index of the source pixel placed at output position i.
    if init == "sorted":
        perm = np.empty(n, dtype=np.int64)
        perm[np.argsort(tgt @ _LUMA, kind="stable")] = np.argsort(src @ _LUMA, kind="stable")
    else:
        perm = rng.permutation(n)

    def sq_err(pix: np.ndarray, pos: np.ndarray) -> np.ndarray:
        d = pix - tgt[pos]
        return np.einsum("ij,ij->i", d, d)

    total = float(sq_err(src[perm], np.arange(n)).sum())
    history = [float(np.sqrt(total / (n * 3)))]
    snap_at = set(np.linspace(0, generations, frames, dtype=int).tolist()) if frames else set()
    snaps = [_render(src, perm, size)] if 0 in snap_at else []

    for g in range(1, generations + 1):
        idx = rng.permutation(n)[: 2 * k]  # disjoint pairs (a[i], b[i])
        a, b = idx[:k], idx[k:]
        pa, pb = perm[a], perm[b]
        current = sq_err(src[pa], a) + sq_err(src[pb], b)
        swapped = sq_err(src[pb], a) + sq_err(src[pa], b)
        better = swapped < current
        perm[a[better]], perm[b[better]] = pb[better], pa[better]
        total -= float((current - swapped)[better].sum())
        history.append(float(np.sqrt(max(total, 0.0) / (n * 3))))
        if g in snap_at:
            snaps.append(_render(src, perm, size))

    return ObamifyResult(image=_render(src, perm, size), frames=snaps, history=history)
