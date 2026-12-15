# Nested station readings across file formats

This is the independent reference for E03. Run it with Python 3.12 and PyArrow 19.0.1 in an empty working directory. Use a new output directory because the generator replaces files with the same names.

```sh
uv run --python 3.12 --with pyarrow==19.0.1 python reference.py reference
uv run --python 3.12 --with pyarrow==19.0.1 python reference.py reference --check-only
```

The six rows distinguish a null record from a record with two null fields. Samples include a missing list, an empty list, a list containing a single null, and numbers interleaved with a null. The labels distinguish null, an empty string and the literal text “null”. One label includes punctuation, a newline and Unicode. The last two look alike but have different Unicode code points.

| File | Contract |
|---|---|
| stations.json | A document with ordered columns, units, source metadata and rows |
| stations.csv | A header and one JSON value per cell, escaped using CSV quoting |
| stations.schema.json | Required CSV companion with the schema ID, ordered columns, source and units |
| stations.arrow | Arrow IPC file with nested field metadata and a non-nullable station identifier |
| stations.parquet | The same Arrow schema, with two rows per row group in the reference writer |

Both nested measurement fields carry mW. Preserve the source label and station identifiers exactly. The eight negative cases cover duplicate keys, nonfinite numbers, CSV width errors, quoting, repeated headings and truncated binary inputs.

## Acceptance still open

These checks validate the Python reference. JMax still needs to import each representation, export it again and reject malformed inputs without partial results. Run the second command against each independent export directory. Also check that JMax can read the output of each other format and preserves nulls, nested shape, field metadata, units and strings. CSV without the companion file cannot claim this result.

## Rust binary comparison

With Rust 1.100 and uv, run `sh run.sh` from this folder to regenerate the reference, convert Parquet to Arrow IPC and Arrow IPC to Parquet, then verify both files independently with PyArrow. The script writes into reference/ and probe/. Use a fresh copy of the example.

With parquet 54.3.1, using the batch schema directly lost the source label and schema ID. The example uses the Parquet reader's file schema to reconstruct each batch before writing Arrow IPC. It checks the schema against the independently generated Arrow input. This standalone probe exercises this six-row example with uncompressed data. The JMax CLI, CSV and JSON paths still require integration.
