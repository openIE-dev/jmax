# Temperature and velocity on a nonuniform grid

[M03 remains open](https://openie-dev.github.io/jmax/reference/dashboard.html#M03). This fixture separates array layout and unit handling from interactive rendering.

`temperature.jm` uses distances of 0, 2 and 5 metres on the x axis, 0 and 3 metres on y, and 0 and 4 metres on z. The scalar field in kelvins is `290 + 2x − y + 3z` for numerical coordinates in metres. At each vertex the illustrative velocity in metres per second is `(y, −x, z)`. This is a synthetic field. The component names are `dx`, `dy` and `dz`.

The first dimension varies fastest. The top slice, with x along the rows and y along the columns, must be

```text
302  299
306  303
312  309
```

## What the released Studio kernel returns

[Observed output](observed.txt) from the module used in Studio revision `a9926c074714` confirms all twelve temperatures, 36 velocity components and the six entries in the top slice. The generated plot packet has kind `Surface`. Studio lacks a surface renderer. The numerical control uses plain vectors. Replacing the three coordinate declarations with `qty(...,"m")` triggers `Unsupported unit function reshape` in the temperature declaration. The replay explicitly reports this limitation. A successful script exit alone cannot close M03.

Copy the two verified kernel files from the [million-sample replay](../million/README.md#numerical-target) into this directory and run `node verify.mjs`. The check compares each stored value against the formula at its physical coordinate and repeats the program with metre quantities.

## Acceptance work

1. Preserve display units through reshape, slicing and matrix conversion. Reject dimensioned shape and index arguments. Check an equivalent grid entered in centimetres.
2. Show the surface, the volume and the vector field with the same selection. Preserve unequal grid spacing. Slice on all three axes and clip to a physical interval.
3. Pick the corner at (5, 3, 4). It should report 309 K and (3, −5, 4) m/s. The origin must show a zero vector without an invalid direction. Exclude hidden samples from picking.
4. Replay camera position, target, scale, clipping and selected slice in a fresh session. Compare deterministic exports at both widths and verify labels, depth ordering and keyboard controls.
