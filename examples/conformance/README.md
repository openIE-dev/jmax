# Scientific computing checks

Use JMax 0.1.9 or newer. Run these commands from this directory with Julia, Rscript, GNU Octave and Python 3.11+ on the path. The scripts use the standard libraries. They do not install packages.

```sh
julia --startup-file=no compare-julia.jl "$(command -v jmax)"
python3 compare-references.py "$(command -v jmax)"
```

The first script runs 60 inverses and 60 solves against Julia. The second runs six datasets through five statistics in R and Octave. It also checks five FFT magnitude spectra and four more linear solves in Octave, then compares 19 selections using [the JMax rank rules](../../docs/src/reference/selection.md). Independent checks stop on the first mismatch. See the [coverage table](../../docs/src/reference/parity.md) for versions and tolerances.

Run the [typed dispatch checks](./development) with Julia and the supplied WebAssembly checks with Node. On Linux with GNU time installed at `/usr/bin/time`, use `python3 compare-iteration.py "$(command -v jmax)"` to compare loop outputs and the peak resident memory of 1,000 and 1,000,000 iterations. Each check permits less than 4 MiB growth for the larger input. A packed million-element input of 64-bit values would require 8,000,000 bytes before overhead.
