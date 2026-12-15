"""Check the CLI help surface and exported WebAssembly TypeScript declarations."""
import re
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent


def invoke(exe, *args):
    return subprocess.check_output([exe, *args], timeout=10).decode().replace("\r", "")


def surface(exe, version):
    if invoke(exe, "--version").strip() != "jmax " + version:
        raise ValueError("Wrong version for " + exe)
    commands = re.findall(r"^  ([a-z][a-z0-9-]+) +", invoke(exe, "--help"), re.M)
    if len(commands) < 10:
        raise ValueError("Unable to read command list")
    result = {}
    for name in commands:
        if name == "help":
            continue
        help_text = invoke(exe, name, "--help")
        result[name] = (re.findall(r"^Usage: .+$", help_text, re.M), sorted(set(
            re.findall(r"(?<!\S)--[a-z][a-z0-9-]+", help_text))))
    return result


def exports(version):
    text = (root/(version + ".d.ts")).read_text()
    return set(re.findall(r"^export function .+?;$", text, re.M))


old = surface(sys.argv[1], "0.1.32")
new = surface(sys.argv[2], "0.1.33")
changed = [name for name in old if old[name] != new.get(name)]
if changed or new.keys() - old.keys() != {"fmt"}:
    raise ValueError((changed, new.keys() - old.keys()))
print("PASS", len(old), "existing commands retain usage and long options. Added fmt.")
before, after = exports("0.1.32"), exports("0.1.33")
if not before or before - after or after - before != {"export function format_module(source: string): string;"}:
    raise ValueError((before - after, after - before))
print("PASS", len(before), "existing WebAssembly function declarations. Added format_module.")
