# obamify

Turn any picture into Obama, using only that picture's own pixels.

<img src="obamify/docs/_static/demo.gif" alt="The Mona Lisa's pixels rearranging themselves into Obama's portrait" width="384">

*The Mona Lisa's pixels, shuffled at random and then evolved into the portrait.*

## How it works

The output uses exactly the same pixels as the input. No colour is changed;
the pixels are only moved. Finding the best arrangement means picking one of
N! permutations, so `obamify` uses a simple evolutionary (genetic-style)
algorithm:

| | |
|---|---|
| **Individual** | A permutation: which source pixel sits at each output position |
| **Fitness** | Sum of squared RGB differences to the target (lower is better) |
| **Mutation** | Swap the positions of two pixels |
| **Selection** | Keep a swap only if it lowers the error |

Each generation tests thousands of disjoint swaps at once with NumPy, so a
128x128 image converges in about 2 seconds.

## Install

```bash
cd obamify
pip install .
```

## Usage

```python
from obamify import obamify

result = obamify("photo.jpg", init="random", frames=60, seed=0)
result.save("photo_obama.png")      # final picture
result.save_gif("photo_obama.gif")  # animation of the evolution
```

Command line:

```bash
obamify photo.jpg --gif photo_obama.gif
```

Any picture can be the target: `obamify("photo.jpg", target="cat.jpg")`.

## Documentation

The docs are written with Sphinx, using autodoc and NumPy-style docstrings. To build them:

```bash
cd obamify
pip install ".[docs]"
sphinx-build -b html docs docs/_build/html
open docs/_build/html/index.html
```

## Repository layout

| Path | Contents |
|---|---|
| `obamify/src/obamify/` | The package: `core.py` (algorithm), `cli.py` (command line) |
| `obamify/docs/` | Sphinx documentation source |
| `obamify-demo/` | Example script run from a separate environment with the package pip-installed |

## Image credits

- Target portrait: official 2012 White House portrait of Barack Obama by Pete
  Souza. Public domain (US government work).
- Sample input: *Mona Lisa*, Leonardo da Vinci. Public domain.
