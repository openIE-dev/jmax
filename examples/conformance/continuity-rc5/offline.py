"""Run one JMax study or a finite batch of MCP requests in a fresh Linux container."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile

IMAGE = "python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016"
ENGINE = "55f1a667a2b1edcfade54e58a5ba6be59899c01debab56553587e8436a998510"
COMPANION = "59557a4497f51ae82546832f412223eb49b93865c93b0c57e0d9135cebc90ccb"
PROJECTS = "776ace99c0d4ac9bb27f50adf0b6a122e977705b2edccb227dfb0fc2e34c3ad1"
LIMIT = 1024 * 1024


def snapshot(path, dest, expected):
    if not path.is_file():
        raise SystemExit("Expected a regular file")
    with path.open("rb") as source:
        data = source.read(32 * LIMIT)
    if len(data) >= 32 * LIMIT or sha256(data).hexdigest() != expected:
        raise SystemExit("Unexpected file digest for " + dest.name)
    dest.write_bytes(data)
    dest.chmod(0o555 if dest.name != "projects.zip" else 0o444)


def inside():
    # Entry point invoked only by the fixed container command below.
    import resource
    import zipfile
    if os.getuid() != 65534 or os.getcwd() != "/tmp" or os.listdir("/sys/class/net") != ["lo"]:
        raise SystemExit("Expected an unprivileged offline container")
    os.environ.clear()
    os.environ.update(HOME="/tmp", PATH="/kit:/usr/bin:/bin", TMPDIR="/tmp",
                      RAYON_NUM_THREADS="1", OMP_NUM_THREADS="1")
    resource.setrlimit(resource.RLIMIT_FSIZE, (LIMIT+1, LIMIT+1))
    resource.setrlimit(resource.RLIMIT_CPU, (12, 13))

    def invoke(argv, data=b"", cwd="/tmp"):
        with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
            try:
                proc = subprocess.run(argv, cwd=cwd, input=data, stdout=out, stderr=err, timeout=20)
            except subprocess.TimeoutExpired:
                raise SystemExit("Time limit exceeded")
            if os.fstat(out.fileno()).st_size + os.fstat(err.fileno()).st_size > LIMIT:
                raise SystemExit("Output limit exceeded")
            if proc.returncode:
                raise SystemExit("Calculation rejected or resource limit exceeded")
            out.seek(0)
            return out.read()

    mode = sys.argv[1]
    if mode == "projects":
        with zipfile.ZipFile("/kit/projects.zip") as z:
            z.extractall("/tmp")
        for study in ("packages", "composition"):
            root = Path("/tmp/jmax-projects/0.1.34-rc.5")/study
            report = invoke([sys.executable, "-B", "check.py", "/kit/jmax-pkg", "/kit/jmax"], cwd=root)
            expected = b"RESTORED 304" if study == "packages" else b"PASS two signed packages"
            if expected not in report:
                raise SystemExit("Incomplete project replay")
            print("PASS", study)
        return

    data = sys.stdin.buffer.read(LIMIT+1)
    if len(data) > LIMIT:
        raise SystemExit("Input limit exceeded")
    if mode == "run":
        Path("study.jm").write_bytes(data)
        result = invoke(["/kit/jmax", "run", "study.jm"])
    else:
        if len(data.splitlines()) > 128:
            raise SystemExit("Request limit exceeded")
        # No ambient file grants, exports, Lean executables or energy metering.
        result = invoke(["/kit/jmax", "mcp", "--allow-tool", "eval"], data)
    sys.stdout.buffer.write(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["run", "mcp", "projects"])
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--companion", type=Path)
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    if args.mode == "projects" and not (args.archive and args.companion):
        parser.error("projects requires --archive and --companion")
    data = b"" if args.mode == "projects" else sys.stdin.buffer.read(LIMIT+1)
    if len(data) > LIMIT:
        raise SystemExit("Input limit exceeded")
    name = "jmax-" + secrets.token_hex(12)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        snapshot(args.engine, root/"jmax", ENGINE)
        if args.mode == "projects":
            snapshot(args.companion, root/"jmax-pkg", COMPANION)
            snapshot(args.archive, root/"projects.zip", PROJECTS)
        runner = root/"worker.py"
        runner.write_bytes(Path(__file__).read_bytes())
        runner.chmod(0o444)
        root.chmod(0o711)
        command = ["docker", "run", "--rm", "--pull=never", "--name", name, "-i",
                   "--platform=linux/amd64", "--network=none", "--read-only",
                   "--cap-drop=ALL", "--security-opt=no-new-privileges",
                   "--user=65534:65534", "--cpus=1", "--memory=512m", "--memory-swap=512m",
                   "--pids-limit=64", "--ulimit=nofile=128:128", "--log-driver=none",
                   "--tmpfs=/tmp:rw,noexec,nosuid,nodev,size=64m", "-w", "/tmp",
                   "--mount", f"type=bind,src={root},dst=/kit,readonly",
                   IMAGE, "python3", "-IB", "-c", "from runpy import run_path; run_path('/kit/worker.py')['inside']()",
                   args.mode]
        try:
            proc = subprocess.run(command, input=data, timeout=35)
        except (subprocess.TimeoutExpired, KeyboardInterrupt):
            subprocess.run(["docker", "rm", "-f", name], capture_output=True, timeout=10)
            raise SystemExit("Stopped study")
        raise SystemExit(proc.returncode)


if __name__ == "__main__":
    main()
