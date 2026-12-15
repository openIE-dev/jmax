"""Linux, one CPU, one live worker. No external expressions or user input."""
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import platform
import select
import subprocess
import sys
import time
from workloads import SPEC, HERE, source, edits, expected, order, fingerprint, digest_inputs

COMMANDS = {
    "baseline": ["/opt/baseline","session","--json"],
    "candidate": ["/opt/candidate","session","--json"],
    "julia": ["/opt/julia/bin/julia","--startup-file=no","session.jl"],
    "r": ["/usr/bin/Rscript","--vanilla","session.R"],
    "octave": ["/usr/bin/octave-cli","-qf","--no-line-editing","session.m"],
}
CLOCK = time.perf_counter_ns


def metadata():
    cpu = SPEC["cpu"]
    if os.sched_getaffinity(0) != {cpu}:
        raise ValueError("Unexpected affinity")
    def version(role):
        cmd = [COMMANDS[role][0],"--version"]
        return subprocess.check_output(cmd,stderr=subprocess.STDOUT,text=True,timeout=20).splitlines()[0]
    return dict(cpu=cpu, model=next(line.split(":",1)[1].strip()
                for line in Path("/proc/cpuinfo").read_text().splitlines() if line.startswith("model name")),
                governor=Path(f"/sys/devices/system/cpu/cpu{cpu}/cpufreq/scaling_governor").read_text().strip(),
                container=os.environ["CONTAINER_ID"], python=platform.python_version(), kernel=platform.release(),
                arch=platform.machine(), versions={k:version(k) for k in COMMANDS},
                binaries={k:fingerprint(v[0]) for k,v in COMMANDS.items()},
                inputs={name:fingerprint(HERE/name) for name in
                        ("session.R","session.m","session.jl","run.sh","budget.json","workloads.py","measure.py")})


def block(task, role, idx, smoke):
    requests = [(edit, source(role, task, edit), expected(task, edit)) for edit in edits(idx)]
    if smoke:
        requests = requests[:2]
    samples = []
    start = CLOCK()
    with subprocess.Popen(COMMANDS[role],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as worker:
        try:
            for i,(edit, message, value) in enumerate(requests):
                if i:
                    start = CLOCK()
                worker.stdin.write(message)
                worker.stdin.flush()
                if not select.select([worker.stdout],[],[],20)[0]:
                    raise TimeoutError((task,role,edit))
                raw = worker.stdout.readline()
                elapsed = CLOCK() - start
                if role in ("candidate","baseline"):
                    data = json.loads(raw)
                    if not data["ok"] or data["result"]["truncated"]:
                        raise ValueError((message,data))
                    result = data["result"]["numeric"]
                else:
                    result = float(raw)
                if not math.isclose(value,result,**SPEC["tolerance"]):
                    raise ValueError((task,role,edit,message,result,value))
                samples.append([edit,result,elapsed])
            if os.sched_getaffinity(worker.pid) != {SPEC["cpu"]}:
                raise ValueError("Lost CPU affinity")
            status = Path(f"/proc/{worker.pid}/status").read_text().splitlines()
            peak = int(next(s.split()[1] for s in status if s.startswith("VmHWM:")))
            if role == "octave":
                worker.stdin.write(b"quit\n")
            worker.stdin.close()
            if worker.wait(timeout=10) or worker.stdout.read():
                raise ValueError("Worker failed or produced extra output")
        finally:
            if worker.poll() is None:
                worker.kill()
    return dict(role=role,task=task,round=idx,peak_kib=peak,requests=samples,
                inputs=digest_inputs(role,task,idx))


def main():
    if sys.argv[1:] not in ([],["--smoke"]):
        raise SystemExit("Use --smoke to check syntax without publishing timings")
    smoke = len(sys.argv)>1
    log = dict(start=datetime.now(timezone.utc).isoformat(),machine=metadata(),blocks=[])
    for idx in range(1 if smoke else SPEC["rounds"]):
        for task in SPEC["workloads"]:
            for role in order(idx,task):
                log["blocks"].append(block(task,role,idx,smoke))
        print("Completed block set",idx+1,file=sys.stderr,flush=True)
    if smoke:
        print("Smoke passed",log["machine"]["versions"])
    else:
        log["end"] = datetime.now(timezone.utc).isoformat()
        print(json.dumps(log,separators=(",",":"),allow_nan=False))


if __name__ == "__main__":
    main()
