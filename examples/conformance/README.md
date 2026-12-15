# Scientific computing checks

Use JMax 0.1.13 or newer. Run these commands from this directory with Julia, Rscript, GNU Octave and Python 3.11+ on the path. The complex comparison also requires mpmath 1.3.0. Run Python with assertions enabled.

```sh
julia --startup-file=no compare-julia.jl "$(command -v jmax)"
julia --startup-file=no compare-spectrum.jl "$(command -v jmax)"
python3 compare-complex.py "$(command -v jmax)"
python3 compare-references.py "$(command -v jmax)"
```

The first script runs 60 inverses and 60 solves against Julia. The second checks singular values, ranks, pseudoinverses and all four Moore–Penrose identities in 75 cases. The complex comparison uses Julia and mpmath on 24 inputs. The final Python script runs six datasets through five statistics in R and Octave. It also checks five FFT magnitude spectra and four more linear solves in Octave, then compares 19 selections using [the JMax rank rules](../../docs/src/reference/selection.md). Independent checks stop on the first mismatch. See the [coverage table](../../docs/src/reference/parity.md) for versions and tolerances.

Run the [typed dispatch checks](./development) with Julia and the supplied WebAssembly checks with Node. On Linux with GNU time installed at `/usr/bin/time`, use `python3 compare-iteration.py "$(command -v jmax)"` to compare loop outputs and the peak resident memory of 1,000 and 1,000,000 iterations. Each check permits less than 4 MiB growth for the larger input. A packed million-element input of 64-bit values would require 8,000,000 bytes before overhead.

## Regression against R

Use Python 3.11+ and Rscript with base R. The two comparison programs use fixed local fixtures and require assertions. They report the tested binary hash and R version. [Read the diagnostic limits](../../docs/src/reference/parity.md#regression-models).

```sh
jmax lm lm-example.json
jmax glm glm-example.json
python3 compare-lm.py "$(command -v jmax)"
python3 compare-glm.py "$(command -v jmax)"
```

## Initial values and constrained optimization

Use Python 3.11+ with assertions enabled and JMax 0.1.13. These checks use only the Python standard library. They run the executable you supply and identify it by its SHA-256 digest. The [solver notes](../../docs/src/reference/parity.md#solver-replay) explain the reference solutions and tolerances.

```sh
python3 check-ivp.py "$(command -v jmax)"
python3 check-constrained.py "$(command -v jmax)"
```

## Replay the Lean corpus

Use Python 3.11+ with checks enabled, JMax 0.1.13 and Lean 4.36.0 on the path.

```sh
python3 check-lean.py "$(command -v jmax)" proof.json
```

The script compares the syntax trees of the twelve fixed polynomial claims with the generated theorem statements, then runs Lean with warnings treated as errors. Six claims must pass and report their axiom dependencies. For the six false claims JMax returns an integer counterexample before calling Lean. The script independently evaluates both sides under that assignment and runs Lean on each rejected claim too. A tactic failure alone gives no credit. See the [release record](../../conformance/evidence/0.1.13/proof.json) for the inputs, binary digest, Lean version, exact source and results.

On x86-64 Linux with Docker, repeat the run inside a clean container. Set LEAN_HOME to the Lean 4.36.0 installation directory containing bin/lean. Preload the image named in the script for offline operation.

```sh
bash check-offline.sh "$(command -v jmax)" "$LEAN_HOME" ./check-lean.py
sha256sum proof.json
```

Compare the two proof digests using the same binary and toolchain. The harness also exercises missing and stalled verifiers, checks the exit codes and checks temporary file cleanup.

## Measure peak memory without a Python parent

From a disposable directory containing the Linux x86-64 `jmax` executable, run `bash /path/to/measure-rss.sh`. Columns are workload, range length, peak resident memory in KiB, and result. The workloads are generator (`g`), loop (`i`) and filtered comprehension (`c`). The script creates small temporary files in the current folder.

## Linux installation and upgrade

On each native Linux architecture, put the original package and SHA256SUMS from each release under `0.1.12/` and `0.1.13/`. Place the matching Linux .tar.gz from 0.1.13 beside its package in `0.1.13/`. Use Bash and Docker 29 or newer. The script checks the downloads, starts clean containers with networking off, and exercises the package manager, replay and removal. The release logs include image digests. The default image tags may receive updates.

```sh
bash check-linux.sh
```

To reproduce the historical 0.1.9-1 files, use a separate folder with both original 0.1.9 packages and their original SHA256SUMS. Run [the packaging script](../../packaging/debian-0.1.9-1.sh) from that folder. Compare the generated files with the published digests. The same packages were produced with dpkg-deb 1.22.6 on ARM64 and 1.23.7 on amd64.
