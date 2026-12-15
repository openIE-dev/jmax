"""Linux replay of the SQLite oracle and per-process resource ceiling."""
from pathlib import Path
import hashlib
import json
import os
import platform
import resource
import subprocess
import sys
import tempfile
from stream import generate, summarize, FIELDS, QUERIES
from verify_query import check, read

LIMIT = 128*1024*1024
ROOT = Path(__file__).resolve().parent


def bounded(args):
    pid = os.fork()
    if pid == 0:
        try:
            resource.setrlimit(resource.RLIMIT_AS,(LIMIT,LIMIT))
            os.execv(args[0],args)
        except BaseException as exc:
            print(exc,file=sys.stderr,flush=True)
            os._exit(127)
    _,status,usage = os.wait4(pid,0)
    check(os.waitstatus_to_exitcode(status)==0, f"query failed {args[-1]}")
    check(0<usage.ru_maxrss*1024<=LIMIT,"peak RSS outside limit")
    return usage.ru_maxrss


def compare(exe):
    version = subprocess.check_output([exe,"--version"],text=True).strip()
    check(version=="jmax 0.1.29" and sys.platform=="linux","expected Linux and pinned executable")
    report = dict(binary=hashlib.sha256(exe.read_bytes()).hexdigest(),version=version.split()[1],
                  platform=platform.system()+" "+platform.machine(),limit_bytes=LIMIT,inputs={})
    for name,n in (("small",8192),("full",524288)):
        with tempfile.TemporaryDirectory(dir=".") as temp:
            folder = Path(temp)/name
            generate(folder,n)
            reference = json.loads((folder/"reference.json").read_text())
            published = json.loads((ROOT/(name+".json")).read_text())
            check({**reference,"sqlite":published["sqlite"]}==published,"SQLite reference changed")
            src = folder/"readings.csv"
            if name=="full":
                check(src.stat().st_size>4*LIMIT,"source too small")
            record = dict(bytes=src.stat().st_size,rows=n,sqlite=reference["sqlite"],queries={})
            for key,sql in QUERIES.items():
                target = folder/(key+".csv")
                peak = bounded([str(exe),"query",str(src),str(target),"--sql",sql])
                values = read(target)
                header = next(values)
                columns = sql.split(" FROM ")[0].removeprefix("SELECT ").split(", ")
                check(header==columns,"wrong projection order")
                schema = json.loads(target.with_suffix(".schema.json").read_text())
                check(schema["fields"]==[dict(name=k,type=dict(FIELDS)[k],nullable=k=="mw",metadata={}) for k in columns],"schema mismatch")
                result = summarize(values)
                check(result==reference["expected"][key],f"{name}/{key}: changed values or order")
                record["queries"][key] = dict(result,peak_rss_kib=peak,columns=header)
                print("PASS",name,key,result["count"],peak,"KiB",flush=True)
            report["inputs"][name]=record
    Path("query-results.json").write_text(json.dumps(report,indent=2)+"\n")
    print("PASS 10 SQLite comparisons under 128 MiB address-space limit")


if __name__=="__main__":
    compare(Path(sys.argv[1]).resolve())
