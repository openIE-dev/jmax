# Move a numerical study into JMax

Use the Rust companion to translate a reviewed study without starting the source runtime. Inspect its JSON report before running JMax. This example tests whether a 192-byte alert with four repair frames meets a 99% decode target.

```sh
cargo build --release --locked
tool=target/release/jmax-migrate
"$tool" matlab cases/matlab/recover.m > report.json
python3 -c 'import json; print(json.load(open("report.json"))["target"]["artifact"])' > recovered.jm
jmax run recovered.jm

"$tool" r cases/r/slope.R cases/r/data.json > regression.json
python3 -c 'import json; print(json.load(open("regression.json"))["target"]["artifact"])' > model.json
jmax lm model.json

"$tool" octave cases/octave/ceiling.m
"$tool" julia cases/julia/deadline
"$tool" wolfram cases/wolfram/rms.wl
```

Run `"$tool" matlab cases/matlab/reject.m`. Exit 1 returns an `unsupported` list with file, one-based line and byte column, and a reason. The converter omits the complete target if any statement fails. Each rejected statement reports the first problem it encounters. Correct the source and rerun. Exit 2 means invalid arguments.

## What changed the decision

Assume perfect pooling and 80% frame reception. With independent frames, any three of seven recover the payload with probability 0.995328. Suppose 20% of offers instead see whole bursts survive or fail independently, each with probability 0.8 of survival. The marginal probability for each frame stays fixed.

| Study | Probability of decoding | Meets 99% |
|---|---:|---|
| Three frames then four | 0.9882624 | No |
| Two, two, two, one | 0.9908224 | Yes |

The second plan needs any two whole bursts. It adds two wakeups and gaps. Both cases assume all frames fit the deadline, zero common outages and a shared decoder. These synthetic probabilities give no field or carrier performance evidence. The `deadline` project separately models imperfect transfer under independent reception. The regression inputs are synthetic radio energy observations.

## Conversion contract v1

Use small, trusted, valid programs with finite real results and operations that agree with binary64. Inputs are limited to 64 KiB each. Output is a portable request for `run` or `lm`. The importer never invokes a shell or runs customer code.

- Octave and MATLAB use one scalar assignment per line. Julia takes a directory containing only `main.jl` and a `Project.toml` with a `name = "Example"` line. Bindings are single assignment and the final value is returned. Use decimal points in Julia for floating arithmetic. Integer overflow, package activation and arbitrary script side effects are outside scope.
- Use simple ASCII names, decimal numbers, parentheses, arithmetic, single powers, `sqrt`, `abs`, `exp`, `log10`, and `sum` of an inline comma-separated list. Octave and MATLAB also accept `mean`. Numeric literals convert to floating point so fractions survive integer division. Limits include 128 assignments, 512 bytes per statement and 24 nested expressions. Rewrite indexing, loops, complex arithmetic and matrix operations explicitly in JMax.
- Wolfram input is a single numeric expression with explicit multiplication. The supported heads are `Sqrt`, `Abs`, `Exp`, `Log10`, `Mean` and `Total`. Exact symbolic semantics, assumptions and arbitrary precision require separate review.
- R accepts one formula over complete, equal-length numeric JSON columns with an intercept, `+` and two-way `*` or `:` terms. Use 3 or more rows and up to 32 columns. Check rank and fit diagnostics in JMax. Factors, missing values and transformations need a separate model specification.

## Reproduce the checks

Use JMax 0.1.33, Python 3.10+ and a Rust toolchain supporting lockfile v4. Run `cargo test --locked` and `python3 replay.py target/release/jmax-migrate /path/to/jmax > replay.json`. The script exercises five failures before eleven valid conversions. It checks coefficient names, coefficients, fitted responses, arithmetic controls and exact erasure counts with absolute and relative tolerance 1e-11. Each host reuses the same frozen reference outputs.

[Inspect the raw records](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/migrate-0.1.0). To regenerate `refs.json` run `python3 references.py > candidate.json` from this directory with Julia 1.11.9 on PATH and `IMAGE` set to a local Docker image containing R 4.5.2 and GNU Octave 11.1.0. Review the fixed sources first. This separate command executes them. MATLAB scripts were cross-checked in GNU Octave and against arithmetic controls. Wolfram expressions used independent arithmetic controls. Native MATLAB and Mathematica comparisons remain outstanding.
