"""Stop on one machine and resume the same directory on a second machine."""
from pathlib import Path
import json
import subprocess
import sys
import time

if not __debug__:
    raise RuntimeError("Run without -O")
mode, runner, engine, directory = sys.argv[1:]
folder = Path(directory)
sentinel = folder/'CANCEL'
cmd = [runner, engine, 'radio.jmnb', '128', '128', '3', directory]
if mode == 'start':
    assert not folder.exists()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    deadline = time.monotonic()+30
    while not (folder/'000030.json').exists():
        assert proc.poll() is None and time.monotonic() < deadline
        time.sleep(.002)
    sentinel.touch()
    out, err = proc.communicate(timeout=30)
    assert proc.returncode == 1 and b'Cancelled' in err and not out
    written = len(list(folder.glob('0*.json')))
    assert 31 <= written < 128
    print(json.dumps(dict(saved=written)))
elif mode == 'resume':
    before = {f: f.read_bytes() for f in folder.glob('0*.json')}
    assert 31 <= len(before) < 128
    sentinel.unlink()
    cmd[-2] = '5'
    done = subprocess.run(cmd, capture_output=True, timeout=90, check=True)
    assert done.stderr.decode().strip() == f'computed={128-len(before)} reused={len(before)}'
    assert all(f.read_bytes() == data for f, data in before.items())
    assert len(list(folder.glob('0*.json'))) == 128
    print(json.dumps(dict(reused=len(before), result=json.loads(done.stdout))))
else:
    raise ValueError("Use start or resume")
