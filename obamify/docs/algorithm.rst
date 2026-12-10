How it works
============

The output uses exactly the same pixels as the input. No colour is changed;
the pixels are only moved. Finding the best arrangement means picking one of
:math:`N!` permutations (with :math:`N = 16\,384` pixels for a 128x128 image),
so ``obamify`` searches for a good one with a simple evolutionary algorithm:

=============  ==============================================================
Individual     A permutation: which source pixel sits at each output position.
Fitness        Sum of squared RGB differences to the target (lower is better).
Mutation       Swap the positions of two pixels.
Selection      Keep a swap only if it lowers the error.
=============  ==============================================================

Each generation draws :math:`N/2` disjoint random pairs and evaluates all the
swaps at once with NumPy. Because the pairs don't overlap, every improving
swap can be applied together. The error therefore never goes up.

With ``init="sorted"``, the start already pairs dark pixels with dark target
positions and bright with bright, so the evolution only has to fix colours.
With ``init="random"``, the pixels start as noise, which makes a better
animation.
