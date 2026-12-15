# Follow a port through a frequency sweep

[Open the study in Studio](https://charlot-lang.dev/studio/?example=smith-power) · [Download the script and reference values](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/smith)

At 972 MHz the trace crosses the unit circle. Nominal net power is zero. With 100 mW incident and a reflection error bounded by 0.05, the actual net power could be anywhere from −10.25 to 9.75 mW. A single line on a Smith chart hides that sign change.

The nine samples in this example are synthetic. They illustrate a one-port measurement with a real reference impedance. The new controls run in the Studio WebAssembly kernel.

## Inspect the same sample in each view

1. Select **Smith power** in Examples. Open **Figures**. The initial marker selects the smallest reflection magnitude. Use the arrow keys on the slider to move one sample at a time.
2. Select sample 7 on the trace or click its point on the power chart. The amber boundary encloses the possible reflection coefficients. Cyan shows net power. The dashed line shows incident power. Amber bars bound each sample separately.
3. Choose **Sphere**. Drag to rotate or select a point to move the marker. Nested contours show how the error disk projects, including on the far hemisphere.
4. Choose **4D · f × P**. Both axes show lifted, dimensionless coordinates. The physical values remain available below. Use the selector to compare any pair of the five lifted coordinates.
5. Select **CSV** to save every sample, the transform scales and both sets of coordinates. The figure download button saves the current view as SVG.

## Use your own measurements

```text
# Synthetic one-port sweep. Each radius bounds the complex reflection error.
let gamma = [[-0.15,0.2],[-0.3,-0.4],[0,0],[0.15,-0.2],[0.4,0.3],[0.6,0.25],[0,1],[0,1.25],[0,-0.05]]
let freq = qty([701,715,755,830,860,915,972,990,999],"MHz")
let incident = qty([20,5,4,80,0,60,100,8,50],"mW")
let radius = [0.05,0.1,0.15,0.3,0,0.1,0.05,0.35,0]
plot smith gamma, freq, incident, radius, title="Port power"
let xyz = smith_sphere(gamma)
inverse_stereographic(xyz)
```

Supply the reflection matrix with one row per sample, then frequency, incident power and disk radius vectors of equal length. Use at most 10,000 samples. Frequencies, incident powers and radii must be nonnegative. Bare vectors are interpreted in Hz and W. For a unit-aware script, specify both frequency and power units. A radius is dimensionless. Use zero for a point with no modeled error. The original `plot smith gamma` and `plot smith gamma, freq` forms remain available.

Each disk gives a deterministic bound. For magnitude m and radius e, the extreme magnitudes are max(0, m − e) and m + e. With incident power P, net power equals P(1 − m²). The largest magnitude therefore gives the smallest net power. Negative results indicate net power flowing out of the port. This calculation includes no assumptions about error distributions, calibration drift or power uncertainty.

## Recover the coordinates

`stereographic(x)` takes a nonempty real vector or a rectangular matrix of row vectors. For q = x·x the lift is (2x/(1+q), (1−q)/(1+q)). A matched load maps to the north pole on the ordinary sphere. `inverse_stereographic(y)` accepts unit vectors with squared norm within 10⁻¹² of one. It rejects the south pole. The southern hemisphere uses a scaled inverse to avoid cancellation when the final coordinate rounds to −1.

For the extended study the input vector is (Re Γ, Im Γ, normalized frequency, normalized incident power). The five CSV columns `s0` through `s4` retain the entire lift. A single two-axis projection cannot uniquely recover the original sample. Read all five columns from each row and run `inverse_stereographic`. For example, the following expression returns the original four coordinates up to floating-point roundoff.

```text
let point = [0.15,-0.2,-20.0/149.0,0.8]
inverse_stereographic(stereographic(point))
```

The first two recovered values give Γ. Multiply the third by `span_hz` and add `center_hz`. Multiply the fourth by `scale_w`. Studio uses the midpoint, half of the frequency range and the largest incident power. A zero scale is replaced by one in SI units. This example recovers 830 MHz and 80 mW. The separate fixed-scale reference in the control files uses 150 MHz. The Studio export records its actual half-range of 149 MHz.
