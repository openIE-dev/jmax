"""Independent reference and cross-format replay for JMax typed table exchange."""
from pathlib import Path
import csv
import json
import math
import subprocess
import sys
import hashlib
from tempfile import TemporaryDirectory

import pyarrow as pa
import pyarrow.parquet as pq


def require(ok, message):
    if not ok:
        raise ValueError(message)


def datasets():
    station = pa.schema([
        pa.field("station", pa.string(), nullable=False),
        pa.field("label", pa.string()),
        pa.field("reading", pa.struct([
            pa.field("mw", pa.float64(), metadata={"unit":"mW"}),
            pa.field("samples", pa.list_(pa.field("element",pa.float64())), metadata={"unit":"mW"}),
        ])),
    ], metadata={"source":"München · 東京","schema":"jmax.telemetry.v1"})
    readings = [
        {"station":"001","label":"雪, \\ \"Ω\"\nΔ","reading":{"mw":0.0,"samples":[1.25,None,-3.5]}},
        {"station":"002","label":"","reading":{"mw":None,"samples":[]}},
        {"station":"003","label":None,"reading":None},
        {"station":"004","label":"null","reading":{"mw":2.5,"samples":None}},
        {"station":"005","label":"é","reading":{"mw":None,"samples":[None]}},
        {"station":"006","label":"e\u0301","reading":{"mw":None,"samples":None}},
    ]
    channels = pa.schema([
        pa.field("id",pa.int64(),nullable=False),
        pa.field("scale,Ω",pa.float64(),metadata={"unit":"Ω","source":"meter"}),
        pa.field("bins",pa.list_(pa.field("element",pa.struct([
            pa.field("channel",pa.int32(),nullable=False),
            pa.field("active",pa.bool_()),
            pa.field("tags",pa.list_(pa.field("element",pa.string(),nullable=False))),
        ])))),
    ],metadata={"campaign":"Série 2","note":"quoted \"data\""})
    records = [
        {"id":2**63-1,"scale,Ω":math.nextafter(1.0,2.0),"bins":[None,{"channel":-2**31,"active":False,"tags":["低","","NA"]}]},
        {"id":-2**63,"scale,Ω":-0.0,"bins":[{"channel":0,"active":None,"tags":[]},{"channel":2**31-1,"active":True,"tags":None}]},
        {"id":0,"scale,Ω":None,"bins":[]},
        {"id":1,"scale,Ω":1.0e-230,"bins":None},
    ]
    return {"stations":(station,readings),"channels":(channels,records),"empty":(station,[]),
            "batches":(station,readings*344)}


def tags(meta):
    return {k.decode():v.decode() for k,v in (meta or {}).items()}


def describe(field):
    ty = field.type
    children = []
    if pa.types.is_struct(ty):
        kind = "struct"
        children = [describe(f) for f in ty]
    elif pa.types.is_list(ty):
        kind = "list"
        children = [describe(ty.value_field)]
    else:
        kind = {pa.int32():"int32",pa.int64():"int64",pa.float64():"float64",
                pa.string():"utf8",pa.bool_():"bool"}[ty]
    item = {"name":field.name,"nullable":field.nullable,"metadata":tags(field.metadata),"type":kind}
    if children:
        item["children"] = children
    return item


def schema_doc(schema):
    return {"metadata":tags(schema.metadata),"fields":[describe(f) for f in schema]}


def encode(value):
    return json.dumps(value,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(",",":"))


def generate(root, schema, rows):
    root.mkdir(parents=True)
    table = pa.Table.from_pylist(rows,schema=schema)
    manifest = schema_doc(schema)
    (root/"data.json").write_text(encode(dict(manifest,rows=rows)),encoding="utf-8")
    (root/"data.schema.json").write_text(encode(manifest),encoding="utf-8")
    with (root/"data.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(schema.names)
        for row in rows:
            writer.writerow([encode(row[k]) for k in schema.names])
    with pa.ipc.new_file(str(root/"data.arrow"),schema) as writer:
        writer.write_table(table,max_chunksize=317)
    pq.write_table(table,root/"data.parquet",compression="snappy",row_group_size=213 if len(rows)>300 else 2)


def read(path, schema):
    if path.suffix==".csv":
        doc=json.loads(path.with_suffix(".schema.json").read_text(encoding="utf-8"))
        with path.open(encoding="utf-8",newline="") as file:
            reader=csv.reader(file,strict=True)
            require(next(reader)==schema.names,"CSV column order")
            rows=[dict(zip(schema.names,map(json.loads,row),strict=True)) for row in reader]
        return dict(doc,rows=rows)
    if path.suffix==".json":
        return json.loads(path.read_text(encoding="utf-8"))
    table=(pa.ipc.open_file(str(path)).read_all() if path.suffix==".arrow" else pq.read_table(path))
    table.validate(full=True)
    require(schema.equals(table.schema,check_metadata=True),f"schema loss in {path}: {table.schema}")
    return dict(schema_doc(table.schema),rows=table.to_pylist())


def invoke(exe,source,target):
    run=subprocess.run([exe,"transcode",source,target],capture_output=True,timeout=30)
    require(run.returncode==0,f"{source} to {target}: {run.stderr.decode(errors='replace')}")


formats=("json","csv","arrow","parquet")


def replay(exe,root):
    records={}
    for case,(schema,rows) in datasets().items():
        inputs=root/case
        generate(inputs,schema,rows)
        expected=encode(dict(schema_doc(schema),rows=rows))
        for src in formats:
            for dst in formats:
                label=f"{case}/{src}/{dst}"
                target=inputs/src/("result."+dst)
                target.parent.mkdir(exist_ok=True)
                invoke(exe,inputs/("data."+src),target)
                actual=encode(read(target,schema))
                require(actual==expected,f"values or metadata changed on {label}")
                records[label]=hashlib.sha256(actual.encode()).hexdigest()
        print("PASS",case,len(rows),"rows across 16 format pairs",flush=True)
    return records


def short_inputs():
    return {case:dict(schema_doc(schema),rows=rows)
            for case,(schema,rows) in datasets().items() if case!="batches"}


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("exe",type=Path,nargs="?")
    parser.add_argument("--save",type=Path)
    parser.add_argument("--generate",type=Path)
    args=parser.parse_args()
    if args.generate:
        args.generate.write_text(encode(short_inputs())+"\n",encoding="utf-8")
    if args.exe:
        require(json.loads(Path(__file__).with_name("fixtures.json").read_text(encoding="utf-8"))==short_inputs(),"fixtures differ")
        exe=str(args.exe.resolve())
        require(subprocess.check_output([exe,"--version"],text=True).strip()=="jmax 0.1.29","wrong build")
        with TemporaryDirectory() as tmp:
            pairs=replay(exe,Path(tmp))
        record=dict(version="0.1.29",pyarrow=pa.__version__,binary=hashlib.sha256(args.exe.read_bytes()).hexdigest(),pairs=pairs)
        if args.save:
            args.save.write_text(json.dumps(record,indent=2)+"\n")
    elif not args.generate:
        parser.error("supply the JMax executable or --generate")
