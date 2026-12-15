"""Generate or check independent E03 fixtures. Requires Python 3.12 and PyArrow 19.0.1."""
import argparse
import csv
import io
import json
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

rows = [
    {"station": "001", "label": "雪, \\ \"Ω\"\nΔ", "reading": {"mw": 0.0, "samples": [1.25, None, -3.5]}},
    {"station": "002", "label": "", "reading": {"mw": None, "samples": []}},
    {"station": "003", "label": None, "reading": None},
    {"station": "004", "label": "null", "reading": {"mw": 2.5, "samples": None}},
    {"station": "005", "label": "é", "reading": {"mw": None, "samples": [None]}},
    {"station": "006", "label": "e\u0301", "reading": {"mw": None, "samples": None}},
]
metadata = {"schema": "jmax.telemetry.v1", "source": "München · 東京"}
unit = {"unit": "mW"}
schema = pa.schema([
    pa.field("station", pa.string(), nullable=False),
    pa.field("label", pa.string()),
    pa.field("reading", pa.struct([
        pa.field("mw", pa.float64(), metadata=unit),
        pa.field("samples", pa.list_(pa.field("element", pa.float64())), metadata=unit),
    ])),
], metadata=metadata)
manifest = {"metadata": metadata, "units": {"reading.mw": "mW", "reading.samples": "mW"},
            "columns": schema.names}
expected = pa.Table.from_pylist(rows, schema=schema)


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def generate(root):
    root.mkdir(exist_ok=True, parents=True)
    (root/"stations.json").write_text(encode(dict(manifest, rows=rows))+"\n", encoding="utf-8")
    (root/"stations.schema.json").write_text(encode(manifest)+"\n", encoding="utf-8")
    with (root/"stations.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(schema.names)
        for row in rows:
            writer.writerow([encode(row[name]) for name in schema.names])
    with pa.ipc.new_file(str(root/"stations.arrow"), schema) as writer:
        writer.write_table(expected)
    pq.write_table(expected, root/"stations.parquet", compression="NONE", use_dictionary=False, row_group_size=2)


def require(ok, context):
    if not ok:
        raise ValueError(context)


def strict_json(text):
    def unique(items):
        obj = dict(items)
        require(len(obj) == len(items), "duplicate key")
        return obj

    def reject(name):
        raise ValueError(name)

    return json.loads(text, object_pairs_hook=unique, parse_constant=reject)


def read_csv(text):
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    require(next(reader, []) == schema.names, "unexpected header")
    return [dict(zip(schema.names, map(strict_json, row), strict=True)) for row in reader]


def check(root):
    text = (root/"stations.csv").read_text(encoding="utf-8")
    require(read_csv(text) == rows, "CSV rows")
    require(strict_json((root/"stations.schema.json").read_text(encoding="utf-8")) == manifest, "sidecar")
    require(strict_json((root/"stations.json").read_text(encoding="utf-8")) == dict(manifest, rows=rows), "JSON")
    for ext, table in (
        ("arrow", pa.ipc.open_file(str(root/"stations.arrow")).read_all()),
        ("parquet", pq.read_table(root/"stations.parquet")),
    ):
        table.validate(full=True)
        require(schema.equals(table.schema, check_metadata=True), f"{ext} field types or metadata")
        require(expected.equals(table), f"{ext} values or nulls")
    print("PASS", pa.__version__, "CSV with schema, JSON, Arrow IPC and Parquet, six rows, nested nulls and units")


def malformed():
    for fn, data in (
        (strict_json, '{"mw":1,"mw":2}'),
        (strict_json, '{"mw":NaN}'),
        (read_csv, 'station,label,reading\nnull,null\n'),
        (read_csv, 'station,label,reading\nnull,null,null,null\n'),
        (read_csv, 'station,label,reading\n"unterminated'),
        (read_csv, 'station,label,label\n'),
        (pa.ipc.open_file, pa.BufferReader(b"ARROW1")),
        (pq.read_table, pa.BufferReader(b"PAR1")),
    ):
        try:
            fn(data)
        except (ValueError, csv.Error, pa.ArrowInvalid):
            continue
        raise ValueError("unexpected acceptance")
    print("PASS eight malformed reference inputs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path, nargs="?", default=Path("reference"))
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    if not args.check_only:
        generate(args.directory)
    check(args.directory)
    malformed()
