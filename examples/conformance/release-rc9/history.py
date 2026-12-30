"""Verify that a synthetic credential never enters the REPL history list."""
from pathlib import Path
import subprocess, sys, tempfile, re
with tempfile.TemporaryDirectory() as work:
    p = subprocess.run([Path(sys.argv[1]).resolve()], input='2+3\nsessionId=918273\n6*7\nhistory\nexit\n',
                       text=True, capture_output=True, cwd=work, timeout=10,
                       env={"PATH":"","HOME":work,"TMPDIR":work,"NO_COLOR":"1"})
    lines = re.findall(r"^\s*\d+: (.*)$", re.sub(r"\x1b\[[\d;]*m", "", p.stdout), re.M)
    if p.returncode or lines != ["2+3", "6*7", "history"]:
        raise RuntimeError("unexpected history or REPL failure", p.returncode, lines)
    print("PASS filtered history with valid entries on either side")
