# Streaming query reference

E05 remains open. These records establish what a local SQLite database returns for the same rows as a typed CSV export. They measure the reference side only.

## Reproduce the cases

Use Python 3.11 or newer with SQLite in a fresh directory. Allow at least 2 GiB of free space. Both datasets contain a station identifier with leading zeroes, a nullable power reading, a sequence key and a long quoted field. The larger file has 64 times as many rows as the smaller one.

```sh
python3 stream.py small --rows 8192
python3 stream.py full
```

Compare each generated `reference.json` with [small.json](small.json) or [full.json](full.json). The SQLite version can differ. The selected fields, counts and hashes must agree. Queries cover numeric boundaries, disjunctions, null tests, negative readings, empty output and reordered columns. SQLite uses `ORDER BY seq` as an independent check on source order. Each digest covers one compact JSON array per row, followed by a newline. The generator holds a single record while emitting the CSV and streams SQLite results into SHA-256.

## Completion criteria for JMax

Run a published native executable on both input files. Require all five ordered results to match SQLite at both sizes, including numeric types and missing cells. Measure the child process separately from input generation and output verification. On Linux, enforce a 128 MiB address-space limit and record peak resident memory per query. The 565,160,097-byte source must exceed that limit. Reject malformed records and unsupported operations without replacing existing output. Include the binary hash, platform, limits and observed results in the release evidence before crediting E05.
