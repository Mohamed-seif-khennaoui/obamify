"""Command-line interface: ``obamify SOURCE [options]``."""

from __future__ import annotations

import argparse
import time
from pathlib import Path
from typing import List, Optional

from .core import obamify


def main(argv: Optional[List[str]] = None) -> None:
    """Run the ``obamify`` command.

    Parameters
    ----------
    argv : list of str, optional
        Arguments to parse instead of ``sys.argv[1:]``.
    """
    p = argparse.ArgumentParser(prog="obamify", description="Turn any picture into Obama.")
    p.add_argument("source", help="input picture")
    p.add_argument("-t", "--target", help="picture to imitate (default: bundled Obama portrait)")
    p.add_argument("-o", "--output", help="output image (default: <source>_obama.png)")
    p.add_argument("--gif", help="also save an animation of the evolution to this .gif")
    p.add_argument("--size", type=int, default=128, help="output side length (default 128)")
    p.add_argument("--generations", type=int, default=2000, help="evolution steps (default 2000)")
    p.add_argument("--init", choices=["sorted", "random"], default="sorted")
    p.add_argument("--seed", type=int)
    args = p.parse_args(argv)

    out = Path(args.output or f"{Path(args.source).stem}_obama.png")
    start = time.perf_counter()
    result = obamify(
        args.source,
        args.target,
        size=args.size,
        generations=args.generations,
        init=args.init,
        frames=60 if args.gif else 0,
        seed=args.seed,
    )
    result.save(out)
    print(f"saved {out}  (error {result.history[0]:.1f} -> {result.history[-1]:.1f}, "
          f"{time.perf_counter() - start:.1f}s)")
    if args.gif:
        result.save_gif(args.gif)
        print(f"saved {args.gif}")


if __name__ == "__main__":
    main()
