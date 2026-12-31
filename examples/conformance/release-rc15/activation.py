"""Reproduce only the four reviewed shell blocks in an empty, private home."""
from pathlib import Path
import tempfile, re, hashlib, subprocess, sys, os, shutil, platform, json
doc,kit,stable=map(Path,sys.argv[1:])
pins=['e2ddc642e1a8baf965080e90a92b135922b7d85612d3195aa0aa909fe11f6bda', 'cd19058e3f2dec3d58d7d54f725611e6e25a14373b5239c8cf2c623630bdfd6f', 'ee55cfe0645edafd5d01c559b4251634ac7a5fdcd969d16025ee4b3f394c54df', '08250ea8fd76848678c2d331176134371e958d1d639a3737f9a396197d5f0c96']
blocks=re.findall(r"(?ms)^```sh\n(.+?)^```",doc.read_text())[:4]
def sha(data): return hashlib.sha256(data).hexdigest()
if [sha(b.encode()) for b in blocks]!=pins or not __debug__:raise ValueError('review changed guide first')
arch='aarch64-apple-darwin' if platform.system()=='Darwin' else 'x86_64-unknown-linux-gnu'
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    for file in ['install.py','SHA256SUMS','SHA256SUMS.sig','allowed_signers',f'jmax-0.1.34-rc.15-{arch}.tar']:
        shutil.copy(kit/file,root)
    shutil.copy(stable/f'jmax-0.1.33-{arch}.tar.gz',root)
    def run(n):
        return subprocess.run(['bash','-eu','-c',blocks[n]],cwd=root,env=dict(PATH=os.environ['PATH'],HOME=tmp),
                              capture_output=True,text=True,check=True,timeout=60).stdout
    run(0)
    assert run(1).strip().endswith("jmax 0.1.34-rc.15")
    exe=root/'.local/share/jmax-preview/jmax'
    binary=sha(exe.read_bytes())
    run(2)
    assert subprocess.check_output([exe,'--version']).strip()==b'jmax 0.1.33'
    run(1)
    assert sha(exe.read_bytes())==binary
    output=run(3).split()
    assert output==["I64(42)","375"],output
    print(json.dumps(dict(binary=binary,blocks=pins,results=output,rollback="0.1.33")))
