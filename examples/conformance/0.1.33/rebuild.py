"""Rebuild Linux packages from the release archives. No binaries are executed."""
from pathlib import Path
import hashlib
import os
import subprocess
import sys
import tarfile
import tempfile

version = "0.1.33"
epoch = 1797327000
checks = Path(__file__).with_name("SHA256SUMS").read_text().splitlines()
digests = {name: digest for digest, name in (row.split() for row in checks)}
folder = Path(sys.argv[1]).resolve()


def verify(file):
    actual = hashlib.sha256(file.read_bytes()).hexdigest()
    if actual != digests[file.name]:
        raise ValueError(f"Unexpected digest for {file.name} ({actual})")
    print(actual, file.name, flush=True)


for cpu, arch in (("x86_64", "amd64"), ("aarch64", "arm64")):
    base = f"jmax-{version}-{cpu}-unknown-linux-gnu"
    archive = folder / (base + ".tar.gz")
    verify(archive)
    with tempfile.TemporaryDirectory(dir=".") as tmp, tarfile.open(archive) as tar:
        root = Path(tmp) / "package"
        for sub in ["DEBIAN", "usr/bin", "usr/share/doc/jmax"]:
            (root/sub).mkdir(parents=True)
        exe = root/"usr/bin/jmax"
        notices = root/"usr/share/doc/jmax/copyright"
        exe.write_bytes(tar.extractfile(base + "/jmax").read())
        labels = ["COPYRIGHT", "LICENSE-APACHE", "LICENSE-MIT", "NOTICES-GPU.txt"]
        notices.write_text("\n".join(label + "\n" + tar.extractfile(base + "/" + label).read().decode()
                                    for label in labels))
        (root/"DEBIAN/md5sums").write_text("".join(
            hashlib.md5(f.read_bytes()).hexdigest() + "  " + str(f.relative_to(root)) + "\n"
            for f in (exe, notices)))
        (root/"DEBIAN/control").write_text(f"""Package: jmax
Version: {version}
Section: science
Priority: optional
Architecture: {arch}
Maintainer: Open Interface Engineering, Inc. <david@openie.dev>
Depends: libc6 (>= 2.39), libgcc-s1
Description: JMax scientific computing command line
 Run notebooks, symbolic mathematics and network analysis.
""")
        for f in (root, *root.rglob("*")):
            f.chmod(0o755 if f == exe or f.is_dir() else 0o644)
            os.utime(f, (epoch, epoch))
        package = Path(tmp) / f"jmax_{version}_{arch}.deb"
        subprocess.run(["dpkg-deb", "-Zxz", "-z6", "--threads-max=1",
                        "--root-owner-group", "--build", root, package], check=True,
                       env={**os.environ, "SOURCE_DATE_EPOCH": str(epoch)}, stdout=subprocess.DEVNULL)
        verify(package)
        if len(sys.argv) == 3:
            with (Path(sys.argv[2])/package.name).open("xb") as dest:
                dest.write(package.read_bytes())
