"""Portable native checks for JMax 0.1.29. Requires Python 3.11 or newer."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def read(path):
    with path.open(encoding="utf-8",newline="") as f:
        rows = csv.reader(f, strict=True)
        yield next(rows)
        for row in rows:
            yield [json.loads(cell) for cell in row]


def replay(exe):
    check(subprocess.check_output([exe,"--version"],text=True).strip()=="jmax 0.1.29","wrong release")
    request = '{"jsonrpc":"2.0","id":1,"method":"tools/list"}\n'
    reply = json.loads(subprocess.check_output([exe,"mcp"],input=request.encode(),timeout=30))
    tools = {item["name"] for item in reply["result"]["tools"]}
    check("notebook" in tools and "query" not in tools,"local file query exposed over MCP")
    fields = [dict(name="station",type="utf8",nullable=False,metadata={}),
              dict(name="mw",type="float64",nullable=True,metadata={"unit":"mW"}),
              dict(name="seq",type="int64",nullable=False,metadata={})]
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        source = root/"readings.csv"
        dest = root/"result.csv"
        schema = dest.with_suffix(".schema.json")
        source.with_suffix(".schema.json").write_text(json.dumps(dict(fields=fields,metadata={"source":"lab"})))
        def write(rows):
            with source.open("w",encoding="utf-8",newline="") as f:
                writer = csv.writer(f)
                writer.writerow([x["name"] for x in fields])
                for row in rows:
                    writer.writerow([json.dumps(v,ensure_ascii=False) for v in row])
        def run(query,success=True):
            p = subprocess.run([exe,"query",source,dest,"--sql",query],capture_output=True,timeout=30)
            check(p.returncode==(0 if success else 1), f"unexpected result for {query}: {p.stderr}")
        data = [["001",None,1],["003",1.0,2],["O'Brien",2.0,3],['北,"a"',4.0,4],["001",5.0,9007199254740993]]
        write(data)
        select = "SELECT seq, station, mw AS power FROM readings WHERE "
        for sql in ("seq = '003'", "bad IS NULL", "seq = 1 ORDER BY seq", "mw > 0; SELECT * FROM readings"):
            run(select+sql,False)
            check(not dest.exists() and not schema.exists(),"failed SQL left output")
        for bad in ([1,2.0,-1],["002","wrong",-2],["003",None,None],["x"*262144,1.0,0]):
            write(data+[bad])
            run("SELECT seq FROM readings WHERE seq > 0",False)
            check(not dest.exists() and not schema.exists(),"late error left output")
        write(data)
        with source.open("a") as f:
            f.write('"unterminated')
        run("SELECT * FROM readings",False)
        check(not dest.exists() and not schema.exists(),"malformed CSV left output")
        write(data)
        schema.write_text("keep")
        run("SELECT * FROM readings",False)
        check(not dest.exists() and schema.read_text()=="keep","overwrote companion")
        schema.unlink()
        cases = [
            ("NOT (mw < 2) AND station IN ('001','O''Brien')",[2,4]),
            ("mw IS NULL OR mw BETWEEN 3 AND 4",[0,3]),
            ("seq > 9007199254740992.0",[4]),
            ("seq NOT IN (1, NULL)",[]),
            ("mw IS NOT NULL AND (station <> '001' OR seq < 4)",[1,2,3]),
        ]
        for sql,indices in cases:
            run(select+sql)
            check(list(read(dest))==[["seq","station","power"]]+[[data[i][2],*data[i][:2]] for i in indices],sql)
            meta = json.loads(schema.read_bytes())
            check(meta["metadata"]=={"source":"lab"} and meta["fields"]==[fields[2],fields[0],dict(fields[1],name="power")],f"metadata {meta}")
            schema.unlink()
            dest.unlink()
        dest.write_text("keep")
        run("SELECT * FROM readings",False)
        check(dest.read_text()=="keep" and not schema.exists(),"replaced CSV")
    print("PASS 5 query cases, 11 rejections, metadata and MCP isolation",hashlib.sha256(exe.read_bytes()).hexdigest())


if __name__=="__main__":
    replay(Path(sys.argv[1]).resolve())
