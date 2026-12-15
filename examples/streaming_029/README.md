# JMax 0.1.29 streaming queries

## Streaming SQL queries

Download [power.csv](https://github.com/openIE-dev/jmax/blob/v0.1.29/examples/streaming_029/power.csv) and [power.schema.json](https://github.com/openIE-dev/jmax/blob/v0.1.29/examples/streaming_029/power.schema.json) to the same directory. Find readings of at least 8.25 mW from stations other than 003.

```sh
jmax query power.csv selected.csv --sql "SELECT seq, station, mw AS power FROM power WHERE mw >= 8.25 AND station <> '003'"
jmax transcode selected.csv sample.json
```

The query streams five rows and keeps two in source order. The output schema keeps the unit on the renamed column. The station code is text. An unknown measurement passes a filter only if the predicate evaluates to true, for example `mw IS NULL`.

| seq | station | power (mW) |
|---:|---|---:|
| 1 | 001 | 9.25 |
| 4 | 001 | 8.25 |

Use `query` for a single [typed CSV](https://openie-dev.github.io/jmax/reference/cli.html#typed-table-conversion) with its companion schema. For small outputs, `transcode` can export other formats within its own limits. Large outputs can feed another query directly.

- Specify the input filename without its extension after `FROM`. Bare names use ASCII case-insensitive lookup. Double quotes select an exact identifier. Single quotes mark strings. Double an embedded quote to escape it.
- Select `*` or a list of different columns. Use `AS` to rename a column. Filter with comparisons, `AND`, `OR`, `NOT`, parentheses, inclusive `BETWEEN`, `IN`, `IS NULL` or `IS NOT NULL`. Comparisons require compatible types. Use null tests for lists and records.
- The command performs one forward scan. It cannot join, sort, aggregate, run multiple statements or execute database commands. It validates every field, including fields omitted from the output.
- Schema and individual record limits are 256 KiB each. A schema allows 256 fields in total and at most 12 levels of nesting. SQL allows 8,192 bytes, 512 tokens and 32 levels of predicate nesting. There is no whole-file input size or row-count limit on the scan.
- Both destination paths must be new. JMax stages the output in the destination directory, so leave enough disk space for all matching rows. A malformed tail record cancels the write. The command is local to the native CLI and excluded from MCP.

## Reproduce the tests

Run the portable test from this directory with Python 3.11 or newer. For the memory study, use Linux x86-64, SQLite through the Python standard library and at least 2 GiB of free disk space.

```sh
python3 verify_query.py "$(command -v jmax)"
python3 measure.py "$(command -v jmax)"
```

The second command regenerates both [published inputs](../conformance/development/streaming/) in temporary directories. It compares fresh SQLite results with `small.json` and `full.json` and writes `query-results.json`. Every query runs in a separate JMax process under a 128 MiB hard address-space limit. Linux `wait4` reports peak resident memory in KiB. The reference hashes cover compact JSON arrays in sequence order, one per line. Reordering rows or fields, dropping missing entries or interpreting a text identifier as a number changes the digest.
