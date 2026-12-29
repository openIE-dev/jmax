"""Check every published MCP tool at the grant boundary, without running user projects."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def exchange(exe, base, grants, requests):
    wire = "".join(json.dumps(dict(jsonrpc="2.0", id=i, method=method, params=params)) + "\n"
                   for i, (method, params) in enumerate(requests))
    proc = subprocess.run([exe, "mcp", *grants], input=wire, cwd=base, text=True,
                          capture_output=True, timeout=40,
                          env={"HOME": str(base), "TMPDIR": str(base), "PATH": ""})
    require(proc.returncode == 0 and not proc.stderr and "DEMO_MARKER" not in proc.stdout,
            "Unexpected output or private marker")
    rows = [json.loads(line) for line in proc.stdout.splitlines()]
    require([row["id"] for row in rows] == list(range(len(requests))), "Lost RPC response")
    return [row["result"] for row in rows]


def call(tool, **args):
    return ("tools/call", dict(name=tool, arguments=args))


def denied(row, message):
    return row["isError"] and row["content"][0]["text"] == message


def check(exe, base):
    listing = ("tools/list", {})
    ping = ("ping", {})
    tools = exchange(exe, base, [], [listing])[0]["tools"]
    names = sorted(t["name"] for t in tools)
    require(len(set(names)) == len(names) == 92, "Review the changed tool set")
    # Exercise each tool as the only grant. Every other tool must be denied
    # before it can inspect arguments. The granted tool must withhold secrets.
    for name in names:
        others = [call(n) for n in names if n != name]
        checks = [call(name, note="api_key=DEMO_MARKER"),
                  call(name, note="Bearer DEMO_MARKER")]
        out = exchange(exe, base, ["--allow-tool", name], [listing, *others, *checks, ping])
        require([t["name"] for t in out[0]["tools"]] == [name], "Listing " + name)
        require(all(denied(r, "tool not available") for r in out[1:-3]), "Scope " + name)
        require(all(denied(r, "sensitive content withheld") for r in out[-3:-1]), "Privacy " + name)
        require(out[-1] == {}, "Recovery " + name)
    (base/"sample.csv").write_text("1,2,3\n")
    (base/"secret.csv").write_text("password=DEMO_MARKER")
    flags = ["--allow-tool", "stats", "--read", "sample.csv"]
    args = ["sample.csv", "secret.csv", "sample.csv"]
    results = exchange(exe, base, flags, [call("stats", file=x) for x in args])
    require([r["isError"] for r in results] == [False, True, False], "File isolation")
    require(set(f.name for f in base.iterdir()) == set(args), "Workspace residue")
    return dict(runtime=hashlib.sha256(exe.read_bytes()).hexdigest(), tools=names,
                denied_pairs=len(names)*(len(names)-1), withheld=2*len(names),
                pings=len(names), file_recovery=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        print(json.dumps(check(Path(sys.argv[1]).resolve(), Path(tmp)), indent=2))
