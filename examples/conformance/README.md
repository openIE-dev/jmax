# Scientific computing checks

Use JMax 0.1.10 or newer. Run these commands from this directory with Julia, Rscript, GNU Octave and Python 3.11+ on the path. The scripts use the standard libraries. They do not install packages.

```sh
julia --startup-file=no compare-julia.jl "$(command -v jmax)"
julia --startup-file=no compare-spectrum.jl "$(command -v jmax)"
python3 compare-references.py "$(command -v jmax)"
```

The first script runs 60 inverses and 60 solves against Julia. The second checks singular values, ranks, pseudoinverses and all four Moore–Penrose identities in 75 cases. The Python script runs six datasets through five statistics in R and Octave. It also checks five FFT magnitude spectra and four more linear solves in Octave, then compares 19 selections using [the JMax rank rules](../../docs/src/reference/selection.md). Independent checks stop on the first mismatch. See the [coverage table](../../docs/src/reference/parity.md) for versions and tolerances.

Run the [typed dispatch checks](./development) with Julia and the supplied WebAssembly checks with Node. On Linux with GNU time installed at `/usr/bin/time`, use `python3 compare-iteration.py "$(command -v jmax)"` to compare loop outputs and the peak resident memory of 1,000 and 1,000,000 iterations. Each check permits less than 4 MiB growth for the larger input. A packed million-element input of 64-bit values would require 8,000,000 bytes before overhead.

## Replay the Lean corpus

Use Python 3.11+ with checks enabled, JMax 0.1.10 and Lean 4.36.0 on the path.

```sh
python3 check-lean.py "$(command -v jmax)" proof.json
```

The script compares the syntax trees of the twelve fixed polynomial claims with the generated theorem statements, then runs Lean with warnings treated as errors. Six claims must pass and report their axiom dependencies. For the six false claims JMax returns an integer counterexample before calling Lean. The script independently evaluates both sides under that assignment and runs Lean on each rejected claim too. A tactic failure alone gives no credit. See the [release record](../../conformance/evidence/0.1.10/proof.json) for the inputs, binary digest, Lean version, exact source and results.

## Measure peak memory without a Python parent

From a disposable directory containing the Linux x86-64 `jmax` executable, run `bash /path/to/measure-rss.sh`. Columns are workload, range length, peak resident memory in KiB, and result. The workloads are generator (`g`), loop (`i`) and filtered comprehension (`c`). The script creates small temporary files in the current folder.

## Linux installation and upgrade

On each native Linux architecture, put the original package and SHA256SUMS from each release under `0.1.9/` and `0.1.10/`. Include the 0.1.9-1 package and its separate `.deb.sha256` in `0.1.9/`. Place the matching Linux .tar.gz from 0.1.10 beside its package in `0.1.10/`. Use Bash and Docker 29 or newer. The script checks the downloads, starts clean containers with networking off, and exercises the package manager, replay and removal. The release logs include image digests. The default image tags may receive updates.

```sh
bash check-linux.sh
```

To reproduce the revised files, use a separate folder with both original 0.1.9 packages and their original SHA256SUMS. Run [the packaging script](../../packaging/debian-0.1.9-1.sh) from that folder. Compare the generated files with the published digests. The same packages were produced with dpkg-deb 1.22.6 on ARM64 and 1.23.7 on amd64.
