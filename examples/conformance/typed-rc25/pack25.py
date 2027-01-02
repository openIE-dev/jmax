"""Rebuild the Linux-only archive using the verified, unchanged rc.15 license inputs."""
from pathlib import Path
import hashlib, io, sys, tarfile

old, binary, launcher, out = map(Path,sys.argv[1:])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if sha(old)!='9483dcce21d68843d591a211272c682e49a298f37d449ec40d16d7738232d7c4':
    raise ValueError('Expected signed rc.15 Linux archive')
if sha(binary)!='36df12f1874e5e91530a69dc3c80519bf16f6735ede8d20a8896409385c4b2d6':
    raise ValueError('Expected tested rc.25 executable')
out.mkdir(exist_ok=True)
stem='jmax-0.1.34-rc.25-x86_64-unknown-linux-gnu'
archive=out/(stem+'.tar')
with tarfile.open(old) as prior, tarfile.open(archive,'w',format=tarfile.USTAR_FORMAT) as new:
    for entry in prior:
        name=Path(entry.name).name
        data=binary.read_bytes() if name=='jmax' else prior.extractfile(entry).read().replace(
              b'0.1.34-rc.15',b'0.1.34-rc.25').replace(b'(Linux x86_64 and macOS arm64)',b'(Linux x86_64)')
        item=tarfile.TarInfo(stem+'/'+name)
        item.mode=0o755 if name=='jmax' else 0o644
        item.size=len(data)
        new.addfile(item,io.BytesIO(data))
text=launcher.read_text()
text=''.join(line for line in text.splitlines(keepends=True) if 'aarch64-apple-darwin' not in line)
text=text.replace('Apple silicon and Linux','Linux').replace('0.1.34-rc.15','0.1.34-rc.25')
text=text.replace('jmax-preview','jmax-typed-lab').replace(sha(old),sha(archive))
text=text.replace('c0d598f562843a623c87ded09eee45a6903c6539648fbf5d462e8e7dc92fca5a',sha(binary))
(out/'install.py').write_text(text)
