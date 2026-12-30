# Receiver calibration across bands, times and stations

Use [Studio](https://charlot-lang.dev/studio/?example=bands) or JMax 0.1.31. The 24 readings are illustrative. They represent milliwatts in three frequency bands, sampled four times at each of two receivers. Calibration multiplies each band by its own dimensionless gain.

From this directory, with JMax on the path, run the example and the complete comparison.

```sh
jmax run bands.jm
python3 verify_031.py "$(command -v jmax)" --save report.json
```

For a historical replay on 0.1.18, use `verify.py`. For 0.1.19, use `verify_019.py`. For 0.1.30, use `verify_030.py` and `verify_writes_030.py`. For 0.1.29, use `verify_029.py` and `verify_writes_029.py`. For 0.1.28, use `verify_028.py` and `verify_writes_028.py`. For 0.1.27, use `verify_027.py` and `verify_writes_027.py`. For 0.1.26, use `verify_026.py` and `verify_writes_026.py`. For 0.1.25, use `verify_025.py` and `verify_writes_025.py`. For 0.1.24, use `verify_024.py` and `verify_writes_024.py`. For 0.1.23, use `verify_023.py` and `verify_writes_023.py`. For 0.1.22, use `verify_022.py` and `verify_writes_022.py`. For 0.1.21, use `verify_021.py` and `verify_writes_021.py`. For 0.1.20, use `verify_020.py` and `verify_writes.py`. The Python 3.11+ verifier uses only the standard library. You can pass the full path to jmax.exe on Windows. The pinned reference came from Julia 1.11.9. Regenerate it separately for comparison.

```sh
julia --startup-file=no reference.jl > rerun.csv
python3 compare_reference.py reference.csv rerun.csv
```

Each reference row after the version contains the name, shape and linear values separated by semicolons. An empty shape denotes rank zero. An empty value list denotes a zero-length array. The verifier requires exact shape, rank, order and element equality for these fixtures. It checks 47 fresh and repeated scripts yielding 53 arrays and 19 rejected inputs. The comparisons span scalars through six axes and a rank-16 boundary case.

Check the [array guide](https://openie-dev.github.io/jmax/reference/arrays.html) for axis alignment and limits. Compare with the [Julia array manual](https://docs.julialang.org/en/v1/manual/arrays/). JMax uses zero-based indices and half-open slices. Use the same axis lengths on both sides. The axes in a Julia permutation are one higher than the corresponding JMax indices.

## Indexed writes and shared views

Open [Repair readings](https://charlot-lang.dev/studio/?example=repair) or run `jmax run repair.jm`. Inspect the second band before and after two corrections. The [guide](https://openie-dev.github.io/jmax/reference/arrays.html#repair-readings-without-losing-the-original) explains value copies, aliases and live iteration.

```sh
python3 verify_writes_031.py "$(command -v jmax)" --save updates.json
julia --startup-file=no updates.jl > rerun.txt
octave-cli -qf --no-history updates.m >> rerun.txt
python3 compare_reference.py updates.txt rerun.txt
```

The Python verifier compares both fresh and ordinary notebooks with the captured values in `updates.txt`. It exercises nine studies, twelve rejected assignments and three function writes on 0.1.31. The last three commands independently recreate the captured values with Julia 1.11.9 and GNU Octave 11.1.0. Compare both the values visited and the final stored vector.
