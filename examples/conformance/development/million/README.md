# One million samples in Studio

The first run established the numerical and browser baseline for testing large line charts. It uses a synthetic carrier and a single sharp transient.

## Numerical target

For each integer i from 0 through 999,999, evaluate cos(i/16000) + 3 exp(−|i−501237|). [The JMax script](signal.jm) uses exact integer grids. [The independent calculation](measure.mjs) runs the same study with a scalar JavaScript loop and compares every returned sample. The absolute tolerance is 2 × 10⁻¹³. The maximum occurs at sample 501,237 and the minimum at 955,044. [Kernel results](kernel.txt) include elapsed time on one host. Timing is descriptive.

Use Node.js from this directory. Check the downloaded SHA-256 hashes against the [published module record](../smith/studio.txt) before executing the loader.

```sh
curl -fsSLo kernel.mjs https://charlot-lang.dev/wasm/jmax_wasm.0c0263dc3f43.js
curl -fsSLo jmax_wasm_bg.wasm https://charlot-lang.dev/wasm/jmax_wasm_bg.9e605a061182.wasm
shasum -a 256 kernel.mjs jmax_wasm_bg.wasm
node measure.mjs
```

## Browser baseline

The archived check used `node baseline.mjs` with Playwright and Chromium installed. It opens a clean [Studio](https://charlot-lang.dev/studio/) session at 390 and 1350 pixels. It loads the script into the editor, runs the study, reads the actual plotted polyline and downloads SVG. [Observed results](browser.jsonl) were collected using Studio revision `bf502d9c9aee`. A later deployment can change the results.

Both widths preserved the transient. The graphs used 619 and 1,028 vertices respectively. The SVG included the chart title. The graph lacked keyboard focus and an SVG description. The figure panel exposed no data table and its only chart download was SVG.

## Completion checks

- Navigate all one million original samples by keyboard and pointer. Compare exact values at the edges, at the transient and at off-screen indices. Repeat after zoom, pan, reset and resize. Confirm that visible extremes survive reduction in each viewport.
- Expose a keyboard-accessible table of the original samples with headers, units, sample numbers and a direct jump to any row. Check that selection follows the graph in both directions.
- Verify the physical output of SVG, PNG and PDF. Inspect text, axes, units, clipping, background, resolution and preservation of the transient at both widths. Compare exports at full range and at a narrow zoom.
- Record interaction time and memory on identified hardware. Exercise flat, irregular and repeated coordinates, multiple series and invalid data. See the [tracker](https://openie-dev.github.io/jmax/reference/dashboard.html) for credit.

## Replay the current interface

The baseline files document the earlier chart. Use `run.mjs` for the current interface. In a fresh copy of this directory, install Node.js, Playwright with its Chromium browser, Python, Pillow, pypdf and Poppler's `pdftoppm`. The checks write their downloads to the current directory. Use a separate folder for archived results.

```sh
npm install --no-save playwright@1.65.2
npx playwright install chromium
node run.mjs
uv run --python 3.13 --with pillow==11.3.0 --with pypdf==6.4.0 python check-figures.py
```

The script opens the public site in two fresh sessions. Set `BASE_URL` to use another deployment. The checks select samples, pan away from the peak, return to it, resize, and test a constant trace and an irregular two-series plot with repeated time coordinates. The latter uses seconds and volts. The export check examines all 18 files, extracts PDF text, renders the six PDF pages and checks margins, ink and landmarks in PDF and PNG. Timings include headless browser scheduling.

[Studio instructions](https://openie-dev.github.io/jmax/reference/publication.html) · [Recorded measurements and original downloads](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/studio-a9926c074714)
