# Native range sums

The development build at Rust commit `942085ef784fa6f65e4cca7a8c8d0a5328f11b62` prepares a short sequence of scalar operations once per range. The old interpreter repeatedly walked the graph and looked up values by node number. Both paths evaluate terms in source order and use the same compensated summation. Each sample still spends one iteration. The optimized path handles unfiltered scalar sums over integer ranges with supported arithmetic and elementary functions. Larger graphs, integer arithmetic, filters, general loops and WebAssembly keep the ordinary evaluation path.

## Repeated edits on Linux x86-64

The second run of the [frozen protocol](https://github.com/openIE-dev/jmax/tree/5affd747f2515c8d05f41d96445575f8dc6ed32f/examples/conformance/performance) compares the released JMax 0.1.33 binary with this development build on one Ryzen AI Max+ 395 CPU. Median warm times are in milliseconds. Speedup is the reciprocal of the median paired time ratio across eleven rounds. Because each pair is measured within a round, this differs from dividing the table's two independent medians.

| Study | 0.1.33 | Preview | Paired speedup | Julia | R | Octave |
|---|---:|---:|---:|---:|---:|---:|
| Solar yield | 0.564 | 0.056 | 9.79× | 0.219 | 0.046 | 0.062 |
| Tone projection | 2.533 | 0.211 | 11.66× | 0.379 | 0.159 | 0.157 |
| Delivery | 3.062 | 0.233 | 14.10× | 0.259 | 0.201 | 0.064 |
| Variance | 6.542 | 0.505 | 13.10× | 0.261 | 0.127 | 0.082 |

R remained faster on every warm task. GNU Octave was faster on three. Julia was faster on variance. The preview had the lowest time to first answer in these four cases. The comparison includes expression parsing, evaluation and text transport. It covers these workloads on one shared host. Machine noise, expression choices, runtime options and data sizes affect the ranking. Native MATLAB, Mathematica, accelerators and browser performance have separate acceptance requirements.

The preview passed all 16 time and memory limits and all 5,500 answers matched analytic controls. On each of Linux x86-64 and macOS arm64, a separate test compared all 399 session replies with that platform's 0.1.33 executable. It checked 388 successes, 11 errors and recovery. This checks each platform against its own release. It does not imply identical transcendental rounding across platforms.

Both development binaries still report `jmax 0.1.33`. Use the SHA-256 hashes in the two differential records to distinguish them from the published release. The preview earns no additional completion credit.

## Check the data

Use Python 3.11 or newer. From this directory, recompute the timing decision and compare it with the [saved report](report.json).

```sh
python3 ../../performance/gate.py raw.json > replay.json
cmp report.json replay.json
```

The [raw observations](raw.json) identify the engines, binary hashes, worker inputs and machine. The candidate in this run is the development executable. Compare the [separate release results](../../../../conformance/evidence/performance-0.1.33/) for the current stable release. To verify a local development binary against an installed release on the same platform, run `python3 differential.py /path/to/stable/jmax /path/to/jmax-preview`. The [Linux](differential.json) and [Apple silicon](mac.json) records give the exact hashes of the binaries tested.
