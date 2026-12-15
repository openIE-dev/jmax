# Reversible Smith coordinates

M04 remains open. These controls cover the forward transform of the deployed Studio kernel. They also give independent targets for inverse coordinates, synchronized markers and power bounds. All samples are synthetic.

## Read the data

Each row in [smith.json](smith.json) is an exact rational calculation from [reference.py](reference.py). The same complex reflection coefficient Γ = u + iv appears in two projections.

* `sphere` lifts the pair (u, v) to a point on the unit sphere. A match sits at the north pole. The equator represents unit reflection.
* `sphere4` lifts the four coordinates (u, v, (frequency in MHz − 850)/150, incident power in mW/100) to a point on the unit sphere in five coordinates. This normalization belongs to this study. The final coordinate alone no longer determines passivity.

For a vector x, put q = x·x. The lifted point has first coordinates 2x/(1+q) and final coordinate z = (1−q)/(1+q). Recover x by dividing the first coordinates by 1+z. Close to the south pole, floating-point rounding can make z equal to −1. Use the equivalent multiplier (1−z) divided by the squared norm of the first coordinates on the southern hemisphere. Reject a true south pole or an invalid point.

## Compare bounds

`radius` is a deterministic error bound in the Γ plane. The disk includes all phases. Its minimum and maximum magnitudes are max(0, |Γ|−radius) and |Γ|+radius. For fixed incident power P on a real reference, net power is P(1−|Γ|²). The largest magnitude gives the smallest net power. Each `net_mw` array lists the lower bound, nominal result and upper bound. A negative value means net power flows out of the port. Keep that sign.

At 755 MHz the disk covers the origin. Net power ranges from 3.91 to 4 mW. At 972 MHz the nominal point lies on the unit circle. For 100 mW incident power, the interval spans −10.25 to 9.75 mW.

## Reproduce the forward comparison

Use Python 3 and Node.js in a clean copy of this directory. Check the downloaded hashes against [forward.txt](forward.txt) before running the module.

```sh
python3 reference.py | cmp - smith.json
curl -fsSLo kernel.mjs https://charlot-lang.dev/wasm/jmax_wasm.7e8ea494fc9d.js
curl -fsSLo jmax_wasm_bg.wasm https://charlot-lang.dev/wasm/jmax_wasm_bg.f6bab3976b57.wasm
shasum -a 256 smith.json kernel.mjs jmax_wasm_bg.wasm
node check.mjs
```

The [forward comparison](check.mjs) tests nine planar lifts, nine four-dimensional lifts and 28 additional vectors of dimensions 1 through 32 at an absolute tolerance of 2 × 10⁻¹⁴. It exercises the deployed WebAssembly evaluator. The inverse in the Python control is independent of the product.

## Remaining acceptance work

Recover the inputs in JMax, including a near-pole case, and reject invalid projections. Link frequency, the Smith plane, the sphere, net power and the uncertainty region by sample identity. Verify that changing the selection from each view updates the other views, including at zero incident power. Compare all limits to this study, replay the exported coordinates and test at phone and desktop widths.
