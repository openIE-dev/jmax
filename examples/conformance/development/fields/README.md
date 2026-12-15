# Temperature and velocity on a nonuniform grid

[M03 is verified in Studio](https://openie-dev.github.io/jmax/reference/dashboard.html#M03). This fixture separates array layout and unit handling from interactive rendering.

`temperature.jm` uses distances of 0, 2 and 5 metres on the x axis, 0 and 3 metres on y, and 0 and 4 metres on z. The scalar field in kelvins is `290 + 2x − y + 3z` for numerical coordinates in metres. At each vertex the illustrative velocity in metres per second is `(y, −x, z)`. This is a synthetic field. The component names are `dx`, `dy` and `dz`.

The first dimension varies fastest. The top slice, with x along the rows and y along the columns, must be

```text
302  299
306  303
312  309
```

## Historical baseline before the fix

[Observed output](observed.txt) from the module used in Studio revision `a9926c074714` confirms all twelve temperatures, 36 velocity components and the six entries in the top slice. The generated plot packet has kind `Surface`. That revision lacked a surface renderer. The numerical control uses plain vectors. Replacing the three coordinate declarations with `qty(...,"m")` triggered `Unsupported unit function reshape` in the temperature declaration. The replay explicitly reports this limitation. A successful script exit alone cannot close M03.

Copy the two verified kernel files from the [million-sample replay](../million/README.md#numerical-target) into this directory and run `node verify.mjs`. The check compares each stored value against the formula at its physical coordinate and repeats the program with metre quantities.

## Acceptance checks

1. Preserve display units through reshape, slicing and matrix conversion. Reject dimensioned shape and index arguments. Check an equivalent grid entered in centimetres.
2. Show the surface, the volume and the vector field with the same selection. Preserve unequal grid spacing. Slice on all three axes and clip to a physical interval.
3. Pick the corner at (5, 3, 4). It should report 309 K and (3, −5, 4) m/s. The origin must show a zero vector without an invalid direction. Exclude hidden samples from picking.
4. Replay camera position, target, scale, clipping and selected slice in a fresh session. Compare deterministic exports at both widths and verify labels, depth ordering and keyboard controls.

## Current Studio replay

[Open the plume](https://charlot-lang.dev/studio/?example=thermal) or load `grid.jm` in [Studio](https://charlot-lang.dev/studio/). [Follow the camera instructions](https://openie-dev.github.io/jmax/reference/fields.html). The studies are synthetic. The former dimensional reshape failure is covered by `verify.mjs` and `kernel-check.mjs`. The web checker tests the live deployment, which can change after the recorded run.

Use a fresh directory containing these files. Download the published WebAssembly runtime and compare the two hashes to the expected values before execution.

```sh
curl -fsSLo kernel.mjs https://charlot-lang.dev/wasm/jmax_wasm.189b0e295355.js
curl -fsSLo jmax_wasm_bg.wasm https://charlot-lang.dev/wasm/jmax_wasm_bg.c3eb7bc60469.wasm
shasum -a 256 kernel.mjs jmax_wasm_bg.wasm
```

```text
189b0e295355600d1780403d52b6cae9a3f72665ba01a59837ab21d831fa3805  kernel.mjs
c3eb7bc604690f8b6c9a667a338aee30df7c0c0cd201fa7eefed84b4186aecae  jmax_wasm_bg.wasm
```

Run the kernel controls with Node.js. Use Playwright for the browser replay. It writes screenshots, selections, camera JSON and SVG for each width to the current directory.

```sh
node verify.mjs
node kernel-check.mjs
npm install --no-save playwright@1.65.2
npx playwright install chromium
node run.mjs
cmp fields-390-camera.json fields-1350-camera.json
cmp fields-390-slice.svg fields-1350-slice.svg
```

[Recorded outputs](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/studio-2829d6157362) · [Conformance manifest](../../../../conformance/fields.json)
