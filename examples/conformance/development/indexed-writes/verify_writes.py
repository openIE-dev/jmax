"""Check that unsupported writes fail visibly, then check ordinary assignment."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def check(ok, message):
    if not ok:
        raise ValueError(message)


def replay(exe):
    exe = str(exe.resolve())
    check(subprocess.check_output([exe, "--version"], text=True).strip()=="jmax 0.1.19","expected 0.1.19")
    template = "fn update(first: int) -> float:\n  let mut x = [1,2,3]\n  {}\n  x[0]\nupdate(9)"
    positive = template.format("x = first").replace("[1,2,3]", "1").replace("x[0]", "x")
    with TemporaryDirectory() as tmp:
        file=Path(tmp)/"assignment.jm"
        for line in ("x[0] = first","x[0] += first","x[0:2] = [8,9]","x.field = first"):
            file.write_text(template.format(line))
            bad=subprocess.run([exe,"run",str(file)],capture_output=True,text=True)
            check(bad.returncode>0 and "Cannot assign" in bad.stderr and not bad.stdout.strip(),line)
            print("REJECT",line)
        file.write_text(positive)
        check(float(subprocess.check_output([exe,"run",str(file)],text=True).strip())==9.0,"wrong scalar assignment")
        file=file.with_suffix(".jmnb")
        file.write_text(json.dumps({"schema":"jmax.notebook.v1","cells":[{"type":"code","source":positive}]}))
        for flags in ([],["--fresh"]):
            row=json.loads(subprocess.check_output([exe,"notebook",str(file),"--json",*flags],text=True))
            check(row["result"]["numeric"]==9.0,"wrong notebook assignment")
    print("PASS four invalid writes and scalar update in script and notebook",hashlib.sha256(Path(exe).read_bytes()).hexdigest())


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("exe",type=Path)
    replay(parser.parse_args().exe)
