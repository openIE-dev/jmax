"""Portable native acceptance suite for JMax 0.1.24. Python 3.11+, standard library."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import subprocess
import sys

FORMATS = ("json", "csv", "arrow", "parquet")
FIXTURES = Path(__file__).with_name("fixtures.json")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def canonical(doc):
    return json.dumps(doc, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":"))


def digest(doc):
    return hashlib.sha256(canonical(doc).encode()).hexdigest()


def expected_pairs():
    fixtures = json.loads(FIXTURES.read_text(encoding="utf-8"))
    fixtures["batches"] = dict(fixtures["stations"], rows=fixtures["stations"]["rows"] * 344)
    records = {}
    for case, doc in fixtures.items():
        fingerprint = digest(doc)
        for src in FORMATS:
            for dst in FORMATS:
                records[f"{case}/{src}/{dst}"] = fingerprint
    return records


def convert(exe, src, dst, reject=False):
    p = subprocess.run([exe, "transcode", src, dst], capture_output=True, timeout=30)
    if reject:
        require(p.returncode == 1 and not p.stdout and p.stderr.startswith(b"error:")
                and b"panicked" not in p.stderr, f"wrong failure for {src} {p}")
    else:
        require(p.returncode == 0 and dst.is_file(), f"conversion failed {src} to {dst}: {p.stderr}")


def reject_invalid(exe, root):
    schema = json.loads(FIXTURES.read_text(encoding="utf-8"))["stations"]
    schema.pop("rows")
    (root/"bad.schema.json").write_text(canonical(schema),encoding="utf-8")
    heading = b"station,label,reading\n"
    bad = [
        ("json", b'{"fields":[],"fields":[],"rows":[]}'),
        ("json", b'{"n":NaN}'),
        ("json", b'{"bad":"\xff"}'),
        ("csv", heading+b'null,null\n'),
        ("csv", heading+b'null,null,null,null\n'),
        ("csv", heading+b'"unfinished'),
        ("csv", b'station,label,label\n'),
        ("csv", heading+b'"""001""",null,{"mw":0}\n'),
        ("arrow", b"ARROW1"), ("parquet", b"PAR1"),
    ]
    for value in [None, 1, [], {"bad": 3}]:
        row = {"station":value,"label":"","reading":None}
        bad.append(("json", canonical(dict(schema, rows=[row])).encode()))
    for reading in [{}, {"mw":"3","samples":[]}, {"mw":0,"samples":False},
                    {"mw":9007199254740993,"samples":[]}, {"mw":2,"samples":[],"extra":0}]:
        row = {"station":"001","label":None,"reading":reading}
        bad.append(("json", canonical(dict(schema,rows=[row])).encode()))
    for ext, payload in bad:
        source = root/("bad."+ext)
        source.write_bytes(payload)
        convert(exe, source, root/"failure.csv", reject=True)
        require(not (root/"failure.csv").exists() and not (root/"failure.schema.json").exists(),
                "failed conversion left output")
    source = root/"stations.json"
    for reserved in ("protected.csv","reserved.schema.json"):
        path = root/reserved
        path.write_bytes(b"keep")
        convert(exe, source, root/(reserved.split(".")[0]+".csv"), reject=True)
        require(path.read_bytes()==b"keep","existing destination modified")
    require(not (root/"protected.schema.json").exists() and not (root/"reserved.csv").exists(),
            "partially created CSV")
    convert(exe, source, root/"after.arrow")
    convert(exe, root/"after.arrow", root/"after.json")
    require(json.loads((root/"after.json").read_text(encoding="utf-8")) ==
            json.loads(source.read_text(encoding="utf-8")), "failed to recover")
    return len(bad)+2


def replay(exe):
    require(subprocess.check_output([exe, "--version"], text=True).strip()=="jmax 0.1.24","wrong version")
    req = '{"jsonrpc":"2.0","id":1,"method":"tools/list"}\n'
    result = json.loads(subprocess.check_output([exe,"mcp"],input=req.encode(),timeout=30))
    names = {tool["name"] for tool in result["result"]["tools"]}
    require("notebook" in names and "transcode" not in names,"file conversion exposed through MCP")
    fixtures = json.loads(FIXTURES.read_text(encoding="utf-8"))
    with TemporaryDirectory() as temp:
        root = Path(temp)
        for name, doc in fixtures.items():
            path = root/(name+".json")
            path.write_text(canonical(doc),encoding="utf-8")
            for ext in ("csv","arrow","parquet"):
                target = path.with_suffix("."+ext)
                convert(exe,path,target)
                path = target
            output = root/(name+".out.json")
            convert(exe,path,output)
            got = json.loads(output.read_text(encoding="utf-8"))
            require(digest(got)==digest(doc),name+" changed in round trip")
        require(reject_invalid(exe,root)==21,"wrong rejection count")
    print("PASS 3 typed round trips, 21 rejections, recovery and MCP isolation", hashlib.sha256(exe.read_bytes()).hexdigest())


if __name__ == "__main__":
    replay(Path(sys.argv[1]).resolve())
