# Scientific computing checks

Use JMax 0.1.8 or newer. Run these commands from this directory with Julia, Rscript, GNU Octave and Python 3.11+ on the path. The scripts use the standard libraries. They do not install packages.

```sh
julia --startup-file=no compare-julia.jl "$(command -v jmax)"
python3 compare-references.py "$(command -v jmax)"
```

The first script runs 60 inverses and 60 solves against Julia. The second runs six datasets through five statistics in R and Octave. It also checks five FFT magnitude spectra and four more linear solves in Octave, then compares 19 selections using [the JMax rank rules](../../docs/src/reference/selection.md). Independent checks stop on the first mismatch. See the [coverage table](../../docs/src/reference/parity.md) for versions and tolerances.

[Development checks](./development) cover typed dispatch in the next compiler revision. They are tracked separately from 0.1.8 results.
