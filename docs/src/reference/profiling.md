# Profile a cell or script

Use **Profile** in [Notebook](https://charlot-lang.dev/notebook/) or in the active code file in [Studio](https://charlot-lang.dev/studio/). A comparison runs in its own browser worker. It leaves the workspace, calculations and visible outputs alone.

## Follow a calculation

1. Download [solar.jmnb](https://raw.githubusercontent.com/openIE-dev/jmax/main/examples/profiling/solar.jmnb) and open it in Notebook. Use a new tab if you have unsaved edits. The data are synthetic.
2. Select **Profile**, leave all cells selected and choose **Compare runs**. The table includes cells 2, 3 and 4. Cell 1 is prose. Cell 3 has its own `fn main()` and cannot supply values to cell 4.
3. Inspect cell 4. **Fresh** runs the prefix that creates the vector, squares it and multiplies its mean by the gain. Sort by **Bytes** to find vector work such as `elem_mul`. **Repeat** runs the same source in the same worker. Look at reused bindings and the remaining operations. A cached expression can disappear from the graph.
4. Open [solar.jm](https://raw.githubusercontent.com/openIE-dev/jmax/main/examples/profiling/solar.jm) in Studio and repeat. A line starting with `# %%` starts a new section. Each row includes earlier sections. Adding row times would count earlier work more than once.
5. Export **CSV** for a spreadsheet or **JSON** for the graph detail. Compare the source, kernel and result fingerprints before attributing a difference to a code change.

Each fresh pass clears the calculation cache. Library loading and worker startup are outside the timing window. A standalone main can bypass reuse. A repeat can be slower. Repeat the experiment under comparable conditions to assess variability. Stop cancels the worker. If a pair fails or the result, variables or figures change, fix the source or select a smaller scope and run again.

## Read the numbers

| Field | Interpretation |
|---|---|
| Elapsed | Browser monotonic time during the instrumented workspace evaluation, including tracing overhead. A zero reading is below clock resolution. |
| Self time | Time attributed to the active graph node, excluding its children and trace bookkeeping. Graph, function and node index identify a row. Visits count actual evaluations. |
| Allocations and bytes | Successful Wasm allocation requests including the full new size of each reallocation. These measure traffic. They cannot estimate peak live memory, JavaScript heap size or GPU memory. |
| Other | Work outside graph nodes, including preparation and result handling, plus omitted nodes. For each counter, displayed rows plus other reconcile to the recorded total. |
| Coverage | At most 16,384 distinct graph nodes are tracked. JSON reports dropped visits and omitted nodes. The table ranks up to 64 nodes retained by self time. Sorting changes only their order. |

## Record energy honestly

By default energy is unavailable. To explore a scenario, enter a positive average power in watts and its source before running. The estimate is watts times elapsed seconds. For example, a 20 W assumption over 50 ms gives 1 J. A zero clock reading cannot support an estimate.

For external data, download **Meter template** after a comparison. Match the instrument window to each UTC start and elapsed time. Record the instrument, measurement boundary and integrated joules for every pass. Keep identifying columns unchanged. If the instrument cannot resolve individual runs, leave the values unavailable. **Import readings** accepts the set together or preserves all previous values. External entries are user supplied. The browser cannot attest to instrument calibration, isolation or clock alignment.

The [example and checks](https://github.com/openIE-dev/jmax/tree/main/examples/profiling) include simulated readings only. For native package dispatch and timing see [Typed packages and profiling](./composition.md).

## Compare several exports offline

Run [compare.py](https://github.com/openIE-dev/jmax/blob/main/examples/profiling/compare.py) with two or more independent JSON files from the same experiment. It checks the kernel, source, results and energy basis before reporting medians and median absolute deviations by pass. A repeated run ID is rejected. A reading below clock resolution suppresses the time summary for that pass.
