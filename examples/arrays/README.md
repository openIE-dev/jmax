# Receiver calibration across bands, times and stations

Use [Studio](https://charlot-lang.dev/studio/?example=bands) or JMax 0.1.19. The 24 readings are illustrative. They represent milliwatts in three frequency bands, sampled four times at each of two receivers. Calibration multiplies each band by its own dimensionless gain.

From this directory, with JMax on the path, run the example and the complete comparison.

```sh
jmax run bands.jm
python3 verify_019.py "$(command -v jmax)" --save report.json
```

For a historical replay on 0.1.18, use `verify.py`. The Python 3.11+ verifier uses only the standard library. You can pass the full path to jmax.exe on Windows. The pinned reference came from Julia 1.11.9. Regenerate it separately for comparison.

```sh
julia --startup-file=no reference.jl > rerun.csv
diff -u reference.csv rerun.csv
```

Each reference row after the version contains the name, shape and linear values separated by semicolons. An empty shape denotes rank zero. An empty value list denotes a zero-length array. The verifier requires exact shape, rank, order and element equality for these fixtures. It checks 47 fresh and repeated scripts yielding 53 arrays and 19 rejected inputs. The comparisons span scalars through six axes and a rank-16 boundary case.

Check the [array guide](https://openie-dev.github.io/jmax/reference/arrays.html) for axis alignment and limits. Compare with the [Julia array manual](https://docs.julialang.org/en/v1/manual/arrays/). JMax uses zero-based indices and half-open slices. Use the same axis lengths on both sides. The axes in a Julia permutation are one higher than the corresponding JMax indices.
