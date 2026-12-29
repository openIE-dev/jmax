"""Execute native migration, Touchstone and controller studies without external services."""
from pathlib import Path
import hashlib
import json
import math
import subprocess
import sys

MIGRATORS = {
    "Linux-x86_64": "8c30a2c3125ce277130611aad9ebfbbff8ca6c857d6ef66092a3f80edfd2f32d",
    "Darwin-arm64": "ca07e23e47339a77c1c2f2161a8d4dab64d24ca2ff1f5a9441cec54266414c45",
}


def extended(root, exe, tool, target, env):
    def invoke(folder, *argv):
        return subprocess.check_output([sys.executable, "-B", *argv], cwd=folder, text=True,
                                       stdin=subprocess.DEVNULL, timeout=120, env=env)
    if hashlib.sha256(tool.read_bytes()).hexdigest() != MIGRATORS[target]:
        raise ValueError("Expected the matching JMax migration companion")
    migration = root / "conformance/development/migration"
    report = json.loads(invoke(migration, "replay.py", tool, exe))
    if len(report["accepted"]) != 11 or len(report["rejected"]) != 5:
        raise ValueError("Migration coverage changed")
    print("PASS migration across five dialects", flush=True)
    rf = root / "conformance/rf-window-v1"
    invoke(rf, "-m", "unittest", "test_compare", "test_sweep")
    observed = json.loads(invoke(rf,"sweep.py","fixture.s1p","--jmax",exe,"--ohms","15",
                                 "--tolerance-ohms","0.5"))
    expected = json.loads(invoke(rf,"compare.py","--jmax",exe))
    for a,b in zip(observed["scenarios"],expected,strict=True):
        band, = a["bands"]
        for key in ("ohms","low_hz","high_hz","bandwidth_hz","min_gamma"):
            actual = a[key] if key in a else band[key]
            if not math.isclose(actual,b[key],rel_tol=0,abs_tol=0.001 if key.endswith("_hz") else 1e-10):
                raise ValueError("Touchstone mismatch in "+key)
    print("PASS Touchstone import and three tolerance settings",flush=True)
    folder = root/"hybrid"
    scope = invoke(folder,"check.py","sampled","sampled.csv","sampled-events.csv")
    full = invoke(folder, "check.py", "sampled","sampled.csv","sampled-events.csv",
                  "--grid","octave.csv")
    print("PASS control loop at 241 time points",flush=True)
    base = root / "conformance"
    sessions = base / "sessions-v1"
    rehearsals = {
        "scientist": json.loads(invoke(sessions,"observer/check.py",exe,"observer/control.jmnb")),
        "engineer": json.loads(invoke(base/"engineer-v1","review.py",exe,"reference.jmnb")),
        "participants": 0
    }
    print("PASS both study controls. No participants.",flush=True)
    policy = {
        "grants": json.loads(invoke(base/"isolation-v1","grants.py",exe)),
        "transport": json.loads(invoke(base/"mcp-limits-v1","check.py",exe)),
    }
    print("PASS MCP permissions, input limits and recovery",flush=True)
    return dict(migration=report, radio=observed, policy=policy, rehearsals=rehearsals,
                controller=dict(scope=scope.strip(), octave=full.strip()))
