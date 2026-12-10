# obamify

Turn any picture into Obama, using only that picture's own pixels.

The pixels are never recoloured, only moved. An evolutionary algorithm searches
for the arrangement that looks most like the target portrait. It repeatedly
tries random pixel swaps and keeps the ones that reduce the colour error.

```python
from obamify import obamify

result = obamify("photo.jpg", frames=60, init="random", seed=0)
result.save("photo_obama.png")
result.save_gif("photo_obama.gif")
```

Command line:

```
obamify photo.jpg --gif photo_obama.gif
```

The bundled target is the official 2012 White House portrait of Barack Obama
(public domain, US government work). Pass `target=` to use any other picture.
