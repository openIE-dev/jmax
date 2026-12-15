# JMax 0.1.29 array exchange

## Scientific datasets

Keep the axes of a receiver sweep intact while moving it between tools. Download [receiver.json](https://github.com/openIE-dev/jmax/blob/v0.1.29/examples/datasets_029/receiver.json). Each of the three frequencies has a power reading for two receivers and one time slot.

```sh
jmax dataset receiver.json sweep.mat
jmax dataset sweep.mat
jmax dataset sweep.mat power.nc --array power
jmax dataset power.nc results.h5
jmax dataset results.h5 study.rds
jmax dataset study.rds study.RData
jmax dataset study.RData power.jm --array power
jmax run power.jm
```

The inventory prints `{"gain":[2,3],"power":[2,1,3]}`. The selection keeps the singleton time axis. In R, `readRDS("study.rds")$power[2,1,3]` returns 60. The generated script binds `data_power` to a JMax array. For multiple arrays, it creates one binding per name and returns the last in alphabetical order. Choose a new output path for each conversion.

| File | Supported storage |
|---|---|
| `.mat` | Little-endian MAT Level 5, real dense double arrays. Accept zlib members and write uncompressed matrices. Excludes v7.3, cells, structs, complex and sparse data. |
| `.h5`, `.hdf5` | Unfiltered binary64 root datasets or Octave matrix groups on input. Write plain root datasets in logical axis order. Octave's raw HDF5 loader displays these axes in reverse order. |
| `.nc` | NetCDF classic CDF-1 and 64-bit-offset CDF-2 input. Write CDF-1 with generated dimension names. No attributes, fill values, unlimited axes or NetCDF-4. |
| `.rds`, `.RData`, `.rda` | XDR versions 2 and 3, plain or gzip input. RDS holds a named list, workspaces hold array bindings. Write uncompressed version 3 lists or version 2 workspaces. Only the dim attribute is supported on arrays. |
| `.json` | `jmax.dataset.v1` with `column-major` order. Every array carries its shape and flat binary64 values. Axis zero varies fastest. |
| `.jm` | Output only. Import the generated script into JMax to compute on the values. |

Only array names, logical dimensions and finite binary64 values travel between formats. Keep units, axis labels and other metadata separately. Use trusted local files up to 32 MiB, 1–128 arrays, ranks 2–16, positive dimensions, at most 262,144 values per array and one million in total. Names start with an ASCII letter and contain up to 63 ASCII letters, digits or underscores. Selection validates the entire input before writing. File conversion is unavailable over MCP.

## Independent readers

Run `python3 verify_datasets.py "$(command -v jmax)"` with Python 3.11 or newer for the portable test. It also evaluates the exported script through the notebook engine.

For the full comparison, use an empty working copy of this folder. The reference run used R 4.5.2, Octave 11.1.0 and Python 3.12. Install the Python libraries into a fresh environment.

```sh
python -m pip install numpy==2.2.4 scipy==1.15.2 h5py==3.13.0 netCDF4==1.7.2 rdata==1.0.0 pandas==2.2.3
python dataset.py generate fixture
python dataset.py check fixture
(cd fixture && Rscript --vanilla ../reference.R --write && octave-cli -qf --no-history ../reference.m --write)
python dataset.py reverse fixture
python compare.py "$(command -v jmax)"
(cd exports/octave.h5 && Rscript --vanilla ../../reference.R && octave-cli -qf --no-history ../../reference.m)
```

Each file carries arrays of dimensions 2 × 3, 3 × 2 × 4, 2 × 1 × 5 and 2 × 3 × 1 × 4. The expected value at zero-based coordinates is `i + 10j + 100k + 1000l - 3.25`. Different axis weights expose ordering mistakes. The exported `dataset-results.json` retains each observed coordinate, reader versions and executable digest.
