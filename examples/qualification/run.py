"""Run the published CPU examples with pinned JMax rc.5. Uses Python 3.11+."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse, hashlib, json, os, platform, shutil, subprocess, sys, tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
VERSION = "0.1.34-rc.5"
BINARIES = {
    "Linux-x86_64": "55f1a667a2b1edcfade54e58a5ba6be59899c01debab56553587e8436a998510",
    "Darwin-arm64": "586af20c51a1c00b4ee2fd05f1e410ef4a85677e2a548336f4645e594aac1957",
}
SUITES = (
    "matrix/verify.py", "arrays/verify_031.py", "arrays/verify_writes_031.py",
    "stations/verify_stations_031.py", "datasets_031/verify_datasets.py",
    "domains_031/verify_domains.py", "exchange_031/verify_exchange.py",
    "inference_031/verify_inference.py", "models_031/verify_models.py",
    "neural_031/verify_network.py", "precision_031/verify_precision.py",
    "seasonal_031/verify_seasonal.py", "streaming_031/verify_query.py",
    "integrals/verify_integrals.py",
)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_binary(exe):
    target = platform.system() + "-" + platform.machine()
    if target not in BINARIES or sha(exe) != BINARIES[target]:
        raise ValueError("Expected the published rc.5 CPU executable for this platform")
    return target


def isolated(directory):
    return dict(HOME=str(directory), TMPDIR=str(directory), PATH="", LANG="C",
                OMP_NUM_THREADS="1", RAYON_NUM_THREADS="1")


def run_suite(exe, name):
    # Keep the original input files and assertions. Update only the expected
    # release label in a private copy of the historical study driver.
    driver = ROOT / name
    old = "0.1.17" if name.startswith("matrix/") else "0.1.31"
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)/"study"
        shutil.copytree(driver.parent, work)
        script = work/driver.name
        text = script.read_text()
        if old not in text:
            raise ValueError("Unexpected study version in " + name)
        script.write_text(text.replace(old, VERSION))
        argv = [sys.executable, "-I", "-B", script, exe]
        if name.startswith("neural_"):
            argv.append("--cpu-only-build")
        p = subprocess.run(argv, cwd=work, env=isolated(tmp), text=True, capture_output=True,
                           timeout=180, stdin=subprocess.DEVNULL)
        if p.returncode:
            raise ValueError((name, p.stderr[-750:], p.stdout[-250:]))
        return dict(study=name, source_sha256=sha(driver), previous=old,
                    exit=p.returncode, output=p.stdout.strip())


def main():
    if sys.flags.optimize:
        raise SystemExit("Use standard Python mode so all assertions are active")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jmax",type=Path,nargs="?",default=ROOT.parent/"bin/jmax")
    parser.add_argument("--migrate",type=Path,default=ROOT.parent/"bin/jmax-migrate")
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    exe = args.jmax.resolve()
    target = verify_binary(exe)
    results = []
    failed = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = {name:pool.submit(run_suite,exe,name) for name in SUITES}
        for name, job in jobs.items():
            try:
                results.append(job.result())
                print("PASS",name,flush=True)
            except Exception as exc:
                print("FAIL",exc,file=sys.stderr,flush=True)
                failed.append(name)
    if failed:
        raise SystemExit("Incomplete study. No success report written.")
    record = dict(target=target, version=VERSION, binary=sha(exe), results=results)
    from extra import extended
    with tempfile.TemporaryDirectory() as tmp:
        record.update(extended(ROOT, exe, args.migrate.resolve(), target, isolated(tmp)))
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(record,stream,indent=2,allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    main()
