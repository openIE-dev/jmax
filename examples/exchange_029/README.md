# JMax 0.1.29 file exchange

Move a typed table between CSV, JSON, Arrow IPC and Parquet with `jmax transcode`. Keep units, nested records and missing measurements together.

Download [readings.json](https://github.com/openIE-dev/jmax/blob/v0.1.29/examples/exchange_029/readings.json) and run these commands in a new directory.

```sh
jmax transcode readings.json sample.parquet
jmax transcode sample.parquet sample.arrow
jmax transcode sample.arrow sample.csv
jmax transcode sample.csv recovered.json
```

Each command needs a new output path. The last command reads both `sample.csv` and `sample.schema.json`. Keep these files together when moving the data. The converter refuses to overwrite either destination. The CSV header follows the schema order. Each cell contains one JSON value with standard CSV quoting. This lets the text `"001"` keep its leading zeros and distinguishes a missing value (`null`), an empty string (`""`) and the literal string `"null"`. Ordinary CSV imports in Studio use a separate format.

The six rows include one absent record and another record with two missing fields. Inspect the `samples` entries in the recovered document. An absent list, an empty list and a list with a single missing element have different meanings. The first sample retains its milliwatt unit in the field metadata.

| Representation | Supported data |
|---|---|
| JSON | One object with `metadata`, ordered `fields` and an array of `rows`. Each record includes every key, including missing values. |
| CSV | The same schema in a companion JSON file without `rows`. The CSV stores only column headings and values. |
| Arrow | IPC file with schema and field metadata. Batches are combined in file order. |
| Parquet | Arrow-compatible columns. Reads include Snappy and uncompressed inputs. Round trips preserve logical values and metadata. Compression, page boundaries and row group sizes can change. |

### Schema and limits

Each field has a unique `name` among its siblings, a `type`, a boolean `nullable` and optional string-to-string `metadata`. Store a unit such as `mW` under the key `unit`. A list has one child field in `children`. A struct has a nonempty ordered list of children. Use `bool`, `utf8`, `int32`, `int64` and finite `float64` for leaves. Use `int64` for large integer identifiers. Integer literals outside ±2⁵³ are rejected for `float64`.

The native command accepts regular files up to 32 MiB, 100,000 rows, 256 fields across 12 levels, and one million value slots. Null struct children still occupy slots. Decoded strings and field names in binary input have a separate 32 MiB budget. Work on trusted local files. This in-memory command is excluded from the MCP tool list.

Unsupported inputs include Arrow streams, dictionary-typed Arrow fields, timestamps, decimals, maps, unsigned integers and nonfinite numbers. Use `jmax convert` for unit arithmetic. Transcoding preserves the unit label and leaves the measurement unchanged.

## Verify the native executable

Use Python 3.11 or newer in this folder. The portable verifier uses only the standard library. It tests three full cycles, 21 invalid inputs or collisions, successful recovery and exclusion from MCP.

```sh
python3 verify_exchange.py "$(command -v jmax)"
```

The independent reference requires PyArrow 19.0.1. It writes fresh fixtures in a temporary directory, runs the executable on each ordered pair, reads the output and compares the canonical document with the original. The saved file records the executable SHA-256 and one digest per conversion. It checks the decoded document, so field order, metadata and signed zero matter.

```sh
uv run --python 3.12 --no-project --with pyarrow==19.0.1 python reference.py "$(command -v jmax)" --save results.json
```

The two test schemas, an empty table and the multi-batch input exercise 64 conversions. The historical [development example](../conformance/development/interchange/) used a station-specific schema. This release uses recursive field descriptions for tables with different columns.
