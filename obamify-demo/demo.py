"""Demo of the installed obamify package (run in the obamify-test conda env)."""

import obamify
from obamify import obamify as run

print("using obamify", obamify.__version__, "from", obamify.__file__)

result = run("monalisa.jpg", init="random", frames=60, seed=0)
result.save("monalisa_obama.png")
result.save_gif("monalisa_obama.gif")

print(f"error: {result.history[0]:.1f} -> {result.history[-1]:.1f}")
print("saved monalisa_obama.png and monalisa_obama.gif")
