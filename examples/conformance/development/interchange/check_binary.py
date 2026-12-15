"""Independent check of the Rust cross-format outputs."""
import reference as r

for table in (r.pa.ipc.open_file("probe/stations.arrow").read_all(),
              r.pq.read_table("probe/stations.parquet")):
    table.validate(full=True)
    r.require(r.schema.equals(table.schema, check_metadata=True), "schema or metadata")
    r.require(r.expected.equals(table), "values or null positions")
print("PASS both Rust outputs in PyArrow")
