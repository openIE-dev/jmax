"""Inventory both local executables without calling a model or opening user files."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
import tempfile


def surface(exe, version):
    def run(*args, data=""):
        return subprocess.check_output([exe, *args], input=data, cwd=work, text=True,
                                       env={"HOME": work, "TMPDIR": work, "PATH": ""},
                                       timeout=20)

    commands = {}
    def visit(*args):
        text = run(*args, "--help")
        if args:
            usage = re.search(r"^Usage: (.+)$", text, re.M)
            if not usage:
                raise ValueError("Missing usage for " + str(args))
            commands[" ".join(args)] = dict(
                usage=usage[1],
                flags=sorted(set(re.findall(r"^\s+(?:-\S, )?(--[a-z][a-z0-9-]*)\b", text, re.M))))
        if "Commands:\n" in text:
            section = text.split("Commands:\n")[1].split("\n\n")[0]
            for sub in re.findall(r"^  ([a-z][a-z0-9-]+) +", section, re.M):
                if sub != "help":
                    visit(*args, sub)

    with tempfile.TemporaryDirectory() as work:
        if run("--version").strip() != "jmax " + version:
            raise ValueError("Expected " + version)
        visit()
        request = dict(jsonrpc="2.0", id=1, method="tools/list")
        catalog = json.loads(run("mcp", data=json.dumps(request)+"\n"))["result"]["tools"]
        schemas = {item["name"]: item["inputSchema"] for item in catalog}
        if len(commands) < 95 or len(schemas) < 80 or len(schemas) != len(catalog):
            raise ValueError("Incomplete command or tool inventory")
    return dict(commands=commands, schemas=schemas,
                executable=hashlib.sha256(exe.read_bytes()).hexdigest())


def delta(old, new):
    return dict(removed=sorted(old.keys()-new.keys()), added=sorted(new.keys()-old.keys()),
                changed={k: [old[k], new[k]] for k in sorted(old.keys() & new.keys()) if old[k] != new[k]},
                before=len(old), after=len(new))


if __name__ == "__main__":
    records = {version: surface(Path(path).resolve(), version)
               for version, path in zip(("0.1.33", "0.1.34-rc.5"), sys.argv[1:], strict=True)}
    report = {key: delta(*(entry[key] for entry in records.values())) for key in ("commands", "schemas")}
    report["versions"] = {v: dict(binary=s["executable"], inventory=hashlib.sha256(
        json.dumps(s, sort_keys=True).encode()).hexdigest()) for v, s in records.items()}
    print(json.dumps(report, indent=2, sort_keys=True))
