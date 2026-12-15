# Compare fresh and repeated execution

Open solar.jmnb in [Notebook](https://charlot-lang.dev/notebook/) or paste solar.jm into a code file in [Studio](https://charlot-lang.dev/studio/). Choose **Profile** and **Compare runs**. Follow the [measurement guide](https://openie-dev.github.io/jmax/reference/profiling.html) for cell scope, coverage and energy boundaries. These vectors are synthetic. The gain illustrates arithmetic and is not a calibrated solar conversion.

To check the browser kernel independently, use a current Node release and run these commands from this folder in a scratch copy.

```sh
curl -fsS https://charlot-lang.dev/wasm/jmax_wasm.js -o kernel.mjs
curl -fsS https://charlot-lang.dev/wasm/jmax_wasm_bg.wasm -o jmax_wasm_bg.wasm
node verify.mjs
```

The test needs solar.jmnb and solar.jm beside verify.mjs. It checks the squared vector mean against the closed-form sums of integers and squares, then matches the source scopes in both editors. It compares ordinary and profiled calls, exercises a nested function, overflows the displayed node table and verifies recovery after an invalid program. Download both files from the same revision. To check the recorded browser evidence offline, run `python3 conformance/track.py --check` at the repository root. The example meter rows are simulated.

## Compare independent repeats

Export JSON after each new **Compare runs** operation. On Python 3.11 or newer, run the following command with your filenames.

```sh
python3 compare.py first.json second.json third.json > summary.json
```

The tool checks the counters and requires distinct run IDs, a common kernel, the same selected cells, matching source and result fingerprints and consistent energy sources. It reports the median and median absolute deviation (MAD) for each pass in milliseconds. One sample cannot provide a spread. Any unresolved clock value suppresses the time summary for that pass. MAD describes variation in this sample. A small difference alone does not establish a speedup. Keep browser, hardware, load and instrument conditions comparable. Exported data are not authenticated.
