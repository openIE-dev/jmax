# Compose two packages and measure dispatch

[Download the signed project examples](./projects.md) for stable 0.1.33 and preview 0.1.34-rc.5. Choose the **composition** directory under your exact runtime version. The original catalog accepts stable releases only. The preview examples use separate sample keys and an exact version pin.

How much does the power delivered by a solar installation change when both the panel output and inverter efficiency vary? A dual number stores a value and its derivative. One pass through the calculation gives the net power and its sensitivity to a normalized input.

This simulated study uses two local packages. The first defines a dual number, multiplication and addition. The second uses those operations in three overloads of the same function. JMax calls them through named functions. Julia defines a Number subtype and overloads arithmetic operators.

## Run the study

Install [jmax-pkg 0.2.0](https://github.com/openIE-dev/jmax/releases/tag/pkg-v0.2.0) and [stable JMax 0.1.33](../install.md) for the same platform. Compare the SHA-256 of each archive with its release checksums. Put both executables on your PATH. Start in the composition directory for your version.

```sh
engine="$(command -v jmax)"
jmax-pkg lock plant catalog/registry catalog/trust.json "$engine"
jmax-pkg run plant catalog/trust.json "$engine"
jmax-pkg source plant catalog/trust.json "$engine" combined.jm
jmax-pkg profile plant catalog/trust.json "$engine"
```

On PowerShell set `$engine = (Get-Command jmax.exe).Source`. The project returns **1.0**. The source command verifies the locked project, writes the assembled program to a new file and prints its SHA-256. Compare this hash with source_sha256 in the profile. The profile records call targets, parameter types, a compilation sample, the first evaluation and 31 warm evaluations. Scalar results appear in scalar. Other results use null. The stable field compares each result with the first one.

The example catalog has a disposable publisher key. Review code and trust policies before running or profiling any project. Both commands execute code. Keep trust policy and accepted hashes separate from untrusted inputs. Run `python3 verify_catalog.py` with OpenSSL 3 to check signatures independently. To sign a separate catalog with a fresh demonstration key, run `python3 publish.py /path/to/jmax-pkg new-catalog` and substitute that catalog for both the registry and policy.

## Verify the answer

Net delivery is panel power times efficiency minus auxiliary demand. At the operating point this gives 320 × 0.9375 − 5 = **295 W**. The derivatives per unit input are 2 W for panel power, −1/512 for efficiency and 0.25 W for auxiliary demand. The product rule gives 2 × 0.9375 + 320 × (−1/512) − 0.25 = **1 W per unit**.

| Case | Power argument | Efficiency argument | Net power | Sensitivity |
|---|---|---|---:|---:|
| dd | Dual | Dual | 295 W | 1.000 |
| df | Dual | Float64 | 295 W | 1.625 |
| fd | Float64 | Dual | 295 W | −0.875 |

A plain floating-point argument has zero derivative. The auxiliary demand still changes in every case. Picking the wrong method can produce the right power but the wrong sensitivity.

## Repeat the comparison

Run in a fresh directory containing the example files. Python 3 needs no additional packages. Install Julia 1.11.9 on your PATH or set JULIA to the executable path for the second command.

```sh
python3 check.py "$(command -v jmax-pkg)" "$engine" export
python3 compare.py export measurements
```

The checks run the released JMax executable and the embedded profiler on the same verified source. They inspect the selected signatures, exercise missing and ambiguous calls, reject a revoked package, protect an existing output and recover after an invalid call. The second command runs Julia in a fresh process per case using a local package directory. It writes the first and all warm samples to CSV and summarizes medians in measurements/summary.csv. Compare with reference.csv. Timings vary by machine and load.

## Interpret the measurements

One comparison on the same AMD Ryzen AI Max+ 395 Linux x86-64 host gave the following results for dd_slope. The two runs were sequential. Each warm figure is the median of 31 individual calls.

| Measurement | JMax | Julia 1.11.9 |
|---|---:|---:|
| Cold computation | 129.675 µs | 7,334.871 µs |
| Cold allocation count | 1,027 | 12,775 |
| Cold requested or allocated bytes | 126,176 | 626,944 |
| Warm computation | 7.234 µs | 0.060 µs |
| Warm allocation count | 144 | 1 |
| Warm requested or allocated bytes | 10,027 | 16 |

JMax cold computation sums graph compilation and the first strict interpretation. The profiler uses the companion's embedded compiler and evaluator after checking the locked executable. Warm calls reuse the graph. The Rust meter counts successful global allocator requests, including zeroed allocations and the full new size on reallocation. Julia measures first invocation including specialization and compilation, then uses the same invokelatest boundary on each call. Allocation counts come from Julia GC statistics. Both exclude process startup, package loading, lock verification and report writing.

These counters have different boundaries and include instrumentation overhead. They do not measure peak memory. The warm results identify allocation and dispatch costs worth investigating. This tiny calculation cannot establish a speed ranking for scientific workloads.

## Write a library

Declare a struct or function using the package name followed by two underscores and its exported name. For example, dual__Dual belongs to dual. A library may define multiple methods with distinct parameter types. The compiler checks duplicate signatures, collisions with constructors and repeated field names. The project supplies a single main() function. The companion verifies signed source before checking library declarations. Editing a signed source file requires publishing a new signed artifact and resolving its lock again.
