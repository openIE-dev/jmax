# Shape checks for scientific datasets

These independent reference programs establish inputs and expected values for E04. JMax 0.1.22 does not yet support these formats through `transcode`.

Each file carries four named binary64 arrays with 64 elements in total. At zero-based coordinates `(i,j,k,l)` the value is `i + 10j + 100k + 1000l - 3.25`. Omitted coordinates contribute zero. This makes a swapped axis visible even when the file contains every original number.

| Name | Dimensions in the logical dataset | Failure exposed |
|---|---|---|
| gain | 2 × 3 | Row and column order |
| power | 3 × 2 × 4 | Three-axis permutation |
| sweep | 2 × 1 × 5 | Squeezed middle dimension |
| cube | 2 × 3 × 1 × 4 | Higher-rank indexing and precision |

## Reproduce the independent run

Use an empty directory with these scripts. The run used GNU Octave 11.1.0, R 4.5.2 and Python 3.12 with the package versions below. The reference generator refuses to replace an existing directory. The optional write steps create additional files there.

```sh
uv venv --python 3.12
uv pip install numpy==2.2.4 scipy==1.15.2 h5py==3.13.0 netCDF4==1.7.2 rdata==1.0.0 pandas==2.2.3
.venv/bin/python dataset.py generate fixture
.venv/bin/python dataset.py check fixture
(cd fixture && Rscript --vanilla ../reference.R --write)
(cd fixture && octave-cli -qf --no-history ../reference.m --write)
.venv/bin/python dataset.py reverse fixture
```

Octave reads the ordinary HDF5 arrays with reversed storage dimensions. The check asserts the raw dimensions before permuting the coordinates. The reverse check opens Octave's HDF5 groups and restores the declared logical order. SciPy and netCDF4 exchange classic and 64-bit offset files. R and Python exchange XDR data using an RDS list and an R workspace. The [recorded run](results.txt) also includes negative tests for five kinds of corruption.

## Outstanding acceptance

JMax must read the independent inputs and write files that the independent readers accept, including dimensions, names, precision and coordinates. For an export directory, run the check command and both reference scripts without `--write`. Reject truncated inputs, invalid dimensions and unsupported variants cleanly. Test recovery after each error. Document each supported variant and exclusion.

The reference covers uncompressed level 5 MAT, Octave's compressed MAT, ordinary HDF5 datasets and the Octave layout, NetCDF classic and 64-bit offset, and the R encodings above. It provides no coverage for MATLAB v7.3 conventions, arbitrary HDF5 filters, NetCDF-4 groups, complex or sparse matrices, user-defined R classes or executable objects.
