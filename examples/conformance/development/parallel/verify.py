"""Run real jobs and check the output vector against independent scalar arithmetic."""
import hashlib
import json
import math
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import time

if not __debug__:
    raise RuntimeError("Assertions must be enabled")
runner, engine = sys.argv[1:]
size = 128


def joules(seed):
    mask = (1 << 64)-1
    x = (seed+0x9e3779b97f4a7c15) & mask
    x = ((x ^ (x >> 30))*0xbf58476d1ce4e5b9) & mask
    x = ((x ^ (x >> 27))*0x94d049bb133111eb) & mask
    draw = (x ^ (x >> 31)) >> 40
    return 4*(.0625+1.5*(.25+draw/(1 << 26)))


expected = [joules(128+i) for i in range(size)]
fingerprint = hashlib.sha256(b''.join(struct.pack('>d', x) for x in expected)).hexdigest()
with tempfile.TemporaryDirectory(dir='.') as root:
    base = Path(root)
    cache = base/'resume'

    def cmd(dest, workers, seed=128, template='radio.jmnb'):
        return [runner, engine, template, str(seed), str(size), str(workers), str(dest)]

    def trial(args, ok=True):
        p = subprocess.run(args, capture_output=True, timeout=90)
        if not ok:
            assert p.returncode == 1 and not p.stdout, p
            return
        assert p.returncode == 0, p.stderr
        value = json.loads(p.stdout)
        assert value['count'] == size and value['outputs'] == fingerprint
        assert value['sum'] == math.fsum(expected) and value['mean'] == math.fsum(expected)/size
        return value, p.stderr.decode().strip()

    sequential, _ = trial(cmd(base/'serial', 1))
    parallel, _ = trial(cmd(base/'parallel', 6))
    assert sequential == parallel
    proc = subprocess.Popen(cmd(cache, 3), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    start = time.monotonic()
    while not (cache/'000003.json').exists():
        assert proc.poll() is None and time.monotonic()-start < 30
        time.sleep(.001)
    (cache/'CANCEL').touch()
    out, err = proc.communicate(timeout=30)
    assert proc.returncode == 1 and b'Cancelled' in err and not out
    saved = sorted(cache.glob('0*.json'))
    assert 4 <= len(saved) < size
    (cache/'CANCEL').unlink()
    # A truncated file, a changed value and another seed's record must all be recomputed.
    saved[0].write_bytes(b'{"record":')
    broken = json.loads(saved[1].read_bytes())
    broken['record']['value'] = -100
    saved[1].write_text(json.dumps(broken))
    saved[2].write_bytes(saved[3].read_bytes())
    recovered, stats = trial(cmd(cache, 4))
    assert recovered == parallel and stats == f'computed={size-len(saved)+3} reused={len(saved)-3}'
    assert trial(cmd(cache, 2)) == (parallel, f'computed=0 reused={size}')
    trial(cmd(cache, 1, 129), False)
    trial(cmd(cache, 0), False)
    trial(cmd(cache, 1, 2**32-1), False)
    other = base/'other.jmnb'
    other.write_text(Path('radio.jmnb').read_text().replace('1.5', '2.0'))
    trial(cmd(cache, 1, template=other), False)
    print(json.dumps(dict(result=recovered, cancelled_after=len(saved), corrupted=3, reused=len(saved)-3,
                          workers=[1, 6, 3, 4, 2], rejected=4, reference='Python math.fsum and binary64 SHA-256')))
