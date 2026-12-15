# Find a transient in a million samples

[Open the study in Studio](https://charlot-lang.dev/studio/?example=transient). The line shows ten oscillations and a sharp pulse. At full scale, several thousand samples may occupy one screen pixel. Use **Max** to select the pulse and read its original value.

| Checkpoint | Expected result |
|---|---|
| First sample | 0, amplitude 1 |
| Highest amplitude | 3.996076344853946 at sample 501,237 |
| Lowest amplitude | Approximately −1 at sample 955,044 |
| Six presses of + at the peak | 245 samples, from 501,115 through 501,359 |
| Pan right once from that view | Peak leaves the window. Visible maximum moves to 501,238. |

## Inspect the source

The example runs automatically. For an existing line chart, open **Figures** and choose **Explore samples**. Studio opens this view automatically for lines with at least 50,000 samples. Choose **Standard chart** to return to the original controls.

- Click or drag inside the graph to pick a nearby source sample. In a dense region, enter an exact offset in **Sample** and choose **Go**. Indices start at zero. If the offset lies outside the window, Studio moves the window to include it.
- With the graph focused, use the arrows for one sample, Page Up or Page Down for a tenth of the visible count and Home or End for the endpoints of the entire series.
- **+** and **−** change the window by a factor of four around the selection. The side arrows move by half a window. **Reset** or the 0 key restores the full range.
- **Min** and **Max** find the visible extrema of the chosen series. **Table** shows up to five neighboring source rows with column and row headers. Choose a row or use the arrow keys to move the selection. Repeated horizontal coordinates retain distinct sample numbers.
- The marker and table use the original numbers. To draw a large line, Studio partitions the current window in source order. It retains each group's endpoints and both extrema of every coordinate before joining them in the original order. This preserves isolated extremes. It can still hide fine structure within a group. Zoom in before estimating pulse width or phase.

## Export the window

SVG, PNG and PDF redraw the visible range on a white background without the selection marker. The sample range in the footer is inclusive. The single-series PDF is 720 × 432 points. It uses vector lines and selectable text for the study. Labels outside the built-in font's encoding trigger a raster fallback. PNG is 3,600 × 2,160 pixels, sufficient for 360 pixels per inch at a width of ten inches. Multiple series add space for the legend.

[Full SVG](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/studio-a9926c074714/publication-1350-full.svg) · [Peak detail in PDF](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/studio-a9926c074714/publication-390-zoom.pdf) · [Two series with units in PNG](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/studio-a9926c074714/publication-390-units.png)

## Reproduce the checks

[Source and replay instructions](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/million) · [Measured outputs](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/studio-a9926c074714) · [Manifest](https://github.com/openIE-dev/jmax/blob/main/conformance/publication.json)

The independent loop evaluates `cos(i/16000) + 3 exp(−|i−501237|)` at every index and compares it with the Rust kernel compiled to WebAssembly. The largest observed absolute error was 7.11 × 10⁻¹⁵ against a 2 × 10⁻¹³ limit. This is a synthetic signal. No instrument data or sensor accuracy is implied.

| Chromium viewport | Open to chart | Six zoom events, range | Used JS heap after resize |
|---|---:|---:|---:|
| 390 × 844 | 1,622 ms | 16.5–34.4 ms | 39.9 MiB |
| 1350 × 944 | 1,124 ms | 27.6–34.7 ms | 43.6 MiB |

Both runs used headless Chromium on a Mac15,14 with 256 GiB RAM. The narrower viewport simulates phone layout on that same computer. Each zoom time includes dispatch and two animation frames. The heap sample excludes other browser processes and is neither total memory nor peak usage. These are single observations. They are unsuitable for comparing hardware or setting a latency guarantee.

The [tracker](./completion.md#track-m) credits this Studio line-chart workflow once. Native installers, other chart types and interactive 3D volume rendering have separate coverage.
