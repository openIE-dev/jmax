"""Replay signed packages with the released JMax engine. No external Python packages."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from publish import publish

HERE = Path(__file__).resolve().parent
TOOL, ENGINE = (Path(s).resolve() for s in sys.argv[1:3])
export = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else None

def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()

def check(ok, reason):
    if not ok:
        raise ValueError(reason)

def call(*args, error=None):
    p = subprocess.run([TOOL, *args], capture_output=True, text=True, timeout=30)
    if error is None:
        check(p.returncode == 0, str(args[0])+" "+p.stderr)
        return p.stdout.strip()
    check(p.returncode != 0 and error in p.stderr, f"expected {error}, got {p.stdout} {p.stderr}")
    print("REJECT", args[0], error)
    return p.stderr

def load(path):
    return json.loads(path.read_bytes())

def save(path, obj):
    path.write_text(json.dumps(obj), encoding="utf-8")

def exercise(folder):
    project = folder/"project"
    shutil.copytree(HERE/"canopy", project)
    catalog = folder/"scratch"
    publish(TOOL, catalog)
    registry, trust = catalog/"registry", catalog/"trust.json"
    lock, previous = project/"JMax.lock", project/"JMax.previous.lock"
    base = load(trust)
    params = [project, trust, ENGINE]
    def update(**kw):
        call("lock", project, registry, trust, ENGINE, **kw)
    def watts(n):
        check(float(call("run", *params)) == n, "expected "+str(n))
        print("WATTS", n, sha(lock))
    recent = registry/"inverter@1.1.0.jmx"
    later = recent.read_bytes()
    recent.unlink()
    update()
    old = lock.read_bytes()
    watts(288)
    recent.write_bytes(later)
    update()
    current = lock.read_bytes()
    check(previous.read_bytes() == old, "lost previous version")
    watts(304)
    update()
    check(lock.read_bytes() == current and previous.read_bytes() == old, "repeat changed history")
    print("PASS upgrade 288 to 304 W and idempotent resolution")
    manifest = project/"JMax.json"
    initial = manifest.read_bytes()
    obj = load(manifest)
    obj["dependencies"]["panel"] = "=1.1.0"
    save(manifest, obj)
    update(error="dependency conflict")
    obj["dependencies"]["panel"] = "*"
    obj["dependencies"]["inverter"] = "=1.2.0"
    save(manifest, obj)
    update(error="incompatible platform")
    obj["dependencies"]["inverter"] = "=1.3.0"
    save(manifest, obj)
    update(error="incompatible platform or runtime")
    manifest.write_bytes(initial)
    check(lock.read_bytes() == current and previous.read_bytes() == old, "conflict altered active graph")
    print("PASS conflict, unsupported target and runtime leave both locks intact")
    save(trust, {**base,"revoked_packages":["inverter@1.1.0"]})
    call("run", *params, error="revoked package")
    call("bundle", *params, folder/"bad.bundle", error="revoked package")
    call("rollback", *params)
    check(lock.read_bytes() == old, "rollback was not byte exact")
    watts(288)
    call("rollback", *params, error="revoked package")
    check(lock.read_bytes() == old, "rollback crossed a revocation")
    print("PASS revoked upgrade blocked, previous lock restored, revoked rollback blocked")
    key = (catalog/"public.hex").read_text()
    save(trust, {**base,"revoked_keys":[key]})
    call("verify", *params, error="revoked publisher key")
    save(trust, {**base,"publishers":dict(base["publishers"], power=[])})
    call("run", *params, error="untrusted publisher")
    save(trust, base)
    recent.write_bytes(later.replace(b"0.95", b"0.96"))
    update(error="invalid package signature")
    recent.write_bytes(later)
    call("keygen", folder/"second", folder/"second.hex")
    call("publish", HERE/"sources/inverter-1.1.0", folder/"second", registry, error="destination already exists")
    check(recent.read_bytes() == later, "immutable release changed")
    call("publish", HERE/"sources/inverter-1.1.0", folder/"second", folder/"foreign")
    recent.write_bytes((folder/"foreign"/recent.name).read_bytes())
    update(error="untrusted publisher")
    check(lock.read_bytes() == old, "foreign release changed lock")
    recent.write_bytes(later)
    print("PASS publisher scopes, key revocation, signature and immutable version")
    main = project/"main.jm"
    source = main.read_bytes()
    main.write_bytes(source+b"# change\n")
    call("run", *params, error="project changed")
    main.write_bytes(source)
    pin = load(lock)
    pin["packages"]["power"]["version"] = "9.9.9"
    save(lock, pin)
    call("verify", *params, error="lock metadata mismatch")
    lock.write_bytes(old)
    pin = load(lock)
    pin["engine"]["sha256"] = "1"*64
    save(lock, pin)
    call("run", *params, error="runtime hash")
    lock.write_bytes(old)
    dep = project/".jmax"/(pin["packages"]["power"]["sha256"]+".jmx")
    data = dep.read_bytes()
    dep.write_bytes(data+b" ")
    call("run", *params, error="package hash mismatch")
    dep.write_bytes(data)
    watts(288)
    print("PASS edited source, lock, engine and stored package rejected before run")
    # Repeat with the publicly distributed catalog and its independent trust file.
    portable = folder/"canopy"
    shutil.copytree(HERE/"canopy", portable)
    public = HERE/"catalog"
    policy = public/"trust.json"
    call("lock", portable, public/"registry", policy, ENGINE)
    chosen = load(portable/"JMax.lock")
    check({k:v["version"] for k,v in chosen["packages"].items()} ==
          {"panel":"1.0.0","inverter":"1.1.0","power":"1.1.0"}, "unexpected dependency solution")
    check(chosen["engine"]["sha256"] == sha(ENGINE), "runtime digest")
    for name, pin in chosen["packages"].items():
        file = public/"registry"/(name+"@"+pin["version"]+".jmx")
        check(sha(file) == pin["sha256"], "artifact digest")
    print("PASS semver backtracking, shared transitive package and platform filtering")
    pack = folder/"canopy.jmb"
    digest = call("bundle", portable, policy, ENGINE, pack)
    check(digest == sha(pack), "bundle digest")
    other = folder/"replay.jmb"
    check(digest == call("bundle", portable, policy, ENGINE, other), "nondeterministic bundle")
    restored = folder/"new"
    call("restore", pack, "0"*64, policy, ENGINE, restored, error="bundle hash mismatch")
    save(trust,{**load(policy),"revoked_packages":["power@1.1.0"]})
    call("restore", pack, digest, trust, ENGINE, restored, error="revoked package")
    check(not restored.exists(), "failed restore wrote output")
    call("restore", pack, digest, policy, ENGINE, restored)
    call("restore", pack, digest, policy, ENGINE, restored, error="restore needs a new directory")
    check(sha(restored/"JMax.lock") == sha(portable/"JMax.lock"), "different lock")
    result = call("run", restored, policy, ENGINE)
    check(float(result) == 304, "unexpected restored result")
    print("PASS deterministic bundle, rejected wrong digest, revoked dependency and existing destination")
    print(call("verify", restored, policy, ENGINE))
    print("RESTORED",result,sha(restored/"JMax.lock"),digest)
    if export:
        export.mkdir()
        shutil.copyfile(pack, export/pack.name)
        shutil.copyfile(restored/"JMax.lock", export/"JMax.lock")

if __name__ == "__main__":
    print("COMPANION",call("--version"),sha(TOOL))
    print("ENGINE",subprocess.check_output([ENGINE, "--version"],text=True).strip(),sha(ENGINE))
    with tempfile.TemporaryDirectory() as d:
        exercise(Path(d))
